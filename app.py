import time
from flask import Flask, render_template, request, jsonify, redirect, url_for
import os
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = 'smart-writer-secret-key'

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

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)