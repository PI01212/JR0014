import requests
import json
import os
import base64
from datetime import datetime

# API基础URL
BASE_URL = "http://127.0.0.1:8000/api"

def test_user_auth():
    """测试用户认证接口"""
    print("测试用户认证接口...")
    
    # 注册新用户
    register_data = {
        "username": "testuser",
        "nickname": "测试用户",
        "age": 30,
        "password": "123456",
        "confirm_password": "123456"
    }
    
    register_response = requests.post(f"{BASE_URL}/register/", json=register_data)
    register_result = register_response.json()
    print(f"注册结果: {register_result.get('message')}")
    
    # 登录
    login_data = {
        "username": "testuser",
        "password": "123456"
    }
    
    login_response = requests.post(f"{BASE_URL}/login/", json=login_data)
    login_result = login_response.json()
    print(f"登录结果: {login_result.get('message')}")
    
    # 获取token
    token = login_result.get('tokens', {}).get('access')
    print(f"获取到token: {'成功' if token else '失败'}")
    
    return token

def test_image_upload(token):
    """测试图片上传接口"""
    print("\n测试图片上传接口...")
    
    # 上传食物图片
    test_images = []
    test_picture_dir = "testpicture"
    
    if os.path.exists(test_picture_dir):
        for filename in os.listdir(test_picture_dir):
            if filename.endswith(('.jpg', '.jpeg', '.png')):
                image_path = os.path.join(test_picture_dir, filename)
                print(f"上传图片: {filename}")
                
                with open(image_path, 'rb') as f:
                    files = {'food_image': f}
                    headers = {'Authorization': f'Bearer {token}'}
                    response = requests.post(f"{BASE_URL}/upload/food-image/", files=files, headers=headers)
                    result = response.json()
                    print(f"上传结果: {result.get('message')}")
                    
                    if 'image_path' in result:
                        test_images.append({
                            'filename': filename,
                            'image_path': result['image_path'],
                            'image_url': result['image_url']
                        })
    
    return test_images

def test_food_recognition(token, test_images):
    """测试食物识别接口"""
    print("\n测试食物识别接口...")
    recognition_results = []
    
    for image_info in test_images:
        print(f"识别食物: {image_info['filename']}")
        
        data = {'image_path': image_info['image_path']}
        headers = {'Authorization': f'Bearer {token}'}
        
        response = requests.post(f"{BASE_URL}/food/recognize/", json=data, headers=headers)
        result = response.json()
        print(f"识别结果: {result.get('message')}")
        
        if 'food_name' in result:
            recognition_results.append({
                'filename': image_info['filename'],
                'food_name': result['food_name'],
                'sugar_content': result['sugar_content'],
                'recommendation_score': result['recommendation_score'],
                'recommendation_reason': result['recommendation_reason']
            })
    
    return recognition_results

def test_blood_sugar(token):
    """测试血糖登记接口"""
    print("\n测试血糖登记接口...")
    
    # 登记血糖
    blood_sugar_data = {'blood_sugar': 8.5}
    headers = {'Authorization': f'Bearer {token}'}
    
    response = requests.post(f"{BASE_URL}/blood-sugar/", json=blood_sugar_data, headers=headers)
    result = response.json()
    print(f"登记结果: {result.get('message')}")
    print(f"胰岛素剂量: {result.get('insulin_dose')}")
    
    # 查询血糖记录
    response = requests.get(f"{BASE_URL}/blood-sugar/?limit=5", headers=headers)
    records = response.json()
    print(f"查询记录: {records.get('message')}")
    
    return {
        'register_result': result,
        'records': records.get('records', [])
    }

def test_health_record(token):
    """测试健康档案接口"""
    print("\n测试健康档案接口...")
    
    # 获取健康档案
    headers = {'Authorization': f'Bearer {token}'}
    response = requests.get(f"{BASE_URL}/health-record/", headers=headers)
    get_result = response.json()
    print(f"获取档案: {get_result.get('id', '成功')}")
    
    # 更新健康档案
    update_data = {
        'name': '测试用户',
        'gender': '男',
        'height': 175,
        'weight': 70,
        'diabetes_type': '2型',
        'fasting_blood_sugar_range': '4.4-7.0',
        'postprandial_blood_sugar_range': '4.4-10.0'
    }
    
    response = requests.put(f"{BASE_URL}/health-record/", json=update_data, headers=headers)
    update_result = response.json()
    print(f"更新档案: {update_result.get('message')}")
    
    return {
        'get_result': get_result,
        'update_result': update_result
    }

def test_tasks(token):
    """测试任务管理接口"""
    print("\n测试任务管理接口...")
    
    # 创建任务
    task_data = {
        'title': '测试任务',
        'task_date': datetime.now().strftime('%Y-%m-%d')
    }
    headers = {'Authorization': f'Bearer {token}'}
    
    response = requests.post(f"{BASE_URL}/tasks/", json=task_data, headers=headers)
    create_result = response.json()
    print(f"创建任务: {create_result.get('message')}")
    
    # 获取任务列表
    response = requests.get(f"{BASE_URL}/tasks/", headers=headers)
    tasks_result = response.json()
    print(f"获取任务: {tasks_result.get('message')}")
    
    return {
        'create_result': create_result,
        'tasks': tasks_result.get('tasks', [])
    }

def main():
    """主测试函数"""
    print("开始测试API接口...")
    
    # 测试用户认证
    token = test_user_auth()
    
    if not token:
        print("认证失败，无法继续测试")
        return
    
    # 测试图片上传
    test_images = test_image_upload(token)
    
    # 测试食物识别
    food_results = test_food_recognition(token, test_images)
    
    # 测试血糖登记
    blood_sugar_results = test_blood_sugar(token)
    
    # 测试健康档案
    health_record_results = test_health_record(token)
    
    # 测试任务管理
    task_results = test_tasks(token)
    
    # 生成第一个JSON文件（食物识别结果）
    food_recognition_json = {
        'test_images': test_images,
        'recognition_results': food_results,
        'timestamp': datetime.now().isoformat()
    }
    
    with open('food_recognition_results.json', 'w', encoding='utf-8') as f:
        json.dump(food_recognition_json, f, ensure_ascii=False, indent=2)
    
    print("\n生成食物识别结果JSON文件: food_recognition_results.json")
    
    # 生成第二个JSON文件（其他接口测试结果）
    other_api_results = {
        'blood_sugar': blood_sugar_results,
        'health_record': health_record_results,
        'tasks': task_results,
        'timestamp': datetime.now().isoformat()
    }
    
    with open('other_api_results.json', 'w', encoding='utf-8') as f:
        json.dump(other_api_results, f, ensure_ascii=False, indent=2)
    
    print("生成其他接口测试结果JSON文件: other_api_results.json")
    print("测试完成！")

if __name__ == "__main__":
    main()
