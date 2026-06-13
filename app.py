import time
from flask import Flask, render_template, request, jsonify, redirect, url_for, session
import os
import json
import sys
import re

# 尝试导入OpenAI库
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

# 尝试导入dotenv
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# 添加agent目录到路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'agent'))
from script_agent import get_agent_response, reset_agent

app = Flask(__name__)
app.config['SECRET_KEY'] = 'smart-writer-secret-key'

# 文件上传配置
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 20 * 1024 * 1024  # 20MB
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

SCRIPTS_DIR = os.path.join(os.path.dirname(__file__), 'scripts')
os.makedirs(SCRIPTS_DIR, exist_ok=True)

sample_scripts = [
    {
        'id': '1',
        'title': '剑啸江湖',
        'author': '古龙',
        'created_at': '2024-01-15',
        'genre': '武侠',
        'status': '进行中',
        'word_count': 12500
    },
    {
        'id': '2',
        'title': '星际穿越',
        'author': '刘慈欣',
        'created_at': '2024-01-20',
        'genre': '科幻',
        'status': '已完成',
        'word_count': 28000
    },
    {
        'id': '3',
        'title': '雨夜迷踪',
        'author': '东野圭吾',
        'created_at': '2024-01-25',
        'genre': '悬疑',
        'status': '构思中',
        'word_count': 3500
    },
    {
        'id': '4',
        'title': '夏日恋歌',
        'author': '张爱玲',
        'created_at': '2024-02-01',
        'genre': '现代言情',
        'status': '进行中',
        'word_count': 18000
    },
    {
        'id': '5',
        'title': '大明宫词',
        'author': '二月河',
        'created_at': '2024-02-10',
        'genre': '历史',
        'status': '已完成',
        'word_count': 45000
    },
    {
        'id': '6',
        'title': '魔法学院',
        'author': 'J.K.罗琳',
        'created_at': '2024-02-15',
        'genre': '奇幻',
        'status': '构思中',
        'word_count': 8000
    },
    {
        'id': '7',
        'title': '都市猎人',
        'author': '海岩',
        'created_at': '2024-02-20',
        'genre': '都市',
        'status': '进行中',
        'word_count': 22000
    }
]

users = {
    'demo': 'demo123'
}

