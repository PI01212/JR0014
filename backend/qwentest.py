import os
from openai import OpenAI
import base64
from datetime import datetime

# 通义千问API测试脚本（使用OpenAI兼容模式）

# API配置
API_KEY = "sk-7f341368b45e4fee9605d5b86c1ac02f"
BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
MODEL = "qwen-plus"  # 模型列表: https://help.aliyun.com/model-studio/getting-started/models

def call_qwen_api(prompt, image_path=None):
    """
    调用通义千问API
    
    Args:
        prompt: 提示词
        image_path: 图片路径（可选）
    
    Returns:
        API响应结果
    """
    try:
        client = OpenAI(
            api_key=API_KEY,
            base_url=BASE_URL,
        )
        
        # 构建消息
        messages = [
            {'role': 'system', 'content': 'You are a helpful assistant.'},
            {'role': 'user', 'content': prompt}
        ]
        
        # 调用API
        completion = client.chat.completions.create(
            model=MODEL,
            messages=messages
        )
        
        content = completion.choices[0].message.content
        print(f"API返回: {content[:200]}...")
        
        return content
    except Exception as e:
        print(f"错误信息：{e}")
        print("请参考文档：https://help.aliyun.com/model-studio/developer-reference/error-code")
        return f"错误: {str(e)}"

def test_text_prompt():
    """测试文本提示词"""
    print("\n=== 测试文本提示词 ===")
    
    prompts = [
        "你好，告诉我一个关于糖尿病患者饮食的建议",
        "100g苹果的含糖量是多少？",
        "糖尿病患者适合吃哪些水果？"
    ]
    
    for i, prompt in enumerate(prompts):
        print(f"\n测试 {i+1}: {prompt}")
        result = call_qwen_api(prompt)
        print(f"结果: {result[:100]}...")

def test_food_analysis():
    """测试食物分析"""
    print("\n=== 测试食物分析 ===")
    
    foods = [
        "白切鸡",
        "白灼虾",
        "米饭",
        "苹果醋"
    ]
    
    user_age = 30
    current_time = datetime.now().strftime('%Y%m%d %H%M%S')
    
    for food in foods:
        prompt = f"我是一名糖尿病患者，今年{user_age}岁，现在是{current_time}，我想要吃{food}，请告诉我：1.推荐该食物的评分（1-10，输出数字即可）2.推荐/不推荐的原因（一段话150字输出给我，不要分点）"
        
        print(f"\n测试食物: {food}")
        result = call_qwen_api(prompt)
        print(f"结果: {result[:150]}...")

def test_simple_question():
    """测试简单问题"""
    print("\n=== 测试简单问题 ===")
    
    prompt = "你是谁？"
    print(f"问题: {prompt}")
    result = call_qwen_api(prompt)
    print(f"回答: {result}")

def main():
    """
    主测试函数
    
    测试通义千问API的基本功能
    """
    print("通义千问API测试开始（使用OpenAI兼容模式）")
    print(f"API Key: {API_KEY[:10]}...")
    print(f"Base URL: {BASE_URL}")
    print(f"模型: {MODEL}")
    
    # 执行测试
    test_simple_question()
    test_text_prompt()
    test_food_analysis()
    
    print("\n测试完成！")

if __name__ == "__main__":
    main()
