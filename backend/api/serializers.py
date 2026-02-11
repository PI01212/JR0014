from rest_framework import serializers
from django.contrib.auth.models import User
from .models import UserProfile, HealthRecord, BloodSugarRecord, Task, FoodRecognitionRecord


class UserSerializer(serializers.ModelSerializer):
    """用户序列化器"""
    class Meta:
        model = User
        fields = ['id', 'username', 'email']


class UserProfileSerializer(serializers.ModelSerializer):
    """用户扩展信息序列化器"""
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = UserProfile
        fields = ['id', 'user', 'nickname', 'age', 'phone', 'avatar', 'created_at']


class UserRegisterSerializer(serializers.Serializer):
    """用户注册序列化器"""
    username = serializers.CharField(required=True, max_length=150)
    nickname = serializers.CharField(required=True, max_length=50)
    age = serializers.IntegerField(required=True)
    password = serializers.CharField(required=True, write_only=True)
    confirm_password = serializers.CharField(required=False, write_only=True)
    
    def validate(self, data):
        # 如果提供了confirm_password，则验证一致性
        if 'confirm_password' in data and data['password'] != data['confirm_password']:
            raise serializers.ValidationError("两次密码输入不一致")
        return data


class UserLoginSerializer(serializers.Serializer):
    """用户登录序列化器"""
    username = serializers.CharField(required=True)
    password = serializers.CharField(required=True, write_only=True)


class HealthRecordSerializer(serializers.ModelSerializer):
    """健康档案序列化器"""
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = HealthRecord
        fields = [
            'id', 'user', 'name', 'gender', 'height', 'weight',
            'diabetes_type', 'diagnosis_date', 'fasting_blood_sugar_range',
            'postprandial_blood_sugar_range', 'complications', 'created_at', 'updated_at'
        ]


class BloodSugarRecordSerializer(serializers.ModelSerializer):
    """血糖记录序列化器"""
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = BloodSugarRecord
        fields = ['id', 'user', 'blood_sugar', 'insulin_dose', 'record_time', 'created_at']


class BloodSugarCreateSerializer(serializers.Serializer):
    """创建血糖记录序列化器"""
    blood_sugar = serializers.FloatField(required=True)
    record_time = serializers.DateTimeField(required=True)
    type = serializers.CharField(required=True)


class TaskSerializer(serializers.ModelSerializer):
    """任务序列化器"""
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Task
        fields = ['id', 'user', 'title', 'task_date', 'completed', 'created_at', 'updated_at']


class TaskCreateSerializer(serializers.Serializer):
    """创建任务序列化器"""
    title = serializers.CharField(required=True, max_length=100)
    task_date = serializers.DateField(required=True)


class FoodRecognitionRecordSerializer(serializers.ModelSerializer):
    """食物识别记录序列化器"""
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = FoodRecognitionRecord
        fields = [
            'id', 'user', 'food_name', 'sugar_content_min', 'sugar_content_max',
            'recommendation_score', 'recommendation_reason', 'image_path', 'created_at'
        ]
