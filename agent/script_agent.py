#!/usr/bin/env python3
"""
编剧顾问Agent - 专为剧本创作设计的智能助手

功能特点：
1. 自然语言理解：理解用户的剧本创作需求
2. 对话记忆：记住上下文，避免重复回答
3. 剧本分析：分析场景、角色、对话
4. 创意生成：提供创作灵感和建议
5. 格式转换：支持剧本格式处理
"""

import json
import re
from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

@dataclass
class Message:
    """消息数据结构"""
    role: str  # 'user' or 'assistant'
    content: str
    timestamp: str

@dataclass
class SceneContext:
    """场景上下文"""
    scene_id: str
    scene_name: str
    location: str
    time: str
    characters: List[str]
    content: str

class ScriptAgent:
    """编剧顾问Agent"""
    
    def __init__(self):
        self.conversation_history: List[Message] = []
        self.current_scene: Optional[SceneContext] = None
        self.last_responses: List[str] = []  # 用于避免重复回答
        self.max_history_length = 20
        self.max_response_history = 5
        
    def set_scene_context(self, scene_data: Dict[str, Any]):
        """设置当前场景上下文"""
        self.current_scene = SceneContext(
            scene_id=scene_data.get('id', ''),
            scene_name=scene_data.get('name', ''),
            location=scene_data.get('location', ''),
            time=scene_data.get('time', ''),
            characters=scene_data.get('characters', '').split('、'),
            content=scene_data.get('preview', '')
        )
        
    def add_message(self, role: str, content: str):
        """添加消息到对话历史"""
        message = Message(
            role=role,
            content=content,
            timestamp=datetime.now().isoformat()
        )
        self.conversation_history.append(message)
        
        # 保持历史长度限制
        if len(self.conversation_history) > self.max_history_length:
            self.conversation_history = self.conversation_history[-self.max_history_length:]
    
    def is_repetitive(self, response: str) -> bool:
        """检查是否重复回答"""
        response_clean = self._clean_text(response)
        
        for last_response in self.last_responses:
            last_clean = self._clean_text(last_response)
            # 使用Jaccard相似度检测重复
            similarity = self._jaccard_similarity(response_clean, last_clean)
            if similarity > 0.7:
                return True
        
        return False
    
    def _clean_text(self, text: str) -> str:
        """清洗文本用于相似度比较"""
        text = text.lower().strip()
        text = re.sub(r'[^\w\s]', '', text)
        text = re.sub(r'\s+', ' ', text)
        return text
    
    def _jaccard_similarity(self, text1: str, text2: str) -> float:
        """计算Jaccard相似度"""
        set1 = set(text1.split())
        set2 = set(text2.split())
        
        if not set1 or not set2:
            return 0.0
        
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        
        return intersection / union if union > 0 else 0.0
    
    def get_context_summary(self) -> str:
        """获取上下文摘要"""
        if not self.current_scene:
            return "当前没有选择场景"
        
        return f"""当前场景：{self.current_scene.scene_name}
地点：{self.current_scene.location}
时间：{self.current_scene.time}
人物：{', '.join(self.current_scene.characters)}
"""
    
    def analyze_intent(self, user_input: str) -> str:
        """分析用户意图 - 支持更自然的对话理解"""
        user_input_lower = user_input.lower()
        
        # 优先级排序：更具体的意图先匹配
        intent_patterns = [
            # 问候类
            {'intent': 'greeting', 'keywords': ['你好', '您好', '嗨', '哈喽', 'hi', 'hello', '嗨喽', '你好啊']},
            # 感谢类
            {'intent': 'thank', 'keywords': ['谢谢', '感谢', '辛苦了', '谢谢啦', '多谢']},
            # 帮助类
            {'intent': 'help', 'keywords': ['帮助', '功能', '介绍', '使用', '能干什么', '作用', '怎么用', '功能介绍']},
            # 继续对话类
            {'intent': 'continue', 'keywords': ['继续', '接着', '然后呢', '接下来呢', '之后呢', '然后', '接着说']},
            # 具体剧本分析类
            {'intent': 'scene_analysis', 'keywords': ['分析这个场景', '场景分析', '节奏分析', '结构分析', '评估场景']},
            {'intent': 'dialogue_optimization', 'keywords': ['优化对话', '对话建议', '台词修改', '对白优化']},
            {'intent': 'character_development', 'keywords': ['角色分析', '人物设定', '角色背景', '人物塑造']},
            {'intent': 'scene_connection', 'keywords': ['场景衔接', '过渡方式', '下一场', '场景连接']},
            {'intent': 'creative_idea', 'keywords': ['创意灵感', '给个想法', '构思建议', '设计思路']},
            {'intent': 'format_check', 'keywords': ['格式检查', '规范检查', '剧本格式', '写法规范']},
            {'intent': 'plot_development', 'keywords': ['剧情发展', '故事走向', '情节建议', '主线设计']},
            {'intent': 'emotion_analysis', 'keywords': ['情绪分析', '氛围营造', '情感描写', '气氛渲染']},
            # 通用动作类（优先级较低）
            {'intent': 'request_analysis', 'keywords': ['分析', '评估', '评价', '看看']},
            {'intent': 'request_optimize', 'keywords': ['优化', '改进', '改善', '提升']},
            {'intent': 'request_idea', 'keywords': ['创意', '灵感', '想法', '点子', '构思']},
            # 疑问类（优先级最低）
            {'intent': 'question', 'keywords': ['什么', '为什么', '怎么', '如何', '吗', '是不是', '有没有']},
        ]
        
        # 首先检查是否有明确的意图匹配
        for pattern in intent_patterns:
            for keyword in pattern['keywords']:
                if keyword in user_input_lower:
                    return pattern['intent']
        
        # 检查是否包含特定剧本相关词汇
        script_keywords = {
            'scene_rhythm': ['节奏', '快慢', '紧张', '舒缓', '节奏慢', '节奏快'],
            'dialogue': ['对话', '台词', '对白', '说话', '话术'],
            'character': ['角色', '人物', '性格', '背景', '设定', '塑造'],
            'plot': ['剧情', '故事', '发展', '情节', '主线'],
            'emotion': ['情绪', '情感', '氛围', '感觉'],
            'connection': ['衔接', '过渡', '连接'],
            'format': ['格式', '规范', '写法']
        }
        
        for intent, keywords in script_keywords.items():
            for keyword in keywords:
                if keyword in user_input_lower:
                    return intent
        
        return 'general'  # 通用对话
    
    def get_conversation_history(self, limit: int = 5) -> str:
        """获取对话历史摘要"""
        history = self.conversation_history[-limit:]
        history_str = ""
        for msg in history:
            role = "用户" if msg.role == "user" else "助手"
            history_str += f"{role}：{msg.content}\n"
        return history_str
    
    def generate_response(self, user_input: str) -> str:
        """生成响应"""
        intent = self.analyze_intent(user_input)
        self.add_message('user', user_input)
        
        response = self._generate_response_by_intent(intent, user_input)
        
        # 检查重复
        max_attempts = 3
        attempts = 0
        while self.is_repetitive(response) and attempts < max_attempts:
            response = self._generate_response_by_intent(intent, user_input, force_variation=True)
            attempts += 1
        
        self.add_message('assistant', response)
        self.last_responses.append(response)
        
        # 保持响应历史限制
        if len(self.last_responses) > self.max_response_history:
            self.last_responses = self.last_responses[-self.max_response_history:]
        
        return response
    
    def _generate_response_by_intent(self, intent: str, user_input: str, force_variation: bool = False) -> str:
        """根据意图生成响应"""
        responses = {
            'greeting': self._respond_greeting,
            'scene_analysis': self._respond_scene_analysis,
            'dialogue_optimization': self._respond_dialogue_optimization,
            'character_development': self._respond_character_development,
            'scene_connection': self._respond_scene_connection,
            'creative_idea': self._respond_creative_idea,
            'format_check': self._respond_format_check,
            'plot_development': self._respond_plot_development,
            'emotion_analysis': self._respond_emotion_analysis,
            'help': self._respond_help,
            'thank': self._respond_thank,
            'general_chat': self._respond_general_chat,
            'continue': self._respond_continue,
            'general': self._respond_general,
            # 新增意图处理
            'request_analysis': self._respond_request_analysis,
            'request_optimize': self._respond_request_optimize,
            'request_idea': self._respond_request_idea,
            'question': self._respond_question,
            'scene_rhythm': self._respond_scene_rhythm,
            'dialogue': self._respond_dialogue,
            'character': self._respond_character,
            'plot': self._respond_plot,
            'emotion': self._respond_emotion,
            'connection': self._respond_connection,
            'format': self._respond_format
        }
        
        handler = responses.get(intent, self._respond_general)
        return handler(user_input, force_variation)
    
    def _respond_greeting(self, user_input: str, force_variation: bool = False) -> str:
        greetings = [
            f"你好！我是你的编剧顾问。{self.get_context_summary()}请问需要我帮你分析剧本、优化对话，还是探讨剧情发展呢？",
            f"您好！很高兴为您服务。{self.get_context_summary()}您想从哪个方面开始讨论剧本呢？",
            f"嗨！我是编剧顾问。{self.get_context_summary()}今天想探讨剧本的哪个部分？"
        ]
        return greetings[0] if not force_variation else greetings[1]
    
    def _respond_scene_analysis(self, user_input: str, force_variation: bool = False) -> str:
        if not self.current_scene:
            return "请先选择一个场景，我才能为您进行分析。"
        
        content = self.current_scene.content
        
        # 分析场景要素
        has_description = len(content) > 50
        has_dialogue = '：' in content or '说' in content
        has_action = '(' in content or ')' in content
        
        analysis = f"""## 📊 场景分析报告

**场景名称：** {self.current_scene.scene_name}

**基本信息：**
- 地点：{self.current_scene.location}
- 时间：{self.current_scene.time}
- 出场人物：{', '.join(self.current_scene.characters)}

**内容分析：**
"""
        
        if has_description:
            analysis += "- ✅ 环境描写充足，有助于建立场景氛围\n"
        else:
            analysis += "- ⚠️ 建议增加环境描写，增强画面感\n"
        
        if has_dialogue:
            analysis += "- ✅ 包含对话，推动剧情发展\n"
        else:
            analysis += "- ⚠️ 当前场景缺少对话，可以考虑加入角色互动\n"
        
        if has_action:
            analysis += "- ✅ 动作描写丰富，增强表现力\n"
        else:
            analysis += "- ⚠️ 可以增加动作描写，让场景更生动\n"
        
        analysis += f"""
**节奏评估：**
当前场景{'偏慢' if len(content) < 100 else '适中' if len(content) < 200 else '偏快'}，{'适合作为开场铺垫' if len(content) < 100 else '节奏把控良好' if len(content) < 200 else '建议适当放缓，增加细节描写'}。

**优化建议：**
1. {'增强环境音效描写' if has_description else '增加场景细节描写'}
2. {'丰富角色动作表情' if has_action else '添加角色动作描写'}
3. {'考虑加入小冲突点' if has_dialogue else '增加角色对话互动'}
"""
        
        return analysis
    
    def _respond_dialogue_optimization(self, user_input: str, force_variation: bool = False) -> str:
        if not self.current_scene:
            return "请先选择一个场景，我才能为您分析对话。"
        
        content = self.current_scene.content
        dialogues = re.findall(r'([\u4e00-\u9fa5]+)：([^（）\n]+)', content)
        
        if not dialogues:
            return f"""## 💬 对话分析

当前场景「{self.current_scene.scene_name}」中暂未发现明确的对话内容。

**建议：**
1. 添加角色对话可以让场景更加生动
2. 对话应符合角色性格和身份
3. 可以通过对话揭示角色关系和推动剧情
"""
        
        analysis = f"""## 💬 对话优化建议

**当前场景对话数量：** {len(dialogues)} 句

**对话内容：**
"""
        
        for i, (character, line) in enumerate(dialogues, 1):
            line_length = len(line)
            analysis += f"{i}. **{character}**：{line}\n"
            analysis += f"   - 字数：{line_length}字\n"
            if line_length > 30:
                analysis += "   - ⚠️ 台词较长，建议拆分\n"
            elif line_length < 5:
                analysis += "   - ⚠️ 台词较短，可以增加细节\n"
        
        analysis += f"""
**优化建议：**
1. **增加潜台词**：通过停顿和省略号表现角色内心活动
   ```
   {dialogues[0][0]}：(犹豫片刻)这件事...我需要考虑一下
   ```

2. **添加动作描写**：让对话更具画面感
   ```
   {dialogues[0][0]}：(轻轻抚摸着手中的剑)你确定要这么做吗？
   ```

3. **使用方言或口头禅**：增强角色辨识度
   ```
   王胖子：(拍着肚子)我说这位小兄弟，你可真是个爽快人！
   ```

4. **注意节奏**：长短句结合，避免单调
"""
        
        return analysis
    
    def _respond_character_development(self, user_input: str, force_variation: bool = False) -> str:
        if not self.current_scene:
            return "请先选择一个场景，我才能为您分析角色。"
        
        characters = self.current_scene.characters
        
        analysis = f"""## 🎭 角色塑造分析

**当前场景出场人物：** {', '.join(characters)}

"""
        
        # 为每个角色提供背景设定建议
        for character in characters:
            analysis += f"### {character}\n\n"
            analysis += f"**身份推测方向：**\n"
            analysis += f"- 🔹 神秘背景：{character}的过去可能隐藏着不为人知的秘密\n"
            analysis += f"- 🔹 特殊技能：{character}可能拥有独特的技能或天赋\n"
            analysis += f"- 🔹 内心冲突：{character}可能面临艰难的选择\n\n"
            
            analysis += f"**人物弧线建议：**\n"
            analysis += f"- **开场状态**：{character}当前的状态和目标\n"
            analysis += f"- **成长挑战**：{character}需要克服的困难\n"
            analysis += f"- **蜕变时刻**：{character}实现成长的关键场景\n\n"
        
        analysis += """
**角色关系网络：**
"""
        
        if len(characters) >= 2:
            for i, char1 in enumerate(characters):
                for char2 in characters[i+1:]:
                    analysis += f"- {char1} ↔ {char2}：可以设定为{'盟友' if i % 2 == 0 else '对手'}关系\n"
        
        analysis += """
**细节丰富建议：**
1. 给角色设计一个标志性动作或习惯
2. 设定角色的口头禅或特殊表达方式
3. 设计角色的弱点或秘密
4. 考虑角色的成长弧线和人物转变
"""
        
        return analysis
    
    def _respond_scene_connection(self, user_input: str, force_variation: bool = False) -> str:
        if not self.current_scene:
            return "请先选择一个场景，我才能为您提供衔接建议。"
        
        connections = [
            {
                'style': '直接切入',
                'description': '快速切换到下一场景',
                'example': f"(镜头一转，{self.current_scene.location}外)\n\n【下一场景名称】"
            },
            {
                'style': '蒙太奇过渡',
                'description': '通过画面元素连接',
                'example': f"({self.current_scene.characters[0]}的特写 → 逐渐淡出 → 新场景淡入)\n\n旁白：时间过得很快..."
            },
            {
                'style': '悬念钩子',
                'description': '在结尾留下悬念',
                'example': f"{self.current_scene.characters[0]}：(突然警觉)谁？！\n\n(远处传来脚步声...)\n\n【下一场场景】"
            },
            {
                'style': '情绪延续',
                'description': '保持情绪连贯性',
                'example': f"(悲伤的音乐持续...)\n\n{self.current_scene.characters[0]}独自一人走向远方...\n\n【下一场景】"
            }
        ]
        
        analysis = f"""## 🔗 场景衔接建议

**当前场景：** {self.current_scene.scene_name}

**可用衔接方式：**
"""
        
        for conn in connections:
            analysis += f"""
### {conn['style']}
**特点：** {conn['description']}

**示例：**
```
{conn['example']}
```
"""
        
        analysis += """
**选择建议：**
- 如果节奏紧张：使用「直接切入」或「悬念钩子」
- 如果需要过渡：使用「蒙太奇过渡」
- 如果情绪重要：使用「情绪延续」

**注意事项：**
1. 保持场景之间的逻辑联系
2. 注意时间线的合理性
3. 考虑观众的情绪体验
"""
        
        return analysis
    
    def _respond_creative_idea(self, user_input: str, force_variation: bool = False) -> str:
        if not self.current_scene:
            return "请先选择一个场景，我才能为您提供创意灵感。"
        
        ideas = [
            {
                'category': '视觉创意',
                'ideas': [
                    f"用{self.current_scene.time}的光影变化来暗示角色的内心变化",
                    f"设计一个独特的镜头运动：从远景缓缓推进到{self.current_scene.characters[0]}的面部表情",
                    f"利用{self.current_scene.location}的环境元素作为隐喻（如飘落的花瓣代表逝去的时光）"
                ]
            },
            {
                'category': '剧情创意',
                'ideas': [
                    f"让{self.current_scene.characters[0]}在这个场景中做出一个改变命运的决定",
                    f"引入一个神秘的道具，成为后续剧情的关键线索",
                    f"设置一个反转：表面平静的场景下隐藏着巨大的阴谋"
                ]
            },
            {
                'category': '角色创意',
                'ideas': [
                    f"给{self.current_scene.characters[0]}设计一个与{self.current_scene.location}相关的回忆片段",
                    f"让角色在这个场景中展现出不为人知的一面",
                    f"通过细微的动作揭示角色的真实性格"
                ]
            }
        ]
        
        analysis = f"""## 💡 创意灵感

**场景：** {self.current_scene.scene_name}

"""
        
        for category in ideas:
            analysis += f"### {category['category']}\n\n"
            for i, idea in enumerate(category['ideas'], 1):
                analysis += f"{i}. {idea}\n"
            analysis += "\n"
        
        analysis += """
**创意技巧：**
1. **反向思考**：如果这是一个悲剧场景，尝试用喜剧手法表现
2. **感官体验**：除了视觉，加入声音、气味、触感的描写
3. **对比手法**：用反差来突出主题
4. **留白艺术**：适当的留白让观众自行想象

需要我深入展开哪个创意方向吗？
"""
        
        return analysis
    
    def _respond_format_check(self, user_input: str, force_variation: bool = False) -> str:
        format_rules = [
            {
                'rule': '场景标题',
                'correct': '场景1：城门外',
                'incorrect': '第一幕 城外',
                'description': '使用「场景X：名称」的格式'
            },
            {
                'rule': '人物名称',
                'correct': '沈浪：(表情严肃)你是谁？',
                'incorrect': '沈浪说：你是谁？',
                'description': '人物名后使用全角冒号「：」'
            },
            {
                'rule': '动作描写',
                'correct': '(他缓缓站起身，目光坚定)',
                'incorrect': '他缓缓站起身，目光坚定。',
                'description': '动作描写用圆括号「()」包裹'
            },
            {
                'rule': '场景信息',
                'correct': '【金陵城·城门外 / 白天】',
                'incorrect': '在金陵城的城门外，白天的时候',
                'description': '场景信息用方括号「【】」包裹'
            }
        ]
        
        analysis = """## 📝 格式规范检查

**剧本标准格式指南：**

"""
        
        for rule in format_rules:
            analysis += f"""### {rule['rule']}

**正确格式：**
```
{rule['correct']}
```

**常见错误：**
```
{rule['incorrect']}
```

**说明：** {rule['description']}

"""
        
        analysis += """
**格式检查清单：**
- ✅ 场景标题格式正确
- ✅ 人物名称后使用全角冒号
- ✅ 动作描写用圆括号包裹
- ✅ 场景信息用方括号包裹
- ✅ 对话单独成行
- ✅ 使用标准标点符号

**工具建议：**
- 可以使用Fountain格式进行专业剧本写作
- 导出时支持YAML和Fountain两种格式
"""
        
        return analysis
    
    def _respond_plot_development(self, user_input: str, force_variation: bool = False) -> str:
        if not self.current_scene:
            return "请先选择一个场景，我才能为您分析剧情发展。"
        
        plot_points = [
            {
                'type': '伏笔设置',
                'suggestion': f"在{self.current_scene.scene_name}中埋下一个伏笔，例如{self.current_scene.characters[0]}无意中发现的一件物品",
                'payoff': '在后续章节中揭示这个伏笔的意义'
            },
            {
                'type': '冲突升级',
                'suggestion': f"让{self.current_scene.characters[0]}面临一个艰难的选择，推动剧情发展",
                'payoff': '选择的后果将影响整个故事走向'
            },
            {
                'type': '人物转变',
                'suggestion': f"在这个场景中，{self.current_scene.characters[0]}经历一次重要的成长或转变",
                'payoff': '为后续的人物弧线奠定基础'
            },
            {
                'type': '信息揭示',
                'suggestion': f"揭示关于{self.current_scene.characters[0]}的一个重要秘密",
                'payoff': '改变观众对角色的认知'
            }
        ]
        
        analysis = f"""## 📖 剧情发展建议

**当前场景：** {self.current_scene.scene_name}

**剧情发展方向：**
"""
        
        for point in plot_points:
            analysis += f"""
### {point['type']}

**建议：** {point['suggestion']}

**预期效果：** {point['payoff']}
"""
        
        analysis += """
**剧情结构建议：**
- **起**：建立场景和人物状态
- **承**：引入冲突或问题
- **转**：发生转折或揭示秘密
- **合**：解决问题或留下悬念

**节奏建议：**
- 每5-8场戏设置一个小高潮
- 保持紧张感和放松感的交替
- 适当设置悬念，吸引读者继续阅读

需要我帮您细化某个剧情方向吗？
"""
        
        return analysis
    
    def _respond_emotion_analysis(self, user_input: str, force_variation: bool = False) -> str:
        if not self.current_scene:
            return "请先选择一个场景，我才能为您分析情绪。"
        
        content = self.current_scene.content
        
        # 简单的情绪分析
        emotion_keywords = {
            '紧张': ['紧张', '警惕', '危机', '冲突', '对峙'],
            '悲伤': ['悲伤', '难过', '哭泣', '离别', '失去'],
            '喜悦': ['喜悦', '开心', '欢笑', '庆祝', '重逢'],
            '神秘': ['神秘', '秘密', '未知', '诡异', '悬疑'],
            '温馨': ['温馨', '温暖', '感动', '关怀', '幸福']
        }
        
        detected_emotions = []
        for emotion, keywords in emotion_keywords.items():
            for keyword in keywords:
                if keyword in content:
                    detected_emotions.append(emotion)
                    break
        
        if not detected_emotions:
            detected_emotions = ['平和']
        
        analysis = f"""## 😊 情绪分析

**场景：** {self.current_scene.scene_name}

**当前情绪基调：** {', '.join(detected_emotions)}

**情绪强度评估：** {'高' if len(content) > 150 else '中' if len(content) > 80 else '低'}

**情绪营造建议：**
"""
        
        emotion_suggestions = {
            '紧张': [
                '使用短促的句子和感叹号',
                '增加动作描写，表现角色的不安',
                '设置倒计时或时间限制',
                '使用环境音效增强紧张感'
            ],
            '悲伤': [
                '使用缓慢的节奏和长句',
                '描写角色的细微表情和动作',
                '利用天气或环境烘托气氛',
                '适当留白，让情感自然流露'
            ],
            '喜悦': [
                '使用明亮的词汇和积极的描写',
                '加入细节描写表现角色的愉悦',
                '可以适当加入幽默元素',
                '使用轻快的节奏'
            ],
            '神秘': [
                '设置未解之谜或悬念',
                '使用模糊或暗示性的描写',
                '控制信息披露的节奏',
                '利用光影和声音营造神秘氛围'
            ],
            '温馨': [
                '描写角色之间的温暖互动',
                '使用柔和的词汇和比喻',
                '关注细节，展现生活气息',
                '营造安全舒适的场景感'
            ],
            '平和': [
                '使用平稳的叙述节奏',
                '描写环境细节，建立氛围',
                '可以为后续冲突做铺垫',
                '适当展现角色的内心活动'
            ]
        }
        
        for emotion in detected_emotions:
            suggestions = emotion_suggestions.get(emotion, emotion_suggestions['平和'])
            analysis += f"\n### {emotion}氛围营造\n\n"
            for i, suggestion in enumerate(suggestions, 1):
                analysis += f"{i}. {suggestion}\n"
        
        analysis += """

**情绪曲线建议：**
- 避免情绪单调，保持适当变化
- 注意情绪的铺垫和释放
- 利用场景切换来调整情绪节奏
"""
        
        return analysis
    
    def _respond_help(self, user_input: str, force_variation: bool = False) -> str:
        help_text = """## 🆘 帮助指南

我是您的编剧顾问，可以帮助您：

### 剧本分析
- **节奏分析**：分析场景节奏和结构
- **对话优化**：提供对话改进建议
- **角色塑造**：帮助设计角色背景和发展

### 创意支持
- **场景衔接**：提供场景过渡建议
- **剧情发展**：探讨剧情走向和伏笔设置
- **创意灵感**：提供创作灵感和想法

### 格式工具
- **格式检查**：检查剧本格式规范
- **格式转换**：支持多种格式导出

### 使用方式
直接用自然语言描述您的需求即可，例如：
- "帮我分析这个场景的节奏"
- "如何让这段对话更生动"
- "给这个角色设计背景故事"

### 快捷按钮
点击下方的快捷按钮可以快速开始：
- 分析节奏
- 优化对话  
- 角色背景建议
- 下一场衔接

有什么问题随时问我！
"""
        return help_text
    
    def _respond_thank(self, user_input: str, force_variation: bool = False) -> str:
        responses = [
            "不客气！很高兴能帮到您。如果还有其他问题，随时可以问我。",
            "不用谢！希望我的建议对您有帮助。继续加油创作吧！",
            "感谢您的信任！如果需要进一步的帮助，请随时告诉我。"
        ]
        return responses[0] if not force_variation else responses[1]
    
    def _respond_general_chat(self, user_input: str, force_variation: bool = False) -> str:
        """通用聊天响应 - 针对用户的日常问题"""
        if not self.current_scene:
            return self._respond_general(user_input, force_variation)
        
        # 针对"什么"、"为什么"、"能不能"等问题的回复
        responses = [
            f"关于当前场景「{self.current_scene.scene_name}」，您想了解哪方面的信息呢？我可以帮您分析节奏、对话、角色等内容。",
            f"在「{self.current_scene.scene_name}」这个场景中，您有什么具体想问的吗？比如人物关系、剧情发展方向等等。",
            f"我来帮您解答！请问您具体想了解「{self.current_scene.scene_name}」的哪个方面？"
        ]
        
        return responses[0] if not force_variation else responses[1]
    
    def _respond_continue(self, user_input: str, force_variation: bool = False) -> str:
        """继续对话响应"""
        if not self.current_scene:
            return "请先选择一个场景，我们才能继续讨论。"
        
        responses = [
            f"好的，我们继续讨论「{self.current_scene.scene_name}」。您想接着探讨哪个方面呢？",
            f"当然！关于「{self.current_scene.scene_name}」，接下来您想了解什么？",
            f"继续讨论「{self.current_scene.scene_name}」。您有什么新的想法或问题吗？"
        ]
        
        return responses[0] if not force_variation else responses[1]
    
    def _respond_general(self, user_input: str, force_variation: bool = False) -> str:
        """通用响应"""
        if not self.current_scene:
            return f"""## 关于当前剧本

我注意到您还没有选择具体的场景。{self.get_context_summary()}

**我可以帮助您：**
- 分析场景节奏和结构
- 优化角色对话
- 设计角色背景故事
- 提供场景衔接建议
- 检查剧本格式规范

请问您想从哪个方面开始呢？
"""
        
        return f"""## 综合建议

{self.get_context_summary()}

关于这个场景，您想探讨以下哪个方面？

**分析类：**
- 场景节奏分析
- 对话质量评估
- 角色塑造分析
- 情绪氛围分析

**创意类：**
- 剧情发展建议
- 场景衔接方式
- 创作灵感启发

**工具类：**
- 格式规范检查
- 剧本导出格式

请告诉我您的需求，我会为您提供详细的分析和建议。
"""
    
    def _respond_request_analysis(self, user_input: str, force_variation: bool = False) -> str:
        """响应分析请求"""
        if not self.current_scene:
            return "请先选择一个场景，我才能为您进行分析。"
        
        responses = [
            f"好的，我来帮您分析「{self.current_scene.scene_name}」。从剧本来看，这个场景{self._get_scene_brief_analysis()}您想重点了解哪个方面？",
            f"让我分析一下「{self.current_scene.scene_name}」... 这个场景{self._get_scene_brief_analysis()}您想深入探讨节奏、对话还是角色呢？",
            f"分析结果如下：{self._get_scene_brief_analysis()}您想了解更详细的内容吗？"
        ]
        return responses[0] if not force_variation else responses[1]
    
    def _respond_request_optimize(self, user_input: str, force_variation: bool = False) -> str:
        """响应优化请求"""
        if not self.current_scene:
            return "请先选择一个场景，我才能为您提供优化建议。"
        
        responses = [
            f"针对「{self.current_scene.scene_name}」，我有以下优化建议：\n\n{self._get_optimize_suggestions()}",
            f"好的，我来帮您优化这个场景。\n\n{self._get_optimize_suggestions()}",
            f"优化建议已经为您整理好了：\n\n{self._get_optimize_suggestions()}"
        ]
        return responses[0] if not force_variation else responses[1]
    
    def _respond_request_idea(self, user_input: str, force_variation: bool = False) -> str:
        """响应创意请求"""
        if not self.current_scene:
            return "请先选择一个场景，我才能为您提供创意灵感。"
        
        responses = [
            f"关于「{self.current_scene.scene_name}」的创意灵感：\n\n{self._get_creative_ideas()}",
            f"我想到几个有趣的创意方向：\n\n{self._get_creative_ideas()}",
            f"给您一些创作灵感：\n\n{self._get_creative_ideas()}"
        ]
        return responses[0] if not force_variation else responses[1]
    
    def _respond_question(self, user_input: str, force_variation: bool = False) -> str:
        """响应疑问类请求"""
        if not self.current_scene:
            return "请先选择一个场景，我才能更好地回答您的问题。"
        
        responses = [
            f"关于「{self.current_scene.scene_name}」，您具体想问什么呢？是场景设定、人物关系还是剧情发展方面的问题？",
            f"您的问题很有意思！在「{self.current_scene.scene_name}」这个场景中，您想深入探讨哪个方面呢？",
            f"我来帮您解答！请问您是想了解场景构建、对话设计还是角色发展？"
        ]
        return responses[0] if not force_variation else responses[1]
    
    def _respond_scene_rhythm(self, user_input: str, force_variation: bool = False) -> str:
        """响应节奏分析请求"""
        if not self.current_scene:
            return "请先选择一个场景，我才能为您分析节奏。"
        
        return self._respond_scene_analysis(user_input, force_variation)
    
    def _respond_dialogue(self, user_input: str, force_variation: bool = False) -> str:
        """响应对话分析请求"""
        if not self.current_scene:
            return "请先选择一个场景，我才能为您分析对话。"
        
        return self._respond_dialogue_optimization(user_input, force_variation)
    
    def _respond_character(self, user_input: str, force_variation: bool = False) -> str:
        """响应角色分析请求"""
        if not self.current_scene:
            return "请先选择一个场景，我才能为您分析角色。"
        
        return self._respond_character_development(user_input, force_variation)
    
    def _respond_plot(self, user_input: str, force_variation: bool = False) -> str:
        """响应剧情分析请求"""
        if not self.current_scene:
            return "请先选择一个场景，我才能为您分析剧情。"
        
        return self._respond_plot_development(user_input, force_variation)
    
    def _respond_emotion(self, user_input: str, force_variation: bool = False) -> str:
        """响应情绪分析请求"""
        if not self.current_scene:
            return "请先选择一个场景，我才能为您分析情绪。"
        
        return self._respond_emotion_analysis(user_input, force_variation)
    
    def _respond_connection(self, user_input: str, force_variation: bool = False) -> str:
        """响应场景衔接请求"""
        if not self.current_scene:
            return "请先选择一个场景，我才能为您提供衔接建议。"
        
        return self._respond_scene_connection(user_input, force_variation)
    
    def _respond_format(self, user_input: str, force_variation: bool = False) -> str:
        """响应格式检查请求"""
        return self._respond_format_check(user_input, force_variation)
    
    def _get_scene_brief_analysis(self) -> str:
        """获取场景简要分析"""
        if not self.current_scene:
            return ""
        
        content = self.current_scene.content
        has_dialogue = '：' in content or '说' in content
        has_action = '(' in content or ')' in content
        
        analysis = ""
        if len(content) > 100:
            analysis += "内容比较丰富，"
        else:
            analysis += "内容较为简洁，"
        
        if has_dialogue:
            analysis += "包含对话内容，"
        if has_action:
            analysis += "有动作描写。"
        
        return analysis
    
    def _get_optimize_suggestions(self) -> str:
        """获取优化建议"""
        if not self.current_scene:
            return ""
        
        content = self.current_scene.content
        
        suggestions = []
        if len(content) > 200:
            suggestions.append("**节奏优化**：当前内容较长，可以适当精简")
        else:
            suggestions.append("**节奏优化**：可以增加细节描写丰富场景")
        
        if '：' in content:
            suggestions.append("**对话优化**：对话可以更具个性")
        else:
            suggestions.append("**对话优化**：建议增加角色对话")
        
        if '(' in content:
            suggestions.append("**动作描写**：动作描写可以更生动")
        else:
            suggestions.append("**动作描写**：可以添加角色动作")
        
        suggestions.append("**环境描写**：增加感官细节（视觉、听觉、嗅觉）增强沉浸感")
        
        return "\n".join(f"{i+1}. {s}" for i, s in enumerate(suggestions))
    
    def _get_creative_ideas(self) -> str:
        """获取创意灵感"""
        if not self.current_scene:
            return ""
        
        ideas = [
            f"利用{self.current_scene.time}的光影变化来表现角色的内心状态",
            f"在{self.current_scene.location}设置一个关键道具，成为后续剧情的伏笔",
            f"让{self.current_scene.characters[0]}在这个场景中做出一个重要的决定",
            f"通过环境音效来增强场景氛围（如风声、人声、背景音乐）"
        ]
        
        return "\n".join(f"{i+1}. {idea}" for i, idea in enumerate(ideas[:3]))

# 全局Agent实例
agent = ScriptAgent()

def get_agent_response(user_input: str, scene_context: Optional[Dict] = None) -> str:
    """获取Agent响应"""
    if scene_context:
        agent.set_scene_context(scene_context)
    return agent.generate_response(user_input)

def reset_agent():
    """重置Agent状态"""
    global agent
    agent = ScriptAgent()

if __name__ == '__main__':
    # 测试Agent
    agent = ScriptAgent()
    
    # 设置场景上下文
    test_scene = {
        'id': 's1',
        'name': '场景1：城门外',
        'location': '金陵城·城门外',
        'time': '白天',
        'characters': '沈浪',
        'preview': '(镜头缓缓推进，展现金陵城雄伟的城门。阳光洒在古老的城墙上，斑驳陆离。)\n\n沈浪：(背着铁剑，站在城门口，望着远方)终于到了...'
    }
    agent.set_scene_context(test_scene)
    
    # 测试对话
    print("Agent: " + agent.generate_response("你好"))
    print("\n" + "="*50 + "\n")
    print("Agent: " + agent.generate_response("帮我分析一下这个场景"))
    print("\n" + "="*50 + "\n")
    print("Agent: " + agent.generate_response("如何优化这段对话"))