current_user = None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/landing')
def landing():
    return render_template('landing.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    global current_user
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username in users and users[username] == password:
            current_user = username
            return redirect(url_for('dashboard'))
        return render_template('login.html', error='用户名或密码错误')
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if not current_user:
        return redirect(url_for('login'))
    return render_template('dashboard.html', scripts=sample_scripts, user=current_user)

@app.route('/script/<script_id>')
def script_detail(script_id):
    if not current_user:
        return redirect(url_for('login'))
    script = next((s for s in sample_scripts if s['id'] == script_id), None)
    if not script:
        return "剧本不存在", 404
    
    script_file = os.path.join(SCRIPTS_DIR, f"{script_id}.json")
    if os.path.exists(script_file):
        with open(script_file, 'r', encoding='utf-8') as f:
            content = json.load(f)
    else:
        content = {
            'title': script['title'],
            'scenes': [
                {
                    'id': '1',
                    'title': '第一幕：开场',
                    'location': '咖啡馆',
                    'time': '下午',
                    'content': '（镜头缓缓推进，阳光透过落地窗洒在木质桌面上）\n\n小明：（轻轻搅拌着咖啡）今天的天气真不错。\n\n小红：（微笑）是啊，好久没这样放松过了。'
                }
            ]
        }
        with open(script_file, 'w', encoding='utf-8') as f:
            json.dump(content, f, ensure_ascii=False, indent=2)
    
    return render_template('editor.html', script=script, content=content)

@app.route('/api/save-script', methods=['POST'])
def save_script():
    data = request.json
    script_id = data.get('script_id')
    content = data.get('content')
    
    script_file = os.path.join(SCRIPTS_DIR, f"{script_id}.json")
    with open(script_file, 'w', encoding='utf-8') as f:
        json.dump(content, f, ensure_ascii=False, indent=2)
    
    return jsonify({'success': True})

@app.route('/api/convert', methods=['POST'])
def convert_novel():
    data = request.json
    print('收到转换请求:', data)
    
    return jsonify({
        'success': True,
        'message': '转换任务已提交',
        'task_id': 'task_' + str(int(time.time()))
    })

# 文件上传API
@app.route('/api/upload-novel', methods=['POST'])
def upload_novel():
    print('=== 收到文件上传请求 ===')
    print('请求方法:', request.method)
    print('文件列表:', request.files)
    
    if 'file' not in request.files:
        print('错误：未选择文件')
        return jsonify({'success': False, 'message': '未选择文件'}), 400
    
    file = request.files['file']
    print('文件名:', file.filename)
    print('文件类型:', file.content_type)
    print('文件大小:', file.content_length)
    
    if file.filename == '':
        print('错误：文件名为空')
        return jsonify({'success': False, 'message': '未选择文件'}), 400
    
    # 验证文件类型
    allowed_extensions = ['.txt', '.docx', '.pdf', '.epub']
    ext = os.path.splitext(file.filename)[1].lower()
    print('文件扩展名:', ext)
    
    if ext not in allowed_extensions:
        print('错误：不支持的文件格式')
        return jsonify({'success': False, 'message': '不支持的文件格式'}), 400
    
    # 保存文件
    filename = str(int(time.time())) + '_' + file.filename
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    print('保存路径:', filepath)
    
    try:
        file.save(filepath)
        print('文件保存成功')
    except Exception as e:
        print('文件保存失败:', str(e))
        return jsonify({'success': False, 'message': '文件保存失败: ' + str(e)}), 500
    
    # 分析小说内容
    analysis = analyze_novel(filepath)
    print('分析结果:', analysis)
    
    # 获取额外的表单字段（如果用户提供了）
    novel_name = request.form.get('novelName', '').strip()
    author = request.form.get('author', '').strip()
    novel_type = request.form.get('type', '')
    tags = request.form.get('tags', '')
    description = request.form.get('description', '').strip()
    collection = request.form.get('collection', '')
    
    print('额外字段 - 小说名称:', novel_name)
    print('额外字段 - 作者:', author)
    print('额外字段 - 类型:', novel_type)
    print('额外字段 - 合集:', collection)
    
    # 如果用户提供了小说名称或作者，使用用户提供的值
    if novel_name:
        analysis['title'] = novel_name
    if author:
        analysis['author'] = author
    
    # 如果用户指定了类型（不是AI自动分类），使用用户指定的类型
    if novel_type and novel_type != 'auto':
        # 映射前端类型到后端类型
        type_mapping = {
            'wuxia': '武侠',
            'scifi': '科幻',
            'mystery': '悬疑',
            'modern-romance': '言情',
            'historical': '历史',
            'fantasy': '奇幻',
            'urban': '都市'
        }
        analysis['genre'] = type_mapping.get(novel_type, novel_type)
    
    # 添加额外信息到分析结果
    analysis['user_tags'] = tags
    analysis['description'] = description
    analysis['collection'] = collection
    
    # 保存到session供后续使用
    session['novel_file'] = {
        'filename': file.filename,
        'filepath': filepath,
        'analysis': analysis
    }
    
    print('=== 上传完成 ===')
    
    return jsonify({
        'success': True,
        'message': '文件上传成功',
        'analysis': analysis
    })

# 获取当前会话中的小说数据
@app.route('/api/get-current-novel', methods=['GET'])
def get_current_novel():
    """获取当前会话中存储的小说数据"""
    novel_file = session.get('novel_file')
    
    if novel_file:
        print('🎬 [DEBUG] 获取当前小说成功')
        return jsonify({
            'success': True,
            'data': novel_file.get('analysis', {}),
            'filename': novel_file.get('filename', '')
        })
    else:
        print('🎬 [DEBUG] 当前会话中没有小说数据')
        return jsonify({'success': False, 'message': '没有找到当前小说'})

# 清除当前会话中的小说数据
@app.route('/api/clear-current-novel', methods=['POST'])
def clear_current_novel():
    """清除当前会话中的小说数据"""
    session.pop('novel_file', None)
    return jsonify({'success': True, 'message': '已清除当前小说'})

# 分析小说内容
def analyze_novel(filepath):
    # 读取文件内容
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()  # 读取完整内容
    except:
        content = ''
    
    # 分析角色（简单实现：提取可能的角色名称）
    # 只用前5000字符进行分析以提高性能
    analysis_content = content[:5000] if len(content) > 5000 else content
    potential_characters = extract_characters(analysis_content)
    
    # 分析类别
    genre = analyze_genre(analysis_content)
    
    # 提取作者和标题（从文件名或内容中）
    title, author = extract_metadata(filepath, analysis_content)
    
    return {
        'title': title,
        'author': author,
        'genre': genre,
        'characters': potential_characters[:10],  # 返回前10个可能的角色
        'estimated_chapters': estimate_chapters(content),
        'word_count': len(content),
        'content': content  # 返回完整的小说内容
    }

def extract_characters(text):
    # 简单的角色提取：查找可能是人名的词
    characters = []
    lines = text.split('\n')
    
    for line in lines[:50]:  # 只分析前50行
        # 查找对话中的角色名（格式如：小明：）
        if '：' in line or ':' in line:
            parts = line.split('：') if '：' in line else line.split(':')
            if len(parts) > 1:
                name = parts[0].strip()
                # 过滤掉太短或太长的名字
                if 1 <= len(name) <= 6 and name not in characters:
                    # 排除常见词
                    common_words = ['我', '你', '他', '她', '它', '我们', '你们', '他们', '这', '那', '什么', '怎么', '为什么']
                    if name not in common_words:
                        characters.append(name)
    
    return characters

def analyze_genre(text):
    text_lower = text.lower()
    
    genre_keywords = {
        '武侠': ['武侠', '江湖', '剑客', '武功', '门派', '盟主', '大侠', '宝剑', '内功', '轻功', '武林', '侠客'],
        '科幻': ['科幻', '宇宙', '飞船', '星际', '未来', '人工智能', '机器人', '时空', '量子', '外星', '科技'],
        '悬疑': ['悬疑', '谜团', '凶手', '侦探', '案件', '秘密', '谋杀', '真相', '线索', '犯罪', '诡异'],
        '言情': ['爱情', '恋爱', '心动', '甜蜜', '温柔', '浪漫', '约会', '告白', '思念', '情侣', '缘分'],
        '历史': ['历史', '朝代', '宫廷', '皇帝', '大臣', '古风', '古代', '王朝', '后宫', '将军', '文人'],
        '奇幻': ['奇幻', '魔法', '巫师', '精灵', '魔法学院', '龙', '咒语', '魔法阵', '异世界', '冒险'],
        '都市': ['都市', '城市', '职场', '生活', '现代', '公寓', '地铁', '咖啡馆', '办公室', '街道']
    }
    
    genre_scores = {genre: 0 for genre in genre_keywords}
    for genre, keywords in genre_keywords.items():
        for keyword in keywords:
            if keyword in text_lower:
                genre_scores[genre] += 1
    
    top_genre = max(genre_scores, key=genre_scores.get)
    if genre_scores[top_genre] == 0:
        top_genre = '都市'
    
    return top_genre

def extract_metadata(filepath, content):
    filename = os.path.basename(filepath)
    name_without_ext = os.path.splitext(filename)[0]
    
    # 尝试从文件名提取标题和作者（格式：作者-标题）
    if '-' in name_without_ext:
        parts = name_without_ext.split('-', 1)
        if len(parts) == 2:
            return parts[1].strip(), parts[0].strip()
    
    # 使用文件名作为标题
    return name_without_ext.replace('_', ' '), '未知'

def estimate_chapters(content):
    # 简单估算章节数
    chapter_markers = ['第', '章', '节', '卷', '部', '回']
    count = 0
    for marker in chapter_markers:
        count += content.count(marker)
    return max(1, count // 2)

@app.route('/api/generate-scene', methods=['POST'])
def generate_scene():
    data = request.json
    prompt = data.get('prompt', '')
    
    suggestions = [
        f"【场景建议】{prompt} - 建议设置在温馨的家庭环境中，通过细腻的对话展现人物情感。",
        f"【剧情发展】可以加入一个意外访客，打破当前的平静氛围，推动故事发展。",
        f"【角色塑造】让主角回忆起一段重要的往事，揭示其内心深处的秘密。"
    ]
    
    return jsonify({'suggestions': suggestions})

@app.route('/api/agent-chat', methods=['POST'])
def agent_chat():
    data = request.json
    message = data.get('message', '')
    scene_context = data.get('scene_context', None)
    
    try:
        response = get_agent_response(message, scene_context)
        return jsonify({
            'success': True,
            'response': response
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/agent-reset', methods=['POST'])
def agent_reset():
    reset_agent()
    return jsonify({'success': True})

@app.route('/api/analyze-style', methods=['POST'])
def analyze_style():
    data = request.json
    file_id = data.get('file_id')
    
    if not file_id:
        return jsonify({"genre": "urban", "mood": "neutral", "description": "现代都市"})
    
    script_file = os.path.join(SCRIPTS_DIR, f"{file_id}.json")
    if not os.path.exists(script_file):
        return jsonify({"genre": "urban", "mood": "neutral", "description": "现代都市"})
    
    try:
        with open(script_file, 'r', encoding='utf-8') as f:
            content = json.load(f)
        
        full_text = content.get('title', '') + '\n'
        for scene in content.get('scenes', []):
            full_text += scene.get('content', '') + '\n'
        
        sample_text = full_text[:2000]
        
        analysis_result = analyze_text_style(sample_text)
        return jsonify(analysis_result)
    
    except Exception as e:
        return jsonify({"genre": "urban", "mood": "neutral", "description": "现代都市"})

def analyze_text_style(text):
    text_lower = text.lower()
    
    genre_keywords = {
        'wuxia': ['武侠', '江湖', '剑客', '武功', '门派', '盟主', '大侠', '宝剑', '内功', '轻功', '江湖恩怨', '武林', '侠客'],
        'scifi': ['科幻', '宇宙', '飞船', '星际', '未来', '人工智能', '机器人', '时空', '量子', '外星', '科技', '赛博'],
        'mystery': ['悬疑', '谜团', '凶手', '侦探', '案件', '秘密', '谋杀', '真相', '线索', '犯罪', '诡异', '神秘'],
        'modern_romance': ['爱情', '恋爱', '心动', '甜蜜', '温柔', '浪漫', '约会', '告白', '思念', '幸福', '情侣', '缘分'],
        'historical': ['历史', '朝代', '宫廷', '皇帝', '大臣', '古风', '古代', '王朝', '后宫', '将军', '文人', '诗词'],
        'fantasy': ['奇幻', '魔法', '巫师', '精灵', '魔法学院', '龙', '咒语', '魔法阵', '神秘力量', '异世界', '冒险'],
        'urban': ['都市', '城市', '职场', '生活', '现代', '公寓', '地铁', '咖啡馆', '办公室', '街道', '夜晚']
    }
    
    mood_keywords = {
        'dark': ['黑暗', '恐怖', '死亡', '悲伤', '绝望', '阴影', '血腥', '惊悚', '恐惧', '阴森'],
        'warm': ['温暖', '温馨', '阳光', '幸福', '快乐', '甜蜜', '美好', '希望', '感动', '明亮'],
        'neutral': []
    }
    
    genre_scores = {genre: 0 for genre in genre_keywords}
    for genre, keywords in genre_keywords.items():
        for keyword in keywords:
            if keyword in text_lower:
                genre_scores[genre] += 1
    
    top_genre = max(genre_scores, key=genre_scores.get)
    if genre_scores[top_genre] == 0:
        top_genre = 'urban'
    
    mood_scores = {mood: 0 for mood in mood_keywords}
    for mood, keywords in mood_keywords.items():
        for keyword in keywords:
            if keyword in text_lower:
                mood_scores[mood] += 1
    
    top_mood = max(mood_scores, key=mood_scores.get)
    if mood_scores[top_mood] == 0:
        top_mood = 'neutral'
    
    genre_descriptions = {
        'wuxia': '古风武侠，江湖恩怨',
        'scifi': '科幻未来，星际探索',
        'mystery': '悬疑推理，谜团重重',
        'modern_romance': '现代言情，温馨浪漫',
        'historical': '历史古风，宫廷权谋',
        'fantasy': '奇幻魔法，神秘冒险',
        'urban': '现代都市，生活百态'
    }
    
    return {
        "genre": top_genre,
        "mood": top_mood,
        "description": genre_descriptions[top_genre]
    }

@app.route('/import')
def import_novel():
    if not current_user:
        return redirect(url_for('login'))
    return render_template('import.html')

@app.route('/ai-convert')
def ai_convert():
    if not current_user:
        return redirect(url_for('login'))
    return render_template('ai-convert.html', user=current_user)

@app.route('/advisor')
def advisor():
    if not current_user:
        return redirect(url_for('login'))
    return render_template('advisor.html', user=current_user)

@app.route('/dashboard-panel')
def dashboard_panel():
    return render_template('dashboard-panel.html')

@app.route('/writing-advisor')
def writing_advisor():
    if not current_user:
        return redirect(url_for('login'))
    return render_template('writing-advisor.html', user=current_user)

@app.route('/story-visualization')
def story_visualization():
    if not current_user:
        return redirect(url_for('login'))
    return render_template('story-visualization.html', user=current_user)

@app.route('/task-list')
def task_list():
    if not current_user:
        return redirect(url_for('login'))
    return render_template('task-list.html', user=current_user)

@app.route('/cloud-sync')
def cloud_sync():
    if not current_user:
        return redirect(url_for('login'))
    return render_template('cloud-sync.html', user=current_user)

@app.route('/preferences')
def preferences():
    if not current_user:
        return redirect(url_for('login'))
    return render_template('preferences.html', user=current_user)

@app.route('/help-center')
def help_center():
    if not current_user:
        return redirect(url_for('login'))
    return render_template('help-center.html', user=current_user)

@app.route('/logout')
def logout():
    global current_user
    current_user = None
    return redirect(url_for('index'))

# 镜头景别分析接口
@app.route('/api/analyze_scene', methods=['POST'])
def analyze_scene():
    try:
        print("🎬 [DEBUG] 收到 /api/analyze_scene 请求")
        
        # 获取请求数据
        data = request.get_json()
        print(f"🎬 [DEBUG] 请求数据: {data}")
        
        text = data.get('text', '')
        scene_index = data.get('scene_index', 1)
        
        print(f"🎬 [DEBUG] 文本长度: {len(text)}")
        print(f"🎬 [DEBUG] 场景索引: {scene_index}")
        
        # 验证输入
        if not text.strip():
            print("🎬 [DEBUG] 错误: 文本内容为空")
            return jsonify({'success': False, 'error': '文本内容不能为空'}), 400
        
        # 文本截断策略：最多分析3000字符
        MAX_TEXT_LENGTH = 3000
        text_to_analyze = text[:MAX_TEXT_LENGTH]
        is_truncated = len(text) > MAX_TEXT_LENGTH
        
        if is_truncated:
            print(f"🎬 [DEBUG] 文本已截断，原长度: {len(text)}, 截断后: {len(text_to_analyze)}")
        
        # 优先使用 DeepSeek 模型
        api_key = os.getenv('DEEPSEEK_API_KEY')
        base_url = os.getenv('DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1')
        
        print(f"🎬 [DEBUG] API Key 是否配置: {bool(api_key)}")
        print(f"🎬 [DEBUG] Base URL: {base_url}")
        
        if api_key and api_key != 'your-new-api-key-here' and api_key != 'your-deepseek-api-key-here':
            print("🎬 [DEBUG] 使用 DeepSeek 分析")
            # 使用 DeepSeek 分析
            result = analyze_with_deepseek(text_to_analyze, scene_index)
            if is_truncated:
                result['reasoning'] = f"（文本已截断至3000字符）{result.get('reasoning', '')}"
        elif OPENAI_AVAILABLE:
            print("🎬 [DEBUG] 降级到 OpenAI 分析")
            # 降级到 OpenAI
            result = analyze_with_llm_new_format(text_to_analyze, scene_index)
        else:
            print("🎬 [DEBUG] 降级到规则分析")
            # 降级到简单规则分析
            result = analyze_with_rules_new_format(text_to_analyze, scene_index)
        
        print(f"🎬 [DEBUG] 分析结果: {result}")
        return jsonify({'success': True, 'data': result})
    
    except Exception as e:
        print(f"🎬 [DEBUG] 分析场景时发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
        # 返回降级结果
        result = analyze_with_rules_new_format(text[:3000] if len(text) > 3000 else text, scene_index)
        return jsonify({'success': True, 'data': result, 'warning': '使用规则分析（未配置大模型）'})


def analyze_with_deepseek(text, scene_index):
    """使用 DeepSeek 大模型分析镜头景别（严格格式）"""
    try:
        # 从环境变量获取配置
        api_key = os.getenv('DEEPSEEK_API_KEY')
        base_url = os.getenv('DEEPSEEK_BASE_URL', 'https://api.deepseek.com/v1')
        model = os.getenv('LLM_MODEL', 'deepseek-chat')
        
        if not api_key or api_key in ['your-new-api-key-here', 'your-deepseek-api-key-here']:
            raise ValueError('请在 .env 文件中配置有效的 DEEPSEEK_API_KEY')
        
        client = OpenAI(api_key=api_key, base_url=base_url)
        
        # 专业的分镜师提示词（严格JSON格式）
        system_prompt = """你是一位资深电影分镜师和影视导演，精通镜头语言和视觉叙事。

**任务**：分析剧本片段，输出专业的镜头脚本建议。

**输出格式要求**：
请严格按照以下JSON格式输出，不要添加任何额外文本：
{
  "shot_types": ["中景", "近景", ...],
  "movement": "推/拉/摇/移/跟/无",
  "angle": "平视/俯视/仰视",
  "duration_suggestion": "约 X 秒",
  "emotion": "紧张/温馨/凄凉/激昂等",
  "reasoning": "为什么这样设计镜头"
}

**景别类型**（可多选）：
- 远景: 极远视角，展示宏大场景
- 全景: 人物全身及环境
- 中景: 膝盖以上，适合对话
- 近景: 胸部以上，突出表情
- 特写: 面部或局部细节

**镜头运动**（单选）：
- 推: 镜头靠近主体
- 拉: 镜头远离主体
- 摇: 镜头水平旋转
- 移: 镜头横向移动
- 跟: 镜头跟随主体
- 无: 固定镜头

**拍摄角度**（单选）：
- 平视: 客观中立视角
- 俯视: 从上往下拍摄
- 仰视: 从下往上拍摄

**情绪基调**：紧张、温馨、凄凉、激昂、悬疑、轻松、浪漫、悲壮等

**时长建议**：根据场景复杂度给出合理的拍摄时长（如：约 5 秒、约 10 秒）

**推理说明**：详细说明为什么选择这样的镜头设计，结合剧本内容分析。

请仔细分析剧本内容，给出专业、准确的镜头建议。
"""
        
        user_prompt = f"""请分析以下剧本片段（场景{scene_index}），并输出JSON格式的镜头脚本建议：

剧本内容：
{text}

输出格式：
{"""{
  "shot_types": ["中景", "近景"],
  "movement": "推/拉/摇/移/跟/无",
  "angle": "平视/俯视/仰视",
  "duration_suggestion": "约 X 秒",
  "emotion": "紧张/温馨/凄凉/激昂等",
  "reasoning": "为什么这样设计镜头"
}"""}"""
        
        # 调用 DeepSeek API（带超时处理）
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.3,
            max_tokens=800,
            timeout=30  # 30秒超时
        )
        
        # 解析响应
        result_text = response.choices[0].message.content.strip()
        print(f'DeepSeek 响应: {result_text[:200]}...')
        
        # 尝试解析 JSON
        try:
            # 移除可能的 markdown 代码块
            if result_text.startswith('```'):
                result_text = result_text.split('```')[1]
                if result_text.startswith('json'):
                    result_text = result_text[4:].strip()
            
            result = json.loads(result_text)
        except json.JSONDecodeError as e:
            print(f'JSON解析失败: {e}')
            # 如果解析失败，返回降级结果
            result = {
                'shot_types': ['中景'],
                'movement': '无',
                'angle': '平视',
                'duration_suggestion': '约 5 秒',
                'emotion': '中性',
                'reasoning': f'分析完成。{result_text[:200]}'
            }
        
        # 确保返回格式符合要求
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
        print(f'DeepSeek 分析失败: {str(e)}')
        raise e


def analyze_with_llm(text, scene_index):
    """使用大模型分析镜头景别"""
    try:
        # 从环境变量获取API密钥
        api_key = os.environ.get('OPENAI_API_KEY')
        base_url = os.environ.get('OPENAI_BASE_URL', 'https://api.openai.com/v1')
        
        if not api_key:
            raise ValueError('未配置OPENAI_API_KEY环境变量')
        
        client = OpenAI(api_key=api_key, base_url=base_url)
        
        # 构建提示词
        system_prompt = """你是一位专业的影视导演和剧本分析师。请分析以下剧本/小说片段，并给出专业的镜头语言建议。

输出格式要求：
- 必须是JSON格式，包含以下字段：
  - shot_types: 景别建议列表（如["全景", "中景", "近景", "特写"]）
  - movement: 镜头运动建议（如"推镜头", "拉镜头", "摇镜头", "移镜头", "固定镜头", "无特殊运动"）
  - reason: 分析理由，说明为什么推荐这样的镜头设计
  - transition: 景别变化顺序建议（如"全景→中景→近景"）

景别类型说明：
- 远景(LS): 展示宏大场景，交代环境
- 全景(FS): 展示人物全身及其所处环境
- 中景(MS): 展示人物膝盖以上，适合对话和动作
- 近景(MCU): 展示人物胸部以上，突出表情和神态
- 特写(CU): 展示人物面部或局部细节，强调情绪

镜头运动说明：
- 推镜头: 镜头逐渐靠近主体，用于聚焦
- 拉镜头: 镜头逐渐远离主体，用于展示环境
- 摇镜头: 镜头水平旋转，用于展示场景
- 移镜头: 镜头横向移动，用于跟踪运动
- 固定镜头: 镜头保持静止

请根据剧本内容，选择最适合的镜头方案。
"""
        
        user_prompt = f"""请分析以下剧本片段（场景{scene_index}），给出镜头景别和运动建议：

剧本内容：
{text}

请输出JSON格式的分析结果。"""
        
        # 调用大模型
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.3,  # 较低温度，保持一致性
            response_format={"type": "json_object"}
        )
        
        # 解析响应
        result = json.loads(response.choices[0].message.content)
        
        # 确保返回格式正确
        return {
            'scene_index': scene_index,
            'shot_types': result.get('shot_types', ['中景']),
            'movement': result.get('movement', '固定镜头'),
            'reason': result.get('reason', ''),
            'transition': result.get('transition', '')
        }
    
    except Exception as e:
        print(f'大模型分析失败，使用规则降级: {str(e)}')
        return analyze_with_rules(text, scene_index)


def analyze_with_rules(text, scene_index):
    """使用规则分析镜头景别（降级方案）"""
    text_lower = text.lower()
    
    # 场景类型判断
    has_description = any(keyword in text_lower for keyword in ['景色', '场景', '环境', '远处', '全景', '天空', '大地'])
    has_dialogue = any(keyword in text_lower for keyword in ['说', '道', '问', '答', '对话', '喊', '叫'])
    has_emotion = any(keyword in text_lower for keyword in ['眼神', '表情', '泪水', '微笑', '愤怒', '悲伤', '紧张', '害怕'])
    has_action = any(keyword in text_lower for keyword in ['走', '跑', '打', '跳', '动作', '攻击', '防守'])
    has_love = any(keyword in text_lower for keyword in ['爱', '亲吻', '拥抱', '心动', '温柔'])
    has_horror = any(keyword in text_lower for keyword in ['恐怖', '黑暗', '神秘', '诡异', '血腥'])
    has_battle = any(keyword in text_lower for keyword in ['战斗', '战争', '厮杀', '刀光剑影'])
    
    # 确定景别建议
    shot_types = []
    
    if has_description and len(text) > 200:
        shot_types.append('全景')
    
    if has_action or has_dialogue:
        shot_types.append('中景')
    
    if has_dialogue and len(text) < 150:
        shot_types.append('近景')
    
    if has_emotion:
        shot_types.append('特写')
    
    # 如果没有匹配的规则，默认使用中景
    if not shot_types:
        shot_types = ['中景']
    
    # 确定镜头运动
    movement = '固定镜头'
    if has_action or has_battle:
        movement = '移镜头'
    if has_description:
        movement = '摇镜头'
    
    # 确定拍摄角度
    angle = '平拍'
    if has_battle or has_horror:
        angle = '俯拍'
    if has_love or has_emotion:
        angle = '仰拍'
    
    # 确定情绪基调
    emotion = '中性'
    if has_battle or has_action:
        emotion = '紧张'
    if has_love:
        emotion = '温馨'
    if has_horror:
        emotion = '悬疑'
    if has_emotion and not has_battle:
        emotion = '感动'
    
    # 生成景别变化顺序
    transition = '→'.join(shot_types) if len(shot_types) > 1 else shot_types[0]
    
    # 生成分析理由
    reason_parts = []
    if has_description:
        reason_parts.append('场景描述较多，建议使用全景交代环境')
    if has_dialogue:
        reason_parts.append('包含对话内容，中景适合展现人物互动')
    if has_emotion:
        reason_parts.append('有情感描写，特写能突出人物表情')
    if has_action or has_battle:
        reason_parts.append('包含动作描写，移镜头适合跟踪动作')
    if has_love:
        reason_parts.append('温馨场景，仰拍可增强浪漫氛围')
    if has_horror:
        reason_parts.append('悬疑氛围，俯拍可增加压抑感')
    
    if not reason_parts:
        reason_parts.append('根据文本内容分析，建议使用中景拍摄')
    
    return {
        'scene_index': scene_index,
        'shot_types': shot_types,
        'movement': movement,
        'angle': angle,
        'emotion': emotion,
        'reason': '；'.join(reason_parts),
        'transition': transition
    }


def analyze_with_rules_new_format(text, scene_index):
    """使用规则分析镜头景别（新格式 - 严格格式）"""
    text_lower = text.lower()
    
    # 场景类型判断
    has_description = any(keyword in text_lower for keyword in ['景色', '场景', '环境', '远处', '全景', '天空', '大地'])
    has_dialogue = any(keyword in text_lower for keyword in ['说', '道', '问', '答', '对话', '喊', '叫'])
    has_emotion = any(keyword in text_lower for keyword in ['眼神', '表情', '泪水', '微笑', '愤怒', '悲伤', '紧张', '害怕'])
    has_action = any(keyword in text_lower for keyword in ['走', '跑', '打', '跳', '动作', '攻击', '防守'])
    has_love = any(keyword in text_lower for keyword in ['爱', '亲吻', '拥抱', '心动', '温柔'])
    has_horror = any(keyword in text_lower for keyword in ['恐怖', '黑暗', '神秘', '诡异', '血腥'])
    has_battle = any(keyword in text_lower for keyword in ['战斗', '战争', '厮杀', '刀光剑影'])
    
    # 确定景别建议
    shot_types = []
    if has_description and len(text) > 200:
        shot_types.append('全景')
    if has_action or has_dialogue:
        shot_types.append('中景')
    if has_dialogue and len(text) < 150:
        shot_types.append('近景')
    if has_emotion:
        shot_types.append('特写')
    if not shot_types:
        shot_types = ['中景']
    
    # 确定镜头运动（新格式）
    movement = '无'
    if has_action or has_battle:
        movement = '移'
    elif has_description:
        movement = '摇'
    
    # 确定拍摄角度（新格式）
    angle = '平视'
    if has_battle or has_horror:
        angle = '俯视'
    elif has_love or has_emotion:
        angle = '仰视'
    
    # 确定情绪基调
    emotion = '中性'
    if has_battle or has_action:
        emotion = '紧张'
    elif has_love:
        emotion = '温馨'
    elif has_horror:
        emotion = '悬疑'
    elif has_emotion and not has_battle:
        emotion = '凄凉'
    
    # 确定时长建议
    duration = '约 5 秒'
    if len(text) > 300:
        duration = '约 10 秒'
    elif len(text) > 500:
        duration = '约 15 秒'
    
    # 生成推理说明
    reason_parts = []
    if has_description:
        reason_parts.append('场景包含环境描写，全景可交代整体氛围')
    if has_dialogue:
        reason_parts.append('包含对话内容，中景适合展现人物互动')
    if has_emotion:
        reason_parts.append('有情感描写，特写能突出人物表情细节')
    if has_action or has_battle:
        reason_parts.append('包含动作描写，移镜头适合跟踪动作')
    if has_love:
        reason_parts.append('温馨场景，仰视角度可增强浪漫氛围')
    if has_horror:
        reason_parts.append('悬疑氛围，俯视角度可增加压抑感')
    
    if not reason_parts:
        reason_parts.append('根据文本内容分析，建议使用中景拍摄')
    
    return {
        'scene_index': scene_index,
        'shot_types': shot_types,
        'movement': movement,
        'angle': angle,
        'duration_suggestion': duration,
        'emotion': emotion,
        'reasoning': '；'.join(reason_parts)
    }


def analyze_with_llm_new_format(text, scene_index):
    """使用 OpenAI 大模型分析镜头景别（新格式）"""
    try:
        api_key = os.getenv('OPENAI_API_KEY')
        base_url = os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')
        
        if not api_key or api_key == 'your-openai-api-key-here':
            return analyze_with_rules_new_format(text, scene_index)
        
        client = OpenAI(api_key=api_key, base_url=base_url)
        
        system_prompt = """你是一位资深电影分镜师，精通镜头语言。
        
**输出格式**（JSON）：
{
  "shot_types": ["中景", "近景"],
  "movement": "推/拉/摇/移/跟/无",
  "angle": "平视/俯视/仰视",
  "duration_suggestion": "约 X 秒",
  "emotion": "紧张/温馨/凄凉/激昂等",
  "reasoning": "分析理由"
}"""
        
        user_prompt = f"""分析剧本片段（场景{scene_index}）：\n{text}\n\n请输出JSON格式的镜头建议。"""
        
        response = client.chat.completions.create(
            model='gpt-3.5-turbo',
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.3,
            max_tokens=500
        )
        
        result_text = response.choices[0].message.content.strip()
        
        try:
            if result_text.startswith('```'):
                result_text = result_text.split('```')[1]
                if result_text.startswith('json'):
                    result_text = result_text[4:].strip()
            result = json.loads(result_text)
        except json.JSONDecodeError:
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
            'model': 'openai'
        }
    
    except Exception as e:
        print(f'OpenAI分析失败: {e}')
        return analyze_with_rules_new_format(text, scene_index)


# 批量分析多个场景接口
@app.route('/api/analyze_scenes', methods=['POST'])
def analyze_scenes():
    try:
        data = request.get_json()
        scenes = data.get('scenes', [])
        
        if not scenes:
            return jsonify({'success': False, 'error': '场景列表不能为空'}), 400
        
        results = []
        for i, scene in enumerate(scenes, 1):
            text = scene.get('text', '')
            scene_index = scene.get('index', i)
            
            if text.strip():
                if OPENAI_AVAILABLE:
                    result = analyze_with_llm(text, scene_index)
                else:
                    result = analyze_with_rules(text, scene_index)
                results.append(result)
        
        return jsonify({'success': True, 'data': results})
    
    except Exception as e:
        print(f'批量分析场景时发生错误: {str(e)}')
        return jsonify({'success': False, 'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)