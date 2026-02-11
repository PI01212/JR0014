from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from .models import UserProfile, HealthRecord, FoodRecognitionRecord, BloodSugarRecord, Task
from .serializers import UserRegisterSerializer, UserProfileSerializer, BloodSugarRecordSerializer, BloodSugarCreateSerializer, HealthRecordSerializer, TaskSerializer, TaskCreateSerializer
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
import os
import sys
import uuid
import base64
import requests
import json
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 尝试导入食物分类器和数据集，失败则使用模拟实现
classifier = None
FoodDataset = {}
try:
    from food_classifier import FoodClassifier
    from dataset import FoodDataset
    classifier = FoodClassifier(
        model_path=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'chinese_food_best_model.pth'),
        labels_path=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'labels.txt')
    )
except ImportError:
    # 模拟实现
    class MockFoodClassifier:
        def predict(self, image_path):
            return ["苹果", 0.7]  # 模拟返回
    classifier = MockFoodClassifier()
    FoodDataset = {
        "苹果": [10, 15],
        "香蕉": [12, 20],
        "米饭": [25, 28]
    }

# 导入OpenAI库
from openai import OpenAI

# 通义千问API调用函数（使用OpenAI兼容模式）
def call_tongyi_api(prompt, image_data=None):
    """调用通义千问API（使用OpenAI兼容模式）"""
    # API配置
    api_key = "sk-7f341368b45e4fee9605d5b86c1ac02f"
    base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    model = "qwen-plus"
    
    try:
        # 创建OpenAI客户端
        client = OpenAI(
            api_key=api_key,
            base_url=base_url,
        )
        
        if image_data:
            # 食物识别请求
            # 使用多模态模型处理图片
            image_model = "qwen-vl-plus"
            # 构建包含图片的请求
            messages = [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": prompt
                        },
                        {
                            "type": "image",
                            "image": image_data
                        }
                    ]
                }
            ]
            
            # 调用API
            completion = client.chat.completions.create(
                model=image_model,
                messages=messages
            )
            
            # 解析返回结果
            content = completion.choices[0].message.content
            print(f"通义千问食物识别返回: {content}")
            
            # 尝试解析返回的内容
            try:
                # 查找返回的数组格式 [食物名称, 最小含糖量, 最大含糖量]
                import re
                # 尝试匹配数组格式
                match = re.search(r'\[(.*?)\]', content)
                if match:
                    parts = match.group(1).split('，')
                    if len(parts) >= 3:
                        food_name = parts[0].strip()
                        min_sugar = float(parts[1].strip())
                        max_sugar = float(parts[2].strip())
                        return [food_name, min_sugar, max_sugar]
            except Exception as parse_error:
                print(f"解析通义千问返回结果失败: {parse_error}")
            
            # 如果解析失败，返回默认值
            return ["未知食物", 5, 15]
        else:
            # 食物分析请求
            messages = [
                {
                    "role": "system",
                    "content": "You are a helpful assistant."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
            
            # 调用API
            completion = client.chat.completions.create(
                model=model,
                messages=messages
            )
            
            # 解析返回结果
            content = completion.choices[0].message.content
            print(f"通义千问食物分析返回: {content}")
            
            # 尝试解析评分和原因
            try:
                import re
                # 查找评分 - 支持两种格式：1.数字 或 直接数字开头
                score_match = re.search(r'^(?:1\.)?(\d+)', content)
                if score_match:
                    score = int(score_match.group(1))
                    # 确保评分在1-10之间
                    if score < 1:
                        score = 1
                    elif score > 10:
                        score = 10
                else:
                    score = 7
                
                # 提取原因（去掉评分部分）
                reason = re.sub(r'^(?:1\.)?\d+\s*', '', content).strip()
                if not reason:
                    reason = "根据您的健康状况，建议适量食用该食物。"
                
                return {
                    "score": score,
                    "reason": reason
                }
            except Exception as parse_error:
                print(f"解析通义千问返回结果失败: {parse_error}")
                # 如果解析失败，返回默认值
                return {
                    "score": 7,
                    "reason": "根据您的健康状况，建议适量食用该食物。"
                }
    except Exception as e:
        # 出错时返回默认数据
        print(f"通义千问API调用失败：{str(e)}")
        if image_data:
            return ["未知食物", 5, 15]
        else:
            return {
                "score": 7,
                "reason": "根据您的健康状况，建议适量食用该食物。"
            }


class RegisterView(APIView):
    """用户注册视图"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        if serializer.is_valid():
            data = serializer.validated_data
            
            # 检查用户名是否已存在
            if User.objects.filter(username=data['username']).exists():
                return Response({"error": "用户名已存在"}, status=status.HTTP_400_BAD_REQUEST)
            
            # 创建用户
            user = User.objects.create_user(
                username=data['username'],
                password=data['password']
            )
            
            # 创建用户扩展信息
            profile = UserProfile.objects.create(
                user=user,
                nickname=data['nickname'],
                age=data['age']
            )
            
            # 创建健康档案
            HealthRecord.objects.create(user=user)
            
            # 生成JWT token
            refresh = RefreshToken.for_user(user)
            access_token = str(refresh.access_token)
            refresh_token = str(refresh)
            
            return Response({
                "message": "注册成功",
                "user": {
                    "username": user.username,
                    "nickname": profile.nickname,
                    "age": profile.age,
                    "created_at": profile.created_at
                },
                "tokens": {
                    "access": access_token,
                    "refresh": refresh_token
                }
            }, status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """用户登录视图"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        
        if not username or not password:
            return Response({"error": "用户名和密码不能为空"}, status=status.HTTP_400_BAD_REQUEST)
        
        # 验证用户
        user = authenticate(username=username, password=password)
        if not user:
            return Response({"error": "用户名或密码错误"}, status=status.HTTP_401_UNAUTHORIZED)
        
        # 生成JWT token
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        refresh_token = str(refresh)
        
        # 获取用户扩展信息
        profile = UserProfile.objects.get(user=user)
        
        return Response({
            "message": "登录成功",
            "user": {
                "username": user.username,
                "nickname": profile.nickname,
                "age": profile.age,
                "created_at": profile.created_at
            },
            "tokens": {
                "access": access_token,
                "refresh": refresh_token
            }
        }, status=status.HTTP_200_OK)


class UserInfoView(APIView):
    """获取和更新用户信息视图"""
    def get(self, request):
        try:
            profile = UserProfile.objects.get(user=request.user)
            serializer = UserProfileSerializer(profile)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except UserProfile.DoesNotExist:
            return Response({"error": "用户信息不存在"}, status=status.HTTP_404_NOT_FOUND)
    
    def put(self, request):
        try:
            profile = UserProfile.objects.get(user=request.user)
            # 更新用户信息
            if 'nickname' in request.data:
                profile.nickname = request.data['nickname']
            if 'age' in request.data:
                profile.age = request.data['age']
            if 'phone' in request.data:
                profile.phone = request.data['phone']
            # 保存更新
            profile.save()
            # 返回更新后的信息
            serializer = UserProfileSerializer(profile)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except UserProfile.DoesNotExist:
            return Response({"error": "用户信息不存在"}, status=status.HTTP_404_NOT_FOUND)


class AvatarUploadView(APIView):
    """头像上传视图"""
    def post(self, request):
        if 'avatar' not in request.FILES:
            return Response({"error": "请选择要上传的头像"}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            profile = UserProfile.objects.get(user=request.user)
            avatar = request.FILES['avatar']
            
            # 生成唯一文件名
            ext = os.path.splitext(avatar.name)[1]
            filename = f"{uuid.uuid4()}{ext}"
            filepath = f"avatars/{filename}"
            
            # 保存文件
            default_storage.save(filepath, ContentFile(avatar.read()))
            
            # 更新用户头像
            profile.avatar = filepath
            profile.save()
            
            return Response({
                "message": "头像上传成功",
                "avatar_url": f"/media/{filepath}"
            }, status=status.HTTP_200_OK)
        except UserProfile.DoesNotExist:
            return Response({"error": "用户信息不存在"}, status=status.HTTP_404_NOT_FOUND)


class FoodImageUploadView(APIView):
    """食物图片上传视图"""
    def post(self, request):
        if 'food_image' not in request.FILES:
            return Response({"error": "请选择要上传的食物图片"}, status=status.HTTP_400_BAD_REQUEST)
        
        food_image = request.FILES['food_image']
        
        # 生成唯一文件名
        ext = os.path.splitext(food_image.name)[1]
        filename = f"{uuid.uuid4()}{ext}"
        filepath = f"food_images/{filename}"
        
        # 保存文件
        default_storage.save(filepath, ContentFile(food_image.read()))
        
        return Response({
            "message": "食物图片上传成功",
            "image_url": f"/media/{filepath}",
            "image_path": filepath
        }, status=status.HTTP_200_OK)


class FoodRecognitionView(APIView):
    """食物识别和分析视图"""
    def post(self, request):
        image_path = request.data.get('image_path')
        if not image_path:
            return Response({"error": "请提供食物图片路径"}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # 构建完整的图片路径
            full_image_path = os.path.join(settings.MEDIA_ROOT, image_path)
            
            # 使用食物分类器识别食物
            recognition_result = classifier.predict(full_image_path)
            food_name, confidence = recognition_result
            
            # 初始化含糖量范围
            sugar_content_min = 0
            sugar_content_max = 0
            
            # 检查置信度
            if confidence >= 0.8:
                # 置信度高，从dataset中获取含糖量
                if food_name in FoodDataset:
                    sugar_content_min, sugar_content_max = FoodDataset[food_name]
                else:
                    # 食物不在dataset中，使用通义千问
                    # 读取图片并转换为base64
                    with open(full_image_path, 'rb') as f:
                        image_data = base64.b64encode(f.read()).decode('utf-8')
                    
                    # 调用通义千问识别食物和含糖量
                    prompt = "告诉我图占比篇幅比较大的食物名称，只需要告诉我一个即可，其次还需要分析该食物的含糖量，以100g食物的含糖量的区间输出给我即可只需要有数据就行，不需要单位，含糖量的单位是g，最后只需要输出[食物名称，最小含糖量，最大含糖量]，如果非食物，则返回'非食物图片'即可"
                    result = call_tongyi_api(prompt, image_data)
                    
                    if result == "非食物图片":
                        return Response({"error": "非食物图片"}, status=status.HTTP_400_BAD_REQUEST)
                    
                    food_name, sugar_content_min, sugar_content_max = result
            else:
                # 置信度低，使用通义千问
                # 读取图片并转换为base64
                with open(full_image_path, 'rb') as f:
                    image_data = base64.b64encode(f.read()).decode('utf-8')
                
                # 调用通义千问识别食物和含糖量
                prompt = "告诉我图占比篇幅比较大的食物名称，只需要告诉我一个即可，其次还需要分析该食物的含糖量，以100g食物的含糖量的区间输出给我即可只需要有数据就行，不需要单位，含糖量的单位是g，最后只需要输出[食物名称，最小含糖量，最大含糖量]，如果非食物，则返回'非食物图片'即可"
                result = call_tongyi_api(prompt, image_data)
                
                if result == "非食物图片":
                    return Response({"error": "非食物图片"}, status=status.HTTP_400_BAD_REQUEST)
                
                food_name, sugar_content_min, sugar_content_max = result
            
            # 如果仍然是未知食物，使用备用API端点
            if food_name == "未知食物":
                print("使用备用API端点分析图片...")
                # 读取图片并转换为base64
                with open(full_image_path, 'rb') as f:
                    image_data = base64.b64encode(f.read()).decode('utf-8')
                
                # 使用备用API端点
                backup_api_key = api_key
                backup_url = "https://dashscope.aliyuncs.com/api/v1/chat/completions"
                backup_model = "qwen-vl-plus"
                
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {backup_api_key}"
                }
                
                payload = {
                    "model": backup_model,
                    "messages": [
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "text",
                                    "text": prompt
                                },
                                {
                                    "type": "image",
                                    "image": image_data
                                }
                            ]
                        }
                    ],
                    "temperature": 0.7
                }
                
                try:
                    response = requests.post(backup_url, headers=headers, json=payload, timeout=30)
                    response.raise_for_status()
                    result_data = response.json()
                    
                    # 解析返回结果
                    content = result_data["choices"][0]["message"]["content"]
                    print(f"备用API返回: {content}")
                    
                    # 尝试解析返回的内容
                    import re
                    # 尝试匹配数组格式
                    match = re.search(r'\[(.*?)\]', content)
                    if match:
                        parts = match.group(1).split('，')
                        if len(parts) >= 3:
                            food_name = parts[0].strip()
                            sugar_content_min = float(parts[1].strip())
                            sugar_content_max = float(parts[2].strip())
                except Exception as e:
                    print(f"备用API调用失败：{str(e)}")
                    # 出错时保持原值
                    pass
            
            # 获取用户年龄
            profile = UserProfile.objects.get(user=request.user)
            user_age = profile.age
            
            # 获取当前时间
            current_time = datetime.now().strftime('%Y%m%d %H%M%S')
            
            # 调用通义千问进行食物分析
            analysis_prompt = f"我是一名糖尿病患者，今年{user_age}岁，现在是{current_time}，我想要吃{food_name}，含糖量最低为{sugar_content_min}~{sugar_content_max}，现在需要你告诉我：1.推荐该食物的评分（1-10，输出数字即可）2.推荐/不推荐的原因（一段话150字输出给我，不要分点）"
            analysis_result = call_tongyi_api(analysis_prompt)
            recommendation_score = analysis_result["score"]
            recommendation_reason = analysis_result["reason"]
            
            # 保存识别记录到数据库
            FoodRecognitionRecord.objects.create(
                user=request.user,
                food_name=food_name,
                sugar_content_min=sugar_content_min,
                sugar_content_max=sugar_content_max,
                recommendation_score=recommendation_score,
                recommendation_reason=recommendation_reason,
                image_path=image_path
            )
            
            return Response({
                "message": "食物识别和分析成功",
                "food_name": food_name,
                "sugar_content": f"{sugar_content_min}~{sugar_content_max}g",
                "recommendation_score": recommendation_score,
                "recommendation_reason": recommendation_reason,
                "image_path": image_path
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class BloodSugarRecordView(APIView):
    """血糖记录视图"""
    def post(self, request):
        """创建血糖记录"""
        serializer = BloodSugarCreateSerializer(data=request.data)
        if serializer.is_valid():
            blood_sugar = serializer.validated_data['blood_sugar']
            record_time = serializer.validated_data['record_time']
            type = serializer.validated_data['type']
            
            # 计算胰岛素剂量
            normal_blood_sugar = 6.0
            diff = blood_sugar - normal_blood_sugar
            insulin_dose = None
            
            if diff > 0:
                # 计算剂量
                dose = diff / 4  # 1单位胰岛素可降4mmol/L血糖
                
                # 应用规则
                if 0 < dose < 0.5:
                    insulin_dose = 0.5
                elif dose > 8:
                    insulin_dose = 8
                else:
                    insulin_dose = round(dose, 1)
            
            # 创建记录
            record = BloodSugarRecord.objects.create(
                user=request.user,
                blood_sugar=blood_sugar,
                record_time=record_time,
                type=type,
                insulin_dose=insulin_dose
            )
            
            # 构建响应
            response_data = {
                "message": "血糖记录成功",
                "blood_sugar": blood_sugar,
                "record_time": record.record_time
            }
            
            if insulin_dose:
                response_data["insulin_dose"] = insulin_dose
                response_data["safety_tip"] = "单次胰岛素剂量不超过8U"
            else:
                response_data["insulin_dose"] = 0
                response_data["message"] = "无需注射胰岛素"
            
            return Response(response_data, status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def get(self, request):
        """获取血糖记录"""
        # 获取查询参数
        limit = request.query_params.get('limit', None)
        days = request.query_params.get('days', None)
        
        # 构建查询集
        records = BloodSugarRecord.objects.filter(user=request.user).order_by('-record_time')
        
        # 应用限制
        if limit:
            try:
                records = records[:int(limit)]
            except ValueError:
                pass
        
        if days:
            try:
                days_ago = timezone.now() - timedelta(days=int(days))
                records = records.filter(record_time__gte=days_ago)
            except ValueError:
                pass
        
        # 序列化数据
        serializer = BloodSugarRecordSerializer(records, many=True)
        
        return Response({
            "message": "获取血糖记录成功",
            "records": serializer.data
        }, status=status.HTTP_200_OK)


class HealthRecordView(APIView):
    """健康档案管理视图"""
    def get(self, request):
        """获取健康档案"""
        try:
            record = HealthRecord.objects.get(user=request.user)
            serializer = HealthRecordSerializer(record)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except HealthRecord.DoesNotExist:
            # 如果不存在，创建一个新的
            record = HealthRecord.objects.create(user=request.user)
            serializer = HealthRecordSerializer(record)
            return Response(serializer.data, status=status.HTTP_200_OK)
    
    def put(self, request):
        """更新健康档案"""
        try:
            record = HealthRecord.objects.get(user=request.user)
            
            # 更新字段
            data = request.data
            
            # 基础信息
            if 'name' in data:
                record.name = data['name']
            if 'gender' in data:
                record.gender = data['gender']
            if 'height' in data:
                record.height = data['height']
            if 'weight' in data:
                record.weight = data['weight']
            
            # 疾病信息
            if 'diabetes_type' in data:
                record.diabetes_type = data['diabetes_type']
            if 'diagnosis_date' in data:
                record.diagnosis_date = data['diagnosis_date']
            if 'fasting_blood_sugar_range' in data:
                record.fasting_blood_sugar_range = data['fasting_blood_sugar_range']
            if 'postprandial_blood_sugar_range' in data:
                record.postprandial_blood_sugar_range = data['postprandial_blood_sugar_range']
            if 'complications' in data:
                record.complications = data['complications']
            
            # 保存更新
            record.save()
            
            serializer = HealthRecordSerializer(record)
            return Response({
                "message": "健康档案更新成功",
                "record": serializer.data
            }, status=status.HTTP_200_OK)
            
        except HealthRecord.DoesNotExist:
            # 如果不存在，创建一个新的
            record = HealthRecord.objects.create(user=request.user)
            
            # 更新字段
            data = request.data
            if 'name' in data:
                record.name = data['name']
            if 'gender' in data:
                record.gender = data['gender']
            if 'height' in data:
                record.height = data['height']
            if 'weight' in data:
                record.weight = data['weight']
            if 'diabetes_type' in data:
                record.diabetes_type = data['diabetes_type']
            if 'diagnosis_date' in data:
                record.diagnosis_date = data['diagnosis_date']
            if 'fasting_blood_sugar_range' in data:
                record.fasting_blood_sugar_range = data['fasting_blood_sugar_range']
            if 'postprandial_blood_sugar_range' in data:
                record.postprandial_blood_sugar_range = data['postprandial_blood_sugar_range']
            if 'complications' in data:
                record.complications = data['complications']
            
            record.save()
            
            serializer = HealthRecordSerializer(record)
            return Response({
                "message": "健康档案创建成功",
                "record": serializer.data
            }, status=status.HTTP_201_CREATED)


class TaskView(APIView):
    """任务管理视图"""
    def post(self, request):
        """创建任务"""
        serializer = TaskCreateSerializer(data=request.data)
        if serializer.is_valid():
            title = serializer.validated_data['title']
            task_date = serializer.validated_data['task_date']
            
            # 创建任务
            task = Task.objects.create(
                user=request.user,
                title=title,
                task_date=task_date
            )
            
            serializer = TaskSerializer(task)
            return Response({
                "message": "任务创建成功",
                "task": serializer.data
            }, status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def get(self, request):
        """获取任务列表"""
        tasks = Task.objects.filter(user=request.user).order_by('task_date')
        serializer = TaskSerializer(tasks, many=True)
        return Response({
            "message": "获取任务列表成功",
            "tasks": serializer.data
        }, status=status.HTTP_200_OK)


class FoodRecognitionHistoryView(APIView):
    """食物识别历史记录视图"""
    def get(self, request):
        """获取食物识别历史记录"""
        # 获取查询参数
        limit = request.query_params.get('limit', 10)
        
        try:
            # 构建查询集
            records = FoodRecognitionRecord.objects.filter(
                user=request.user
            ).order_by('-created_at')
            
            # 应用限制
            if limit:
                try:
                    records = records[:int(limit)]
                except ValueError:
                    pass
            
            # 构建响应数据
            history_records = []
            for record in records:
                history_records.append({
                    "id": record.id,
                    "food_name": record.food_name,
                    "sugar_content": f"{record.sugar_content_min}~{record.sugar_content_max}g",
                    "recommendation_score": record.recommendation_score,
                    "recommendation_reason": record.recommendation_reason,
                    "image_path": record.image_path,
                    "created_at": record.created_at
                })
            
            return Response(history_records, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class PasswordUpdateView(APIView):
    """更新密码视图"""
    def post(self, request):
        old_password = request.data.get('old_password')
        new_password = request.data.get('new_password')
        confirm_password = request.data.get('confirm_password')
        
        # 验证参数
        if not old_password or not new_password:
            return Response({"error": "旧密码和新密码不能为空"}, status=status.HTTP_400_BAD_REQUEST)
        
        if new_password != confirm_password:
            return Response({"error": "两次输入的新密码不一致"}, status=status.HTTP_400_BAD_REQUEST)
        
        # 验证旧密码
        user = request.user
        if not user.check_password(old_password):
            return Response({"error": "旧密码错误"}, status=status.HTTP_400_BAD_REQUEST)
        
        # 更新密码
        user.set_password(new_password)
        user.save()
        
        return Response({"message": "密码更新成功"}, status=status.HTTP_200_OK)
