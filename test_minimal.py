#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
最小可测试版本 - DeepSeek AI 镜头脚本分析
独立运行，不依赖其他文件
"""

from flask import Flask, request, jsonify, render_template_string
from openai import OpenAI
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

app = Flask(__name__)

# HTML 模板
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DeepSeek 镜头分析测试</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', sans-serif; background: #f5f5f5; padding: 2rem; }
        .container { max-width: 800px; margin: 0 auto; }
        h1 { color: #333; margin-bottom: 1rem; }
        .test-section { background: white; padding: 1.5rem; border-radius: 8px; margin-bottom: 1rem; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        textarea { width: 100%; height: 150px; padding: 0.5rem; border: 1px solid #ddd; border-radius: 4px; margin-bottom: 1rem; font-family: inherit; }
        button { padding: 0.75rem 1.5rem; background: #6366f1; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 1rem; }
        button:hover { background: #5558e3; }
        button:disabled { background: #ccc; cursor: not-allowed; }
        .result { margin-top: 1rem; padding: 1rem; background: #f8fafc; border-radius: 4px; border-left: 3px solid #6366f1; }
        .loading { color: #666; }
        .error { color: #dc2626; }
        .debug { background: #1e1e1e; color: #00ff00; padding: 1rem; border-radius: 4px; font-family: monospace; font-size: 0.85rem; margin-top: 1rem; white-space: pre-wrap; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎬 DeepSeek 镜头脚本分析测试</h1>
        
        <div class="test-section">
            <h2>测试场景</h2>
            <textarea id="sceneText" placeholder="输入场景文本...">沈浪站在城门口，望着远处的金陵城。夕阳西下，城门在余晖中显得格外雄伟。
"终于到了..."他轻声说道。</textarea>
            <button onclick="analyzeScene()" id="analyzeBtn">AI景别分析</button>
        </div>
        
        <div class="test-section">
            <h2>分析结果</h2>
            <div id="result"></div>
        </div>
        
        <div class="test-section">
            <h2>调试日志</h2>
            <div id="debug" class="debug"></div>
        </div>
    </div>

    <script>
        function log(msg) {
            const debugDiv = document.getElementById('debug');
            debugDiv.textContent += msg + '\\n';
            debugDiv.scrollTop = debugDiv.scrollHeight;
            console.log(msg);
        }

        async function analyzeScene() {
            const btn = document.getElementById('analyzeBtn');
            const resultDiv = document.getElementById('result');
            const text = document.getElementById('sceneText').value;
            
            log('🎬 [DEBUG] analyzeScene 函数被调用');
            log(`🎬 [DEBUG] 文本长度: ${text.length}`);
            log(`🎬 [DEBUG] 文本预览: ${text.substring(0, 50)}...`);
            
            btn.disabled = true;
            btn.textContent = '分析中...';
            resultDiv.innerHTML = '<div class="loading">正在分析...</div>';
            
            try {
                log('🎬 [DEBUG] 发送请求到 /api/analyze_scene');
                
                const response = await fetch('/api/analyze_scene', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text: text, scene_index: 1 })
                });
                
                log(`🎬 [DEBUG] 响应状态: ${response.status}`);
                log(`🎬 [DEBUG] 响应OK: ${response.ok}`);
                
                const data = await response.json();
                log(`🎬 [DEBUG] 响应数据: ${JSON.stringify(data, null, 2)}`);
                
                if (data.success && data.data) {
                    log('🎬 [DEBUG] 分析成功');
                    displayResult(data.data);
                } else {
                    log(`🎬 [DEBUG] 分析失败: ${data.error}`);
                    throw new Error(data.error || '分析失败');
                }
            } catch (error) {
                log(`🎬 [DEBUG] 错误: ${error.message}`);
                resultDiv.innerHTML = `<div class="error">错误: ${error.message}</div>`;
            } finally {
                btn.disabled = false;
                btn.textContent = 'AI景别分析';
            }
        }

        function displayResult(data) {
            const resultDiv = document.getElementById('result');
            resultDiv.innerHTML = `
                <div class="result">
                    <h3>🎬 镜头分析结果</h3>
                    <p><strong>推荐景别:</strong> ${data.shot_types.join(', ')}</p>
                    <p><strong>镜头运动:</strong> ${data.movement === '无' ? '固定镜头' : data.movement + '镜头'}</p>
                    <p><strong>拍摄角度:</strong> ${data.angle}</p>
                    <p><strong>时长建议:</strong> ${data.duration_suggestion}</p>
                    <p><strong>情绪基调:</strong> ${data.emotion}</p>
                    <p><strong>设计理由:</strong> ${data.reasoning}</p>
                    ${data.model ? `<p><strong>使用模型:</strong> ${data.model}</p>` : ''}
                </div>
            `;
        }

        // 页面加载时检查配置
        window.onload = function() {
            log('🎬 [DEBUG] 页面加载完成');
            log('🎬 [DEBUG] 准备就绪');
        };
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/analyze_scene', methods=['POST'])
def analyze_scene():
    try:
        print("🎬 [DEBUG] 收到请求")
        
        data = request.get_json()
        print(f"🎬 [DEBUG] 请求数据: {data}")
        
        text = data.get('text', '')
        scene_index = data.get('scene_index', 1)
        
        print(f"🎬 [DEBUG] 文本长度: {len(text)}")
        
        if not text.strip():
            return jsonify({'success': False, 'error': '文本内容不能为空'}), 400
        
        # 截断文本
        MAX_TEXT_LENGTH = 3000
        text_to_analyze = text[:MAX_TEXT_LENGTH]
        
        # 检查 API 配置
        api_key = os.getenv('DEEPSEEK_API_KEY')
        base_url = os.getenv('DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1')
        model = os.getenv('LLM_MODEL', 'deepseek-chat')
        
        print(f"🎬 [DEBUG] API Key 配置: {bool(api_key)}")
        print(f"🎬 [DEBUG] Base URL: {base_url}")
        print(f"🎬 [DEBUG] Model: {model}")
        
        if not api_key:
            print("🎬 [DEBUG] 未配置 API Key，使用规则分析")
            result = analyze_with_rules(text_to_analyze, scene_index)
        else:
            print("🎬 [DEBUG] 使用 DeepSeek 分析")
            result = analyze_with_deepseek(text_to_analyze, scene_index, api_key, base_url, model)
        
        print(f"🎬 [DEBUG] 分析结果: {result}")
        return jsonify({'success': True, 'data': result})
    
    except Exception as e:
        print(f"🎬 [DEBUG] 错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

def analyze_with_deepseek(text, scene_index, api_key, base_url, model):
    """使用 DeepSeek 分析"""
    try:
        client = OpenAI(api_key=api_key, base_url=base_url)
        
        system_prompt = """你是一位资深电影分镜师。
