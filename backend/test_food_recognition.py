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
        print(f"食物名称: {result.get('food_name')}")
        print(f"含糖量: {result.get('sugar_content')}")
        print(f"推荐评分: {result.get('recommendation_score')}")
        print(f"推荐原因: {result.get('recommendation_reason')[:50]}...")
        
        if 'food_name' in result:
            recognition_results.append({
                'filename': image_info['filename'],
                'food_name': result['food_name'],
                'sugar_content': result['sugar_content'],
                'recommendation_score': result['recommendation_score'],
                'recommendation_reason': result['recommendation_reason']
            })
    
    return recognition_results

def main():
    """主测试函数"""
    print("开始测试食物识别和分析功能...")
    
    # 测试用户认证
    token = test_user_auth()
    
    if not token:
        print("认证失败，无法继续测试")
        return
    
    # 测试图片上传
    test_images = test_image_upload(token)
    
    # 测试食物识别
    food_results = test_food_recognition(token, test_images)
    
    # 生成JSON文件
    food_recognition_json = {
        'test_images': test_images,
        'recognition_results': food_results,
        'timestamp': datetime.now().isoformat()
    }
    
    output_file = 'food_recognition_detailed.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(food_recognition_json, f, ensure_ascii=False, indent=2)
    
    print(f"\n生成详细的食物识别结果JSON文件: {output_file}")
    print("测试完成！")

if __name__ == "__main__":
    main()
