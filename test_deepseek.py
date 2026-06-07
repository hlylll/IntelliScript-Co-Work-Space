#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试 DeepSeek API 连接
"""

import os
from dotenv import load_dotenv
from openai import OpenAI

# 加载环境变量
load_dotenv()

def test_deepseek_connection():
    """测试 DeepSeek API 连接"""
    api_key = os.getenv('DEEPSEEK_API_KEY')
    base_url = os.getenv('DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1')
    model = os.getenv('LLM_MODEL', 'deepseek-chat')
    
    print("=" * 50)
    print("DeepSeek API 连接测试")
    print("=" * 50)
    
    # 检查配置
    if not api_key:
        print("❌ 错误：未配置 DEEPSEEK_API_KEY")
        print("\n请在 .env 文件中配置：")
        print("DEEPSEEK_API_KEY=sk-your-api-key-here")
        return False
    
    if api_key == 'sk-your-api-key-here':
        print("❌ 错误：DEEPSEEK_API_KEY 未设置有效值")
        print("\n请在 .env 文件中填入您的实际 API 密钥")
        return False
    
    print(f"✅ API Key: {api_key[:10]}...{api_key[-4:]}")
    print(f"✅ Base URL: {base_url}")
    print(f"✅ Model: {model}")
    print()
    
    try:
        # 创建客户端
        client = OpenAI(api_key=api_key, base_url=base_url)
        
        # 测试请求
        print("正在测试 API 连接...")
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "你是一个助手。"},
                {"role": "user", "content": "请回复：连接成功"}
            ],
            max_tokens=10
        )
        
        result = response.choices[0].message.content
        print(f"✅ API 响应: {result}")
        print("\n" + "=" * 50)
        print("🎉 DeepSeek API 连接成功！")
        print("=" * 50)
        return True
        
    except Exception as e:
        print(f"❌ 连接失败: {str(e)}")
        print("\n请检查：")
        print("1. API 密钥是否正确")
        print("2. 网络连接是否正常")
        print("3. DeepSeek 服务是否可用")
        return False

def test_scene_analysis():
    """测试场景分析功能"""
    print("\n" + "=" * 50)
    print("场景分析功能测试")
    print("=" * 50)
    
    test_text = """
    沈浪站在城门口，望着远处的金陵城。夕阳西下，城门在余晖中显得格外雄伟。
    "终于到了..."他轻声说道。
    """
    
    print(f"测试文本: {test_text[:50]}...")
    print()
    
    try:
        # 模拟 API 调用
        api_key = os.getenv('DEEPSEEK_API_KEY')
        base_url = os.getenv('DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1')
        model = os.getenv('LLM_MODEL', 'deepseek-chat')
        
        client = OpenAI(api_key=api_key, base_url=base_url)
        
        system_prompt = """你是一位资深电影分镜师。
请分析剧本片段，输出JSON格式：
{
  "shot_types": ["中景", "近景"],
  "movement": "推/拉/摇/移/跟/无",
  "angle": "平视/俯视/仰视",
  "duration_suggestion": "约 X 秒",
  "emotion": "紧张/温馨/凄凉/激昂等",
  "reasoning": "分析理由"
}"""
        
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"分析：{test_text}"}
            ],
            temperature=0.3,
            max_tokens=500
        )
        
        result = response.choices[0].message.content
        print("✅ 分析结果:")
        print(result)
        print("\n" + "=" * 50)
        print("🎉 场景分析功能正常！")
        print("=" * 50)
        return True
        
    except Exception as e:
        print(f"❌ 分析失败: {str(e)}")
        return False

if __name__ == '__main__':
    # 测试连接
    connection_ok = test_deepseek_connection()
    
    # 如果连接成功，测试分析功能
    if connection_ok:
        test_scene_analysis()
    else:
        print("\n请先配置 API 密钥后再试。")