输出JSON格式：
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
                {"role": "user", "content": f"分析：{text}"}
            ],
            temperature=0.3,
            max_tokens=500
        )
        
        result_text = response.choices[0].message.content.strip()
        print(f"🎬 [DEBUG] DeepSeek 响应: {result_text[:100]}...")
        
        try:
            if result_text.startswith('```'):
                result_text = result_text.split('```')[1]
                if result_text.startswith('json'):
                    result_text = result_text[4:].strip()
            result = json.loads(result_text)
        except:
            result = {
                'shot_types': ['中景'],
                'movement': '无',
                'angle': '平视',
                'duration_suggestion': '约 5 秒',
                'emotion': '中性',
                'reasoning': result_text[:200]
            }
        
        return {
            'scene_index': scene_index,
            'shot_types': result.get('shot_types', ['中景']),
            'movement': result.get('movement', '无'),
            'angle': result.get('angle', '平视'),
            'duration_suggestion': result.get('duration_suggestion', '约 5 秒'),
            'emotion': result.get('emotion', '中性'),
            'reasoning': result.get('reasoning', ''),
            'model': 'deepseek'
        }
    except Exception as e:
        print(f"🎬 [DEBUG] DeepSeek 调用失败: {e}")
        raise e

def analyze_with_rules(text, scene_index):
    """规则分析"""
    text_lower = text.lower()
    
    shot_types = []
    if any(k in text_lower for k in ['景色', '场景', '环境']):
        shot_types.append('全景')
    if any(k in text_lower for k in ['说', '道', '问', '答']):
        shot_types.append('中景')
    if any(k in text_lower for k in ['眼神', '表情', '泪水']):
        shot_types.append('特写')
    if not shot_types:
        shot_types = ['中景']
    
    movement = '无'
    if any(k in text_lower for k in ['走', '跑', '打', '跳']):
        movement = '移'
    
    angle = '平视'
    if any(k in text_lower for k in ['爱', '亲吻', '拥抱']):
        angle = '仰视'
    
    emotion = '中性'
    if any(k in text_lower for k in ['紧张', '害怕', '战斗']):
        emotion = '紧张'
    elif any(k in text_lower for k in ['爱', '温馨', '温柔']):
        emotion = '温馨'
    
    return {
        'scene_index': scene_index,
        'shot_types': shot_types,
        'movement': movement,
        'angle': angle,
        'duration_suggestion': '约 5 秒',
        'emotion': emotion,
        'reasoning': '基于规则的分析',
        'model': 'rules'
    }

if __name__ == '__main__':
    print("=" * 50)
    print("DeepSeek 镜头分析测试服务器")
    print("=" * 50)
    print("访问: http://127.0.0.1:5001")
    print("=" * 50)
    
    # 检查配置
    api_key = os.getenv('DEEPSEEK_API_KEY')
    if not api_key:
        print("⚠️  警告: 未配置 DEEPSEEK_API_KEY")
        print("   将使用规则分析（降级模式）")
    else:
        print(f"✅ API Key: {api_key[:10]}...{api_key[-4:]}")
    
    print()
    
    app.run(debug=True, port=5001)