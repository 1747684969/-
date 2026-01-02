#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
青少年情绪疏导对话小程序
主要功能：识别情绪关键词，提供心理支持和建议
"""

import random
import re
import jieba
from typing import Dict, List, Tuple

class EmotionChatbot:
    def __init__(self):
        self.emotion_scenarios = self._init_emotion_scenarios()
        self.response_templates = self._init_response_templates()
        self.synonym_dict = self._init_synonym_dict()  # 初始化近义词库
        self.used_responses = set()  # 记录已使用的回复，避免重复
        self.conversation_count = 0  # 对话次数计数
        self.user_query_count = 0    # 用户询问次数计数
        self.is_asking_care = False  # 标记是否正在询问关怀问题
        self.waiting_for_care_response = False  # 标记是否在等待关怀回答
        self.current_choice_type = None  # 当前选择类型（A/B/C/D）
        self.last_choice_type = None   # 上次选择类型，用于上下文理解
        self.last_choice_keywords = []   # 记录上次选择相关的关键词
        
    def _init_emotion_scenarios(self) -> Dict[str, Dict]:
        """初始化情绪场景和关键词（带权重）"""
        return {
            "考试焦虑": {
                "keywords": {
                    "考试": 0.5, "成绩": 0.5, "分数": 0.5, "挂科": 0.7, "复习": 0.4,
                    "紧张": 0.6, "焦虑": 0.8, "担心": 0.5, "害怕": 0.6, "压力": 0.5
                },
                "responses": [
                    "考试确实会让人感到紧张，这种感觉很正常。",
                    "我理解你对考试的担心，很多学生都有类似的感受。",
                    "考试焦虑是很常见的情绪，你不是一个人在面对。",
                    "感受到考试压力说明你对学习很重视，这是好事。"
                ]
            },
            "人际矛盾": {
                "keywords": {
                    "朋友": 0.4, "同学": 0.4, "吵架": 0.7, "矛盾": 0.7, "孤独": 0.8,
                    "被排挤": 0.8, "误会": 0.6, "冲突": 0.7, "相处": 0.4, "关系": 0.4
                },
                "responses": [
                    "人际关系的问题确实让人困扰，你愿意多说说发生了什么吗？",
                    "和朋友之间的不愉快一定让你很难受。",
                    "我理解你在人际关系中遇到的困难。",
                    "人与人之间的相处确实不容易，需要很多智慧。"
                ]
            },
            "家庭压力": {
                "keywords": {
                    "父母": 0.5, "家庭": 0.5, "管教": 0.6, "期望": 0.6, "压力": 0.5,
                    "不理解": 0.7, "争吵": 0.7, "家庭矛盾": 0.8
                },
                "responses": [
                    "家庭关系的问题确实让人很烦恼。",
                    "我理解你在家庭中感受的压力。",
                    "和父母之间的代沟是很多青少年都会遇到的。",
                    "家庭应该是温暖的港湾，但有时候也会带来压力。"
                ]
            },
            "自我认同": {
                "keywords": {
                    "自卑": 0.8, "自信": 0.5, "外貌": 0.4, "能力": 0.4, "不如别人": 0.7,
                    "没用": 0.8, "失败": 0.7, "否定自己": 0.8
                },
                "responses": [
                    "每个人都会有自我怀疑的时候，这很正常。",
                    "你对自己的感受我能理解，但请相信你是独一无二的。",
                    "自卑感是很多人都会经历的，关键是如何面对它。",
                    "你看到的自己的不足，可能正是你独特的地方。"
                ]
            },
            "情绪低落": {
                "keywords": {
                    "难过": 0.6, "伤心": 0.7, "痛苦": 0.8, "绝望": 0.9, "无助": 0.8,
                    "空虚": 0.7, "失落": 0.6, "沮丧": 0.7, "抑郁": 0.9
                },
                "responses": [
                    "感受到这些情绪一定很受，我在这里陪着你。",
                    "情绪低落的时候，找人倾诉是很勇敢的行为。",
                    "我理解你现在的感受，情绪低谷总会过去。",
                    "你愿意和我分享你的感受，这已经是很重要的一步了。"
                ]
            }
        }
    
    def _init_response_templates(self) -> Dict[str, List[str]]:
        """初始化积极建议话术模板"""
        return {
            "倾听建议": [
                "你愿意和我多聊聊具体发生了什么吗？我想更全面地了解你的情况，这样才能给你更有针对性的建议。",
                "能告诉我更多细节吗？比如这种情况是什么时候开始的？当时发生了什么？我想更好地理解你。",
                "这种情况持续多久了？是最近才出现的，还是已经困扰你一段时间了？",
                "除了你提到的这些，还有其他的感受吗？有时候情绪是很复杂的，可能有多种感受交织在一起。"
            ],
            "情绪调节": [
                "试试深呼吸，慢慢吸气然后缓缓呼气，感受身体的放松。你可以闭上眼睛，想象一个让你感到平静的地方，比如海边或者森林。",
                "也许可以找个安静的地方，让自己先冷静下来。有时候离开让你情绪激动的环境，给大脑一点缓冲时间是很有效的。",
                "听一些舒缓的音乐，或者去散个步，有时候能让心情好转。运动能释放内啡肽，是一种天然的'快乐激素'。",
                "把感受写下来，或者画出来，也是表达情绪的好方法。写作能帮助我们整理thoughts，把混乱的情绪变得清晰一些。"
            ],
            "积极建议": [
                "每个人都会遇到困难，但你有能力度过这个难关。回想一下，你以前是不是也遇到过困难？最后是怎么克服的？那些经验现在可能用得上。",
                "回顾一下过去，你一定也克服过类似的困难。你比自己想象的要坚强得多，只是现在可能暂时忘记了自己的力量。",
                "寻求帮助的本身就是一种勇气的表现。很多人都不愿意承认自己有困难，你能主动表达，这本身就说明你有面对问题的勇气。",
                "你的感受很重要，值得被认真对待。不要因为这些情绪而责怪自己，情绪本身没有对错，它们是在提醒你某些事情需要关注。"
            ],
            "行动建议": [
                "要不要试着制定一个小目标，一步一步来？比如今天先做一些简单的小事，让自己有成就感。小步前进比原地踏步要好得多。",
                "也许可以和信任的朋友或老师聊聊，获得不同的视角。有时候 ourselves 在情绪里，很难看清全局，别人的建议可能会给我们新的启发。",
                "如果情况严重，考虑寻求专业心理咨询师的帮助。专业人士有更多的工具和技巧来帮助我们处理复杂的情绪问题。",
                "保持规律的作息和适量的运动，对情绪调节很有帮助。每天保证充足的睡眠，规律的饮食，适度的运动，这些看似简单，但对心理健康非常重要。"
            ],
            "关怀询问": [
                "聊了这么多，我想问问你现在感觉有没有好一些？有时候倾诉本身就是一种疗愈。",
                "我们聊了一段时间了，你有没有觉得情绪上稍微轻松一点？哪怕只是一点点好转也是进步。",
                "听你说完这些，我很关心你现在的心情有没有稍微好转？改变往往是慢慢发生的。",
                "谢谢你愿意和我分享这么多。我想知道，经过我们的对话，你有没有感觉稍微好一些？"
            ],
            "选择建议": [
                "你想聊聊哪个方面呢？A) 具体发生了什么 B) 你的感受是怎样的 C) 你希望事情变成什么样 D) 你觉得什么可能有帮助",
                "我可以从几个角度来帮助你：A) 先聊聊具体情况 B) 探索一下你的情绪感受 C) 讨论可能的解决方法 D) 分享一些调节技巧",
                "接下来我们可以：A) 深入了解你的困扰 B) 学习一些情绪调节方法 C) 探讨积极的可能性 D) 制定具体的行动计划",
                "你觉得哪个方向对你现在最有帮助？A) 倾诉和理解 B) 情绪调节技巧 C) 积极思考引导 D) 具体行动建议"
            ]
        }
    
    def _init_synonym_dict(self) -> Dict[str, List[str]]:
        """初始化近义词库，用于模糊匹配"""
        return {
            # 考试焦虑相关近义词
            "焦虑": ["烦躁", "不安", "忧虑", "忐忑", "慌张"],
            "紧张": ["紧绷", "压力大", "压抑", "拘谨"],
            "担心": ["忧虑", "挂念", "操心", "忧心"],
            "害怕": ["恐惧", "畏惧", "胆怯", "恐慌"],
            "压力": ["负担", "重担", "压迫感"],
            
            # 人际矛盾相关近义词
            "孤独": ["寂寞", "孤单", "落单", "独自"],
            "矛盾": ["冲突", "分歧", "不和", "争执"],
            "吵架": ["争执", "争吵", "闹翻", "翻脸"],
            "误会": ["误解", "曲解", "猜疑"],
            
            # 家庭压力相关近义词
            "不理解": ["不理解", "不懂得", "不明白", "无法理解"],
            "争吵": ["争执", "吵闹", "口角", "冲突"],
            
            # 自我认同相关近义词
            "自卑": ["不自信", "缺乏自信", "自我否定", "自我怀疑"],
            "失败": ["挫折", "失利", "碰壁", "受挫"],
            "没用": ["无能", "无用", "废物", "没价值"],
            
            # 情绪低落相关近义词
            "难过": ["伤心", "悲伤", "痛苦", "难受"],
            "痛苦": ["煎熬", "折磨", "苦楚", "难过"],
            "绝望": ["无望", "失望透顶", "灰心", "心灰意冷"],
            "无助": ["无力", "无助感", "束手无策", "无能为力"],
            "空虚": ["空虚感", "内心空虚", "空洞", "空落落"],
            "失落": ["失落感", "失望", "沮丧", "颓丧"],
            "抑郁": ["抑郁", "消沉", "颓废", "忧郁", "不开心"]
        }
    
    def extract_keywords(self, user_input: str) -> List[str]:
        """
        从用户输入中提取关键词，使用jieba分词并考虑近义词
        """
        user_input = user_input.lower()
        keywords = []
        
        # 使用jieba分词
        words = jieba.lcut(user_input)
        
        # 从所有情绪场景中收集关键词（包括近义词）
        for emotion_type, scenario in self.emotion_scenarios.items():
            for keyword, weight in scenario["keywords"].items():
                # 检查关键词是否在分词结果中或原始文本中
                if keyword in words or keyword in user_input:
                    keywords.append(keyword)
                # 检查分词结果中的词是否是该关键词的近义词
                if keyword in self.synonym_dict:
                    for synonym in self.synonym_dict[keyword]:
                        if synonym in words or synonym in user_input:
                            if keyword not in keywords:
                                keywords.append(keyword)  # 使用原关键词而不是近义词
        
        # 添加额外的通用关键词
        general_keywords = [
            '学习', '考试', '成绩', '作业', '老师', '同学', '朋友', '家人', '父母', '家庭',
            '焦虑', '紧张', '担心', '害怕', '恐惧', '孤独', '寂寞', '无助', '迷茫', '困惑',
            '压力', '负担', '痛苦', '难受', '不舒服', '烦躁', '愤怒', '生气', '失望', '沮丧',
            '希望', '期待', '梦想', '目标', '未来', '计划', '改变', '好转', '改善', '进步',
            '休息', '睡眠', '吃饭', '运动', '娱乐', '放松', '调节', '控制', '管理', '应对'
        ]
        
        for keyword in general_keywords:
            if (keyword in words or keyword in user_input) and keyword not in keywords:
                keywords.append(keyword)
        
        return keywords
    
    def detect_emotion(self, user_input: str) -> Tuple[str, float]:
        """
        检测用户输入中的情绪类型，使用权重计算匹配度
        返回：(情绪类型, 匹配度)
        """
        user_input = user_input.lower()
        emotion_scores = {}
        
        # 使用jieba分词
        words = jieba.lcut(user_input)
        
        for emotion_type, scenario in self.emotion_scenarios.items():
            total_weight = 0
            matched_weight = 0
            
            # 计算该情绪场景的总权重和匹配权重
            for keyword, weight in scenario["keywords"].items():
                total_weight += weight
                
                # 检查关键词是否在分词结果中或原始文本中
                if keyword in words or keyword in user_input:
                    matched_weight += weight
                
                # 检查近义词（近义词使用原关键词权重的80%）
                if keyword in self.synonym_dict:
                    for synonym in self.synonym_dict[keyword]:
                        if synonym in words or synonym in user_input:
                            matched_weight += weight * 0.8  # 近义词权重为原权重的80%
                            break  # 每个关键词只计算一次近义词匹配
            
            # 计算匹配度（匹配权重 / 总权重）
            if total_weight > 0:
                score = matched_weight / total_weight
                if score > 0:
                    emotion_scores[emotion_type] = score
        
        if not emotion_scores:
            return "一般情绪", 0.0
        
        best_match = max(emotion_scores.items(), key=lambda x: x[1])
        return best_match[0], best_match[1]
    
    def get_response(self, emotion_type: str, match_score: float) -> str:
        """
        根据检测到的情绪类型生成回复，每次都从用户输入中提取关键词来生成个性化回答
        """
        # 获取最后一次用户输入（需要从调用处传入，这里暂时用空字符串，实际会在chat方法中处理）
        # 为保持方法签名不变，这里使用实例变量存储最后输入
        if hasattr(self, 'last_user_input'):
            user_input = self.last_user_input
            keywords = self.extract_keywords(user_input)
        else:
            user_input = ""
            keywords = []
        
        # 检查是否需要关怀询问（用户询问5次后）
        if self.user_query_count >= 5 and self.user_query_count % 5 == 0:
            care_response = random.choice(self.response_templates["关怀询问"])
            self.is_asking_care = True
            self.waiting_for_care_response = True
            # 重置计数器，避免重复询问
            self.user_query_count = 0
            return care_response
        
        # 如果有提取到的关键词，基于关键词生成个性化回复
        if keywords:
            keyword_text = "、".join(keywords[:3])  # 取前3个关键词避免太长
            personalized_opening = f"我注意到你提到了'{keyword_text}'这些关键词，"
        else:
            personalized_opening = ""
        
        if emotion_type in self.emotion_scenarios and match_score > 0.1:
            scenario = self.emotion_scenarios[emotion_type]
            
            # 选择情绪相关的回复
            emotion_response = random.choice(scenario["responses"])
            
            # 如果有关键词，在情绪回复基础上添加个性化开头
            if personalized_opening:
                emotion_response = f"{personalized_opening}{emotion_response}"
            
            # 选择多个建议类型的回复，让回答更丰富
            advice_types = list(self.response_templates.keys())
            # 排除关怀询问，从其他类型中选择2-3个
            advice_types = [t for t in advice_types if t != "关怀询问"]
            selected_types = random.sample(advice_types, min(2, len(advice_types)))
            
            advice_responses = []
            for advice_type in selected_types:
                advice_response = random.choice(self.response_templates[advice_type])
                # 如果有关键词，尝试在建议中也体现关键词
                if keywords and random.choice([True, False]):  # 随机选择是否融入关键词
                    advice_response = self._integrate_keywords_to_advice(advice_response, keywords)
                advice_responses.append(advice_response)
            
            # 组合回复，让内容更丰富
            full_response = f"{emotion_response}\n\n" + "\n\n".join(advice_responses)
            
                # 智能判断是否需要添加选择建议
            if self.should_provide_choices():
                # 根据智能判断提供选项引导
                choice_suggestion = random.choice(self.response_templates["选择建议"])
                full_response += f"\n\n{choice_suggestion}"
            
            # 避免重复回复
            if full_response in self.used_responses:
                # 如果重复了，重新选择
                return self.get_response(emotion_type, match_score)
            
            self.used_responses.add(full_response)
            return full_response
        else:
            # 如果没有匹配到情绪，使用通用回复
            return self._generate_general_response(keywords, keyword_text if keywords else "", personalized_opening)
    
    def _generate_general_response(self, keywords: List[str], keyword_text: str, personalized_opening: str) -> str:
        """
        生成通用回复 - 基于关键词生成更个性化的回复
        """
        if keywords:
            general_responses = [
                f"{personalized_opening}这些关键词反映了你现在的关注点和感受。\n\n**关键词深度分析：**\n\n**核心关注**：你提到了'{keyword_text}'显示了你当前最在意的事情\n**情绪指向**：这些词汇暗示了你可能的情绪状态\n**需求信号**：关键词背后可能反映了你未被满足的需求\n\n**个性化建议：**\n1) **聚焦处理**：针对你提到的关键词，我们可以深入探讨\n2) **情绪调节**：根据这些关键词反映的情绪，选择适合的调节方法\n3) **行动规划**：基于你的关注点，制定具体的行动计划\n\n你想从哪个关键词开始深入探讨？",
                f"{personalized_opening}这些词汇对我理解你的情况很有帮助。\n\n**关键词洞察：**\n\n**模式识别**：你反复提到的关键词可能反映了重要的模式\n**情绪地图**：这些词汇构成了你当前情绪状态的地图\n**资源线索**：关键词可能指向 Already have or needed resource\n\n**探索方向：**\n A) 深入分析这些关键词对你的意义\nB) 探讨关键词背后的情绪和需求\nC) 基于关键词制定解决方案\nD) 学习处理这些关键词相关问题的技巧\n\n哪个方向最吸引你？",
                f"{personalized_opening}我认真对待你提到的每一个关键词。\n\n**关键词解析：**\n\n**重要性排序**：你提到的关键词中，'{keywords[0] if keywords else ''}'可能是最核心的\n**情绪色彩**：这些词汇带有明显的情绪色彩\n**行动暗示**：关键词可能暗示了你想要或需要采取的行动\n\n**个性化支持：**\n1) **深度倾听**：我想更多了解这些关键词对你的具体含义\n2) **情绪验证**：你因为这些关键词而产生的感受是完全合理的\n3) **合作探索**：我们一起探索这些关键词背后的故事\n\n你愿意分享更多关于这些关键词的想法吗？"
            ]
        else:
            # 没有提取到关键词时的通用回复
            general_responses = [
                "我理解你的感受。\n\n**困扰应对策略：**\n\n**立即行动：**\n1) **情绪安抚**：先深呼吸3次，告诉自己'我能处理这个困扰'\n2) **困扰梳理**：写下最困扰你的1-3个具体问题\n3) **希望澄清**：明确描述你希望看到的理想改变是什么\n\n**问题解决：**\n1) **问题排序**：选择最困扰你的一个问题先解决\n2) **资源盘点**：列出你已经拥有的解决问题的资源\n3) **方案制定**：设计3个可能的解决方案\n\n**支持获取：**\n1) **人际支持**：联系可能提供帮助的朋友或家人\n2) **专业支持**：考虑寻求专业人士的建议\n3) **自我支持**：通过健康活动来增强内在力量\n\n**具体行动计划：**\n- **今天**：完成情绪安抚，明确最困扰的问题\n- **明天**：针对选定问题制定具体解决方案\n- **本周**：开始实施解决方案，记录进展\n\n**提醒**：每一个问题都有解决的方法，你已经很勇敢地在面对困扰了！一步一步来，你一定能找到出路！",
                "我在这里陪伴你。\n\n**支持陪伴策略：**\n\n**立即行动：**\n1) **情绪确认**：告诉自己'我的感受是合理的，我值得被理解'\n2) **安全空间**：找一个安静舒适的地方，给自己一些空间\n3) **自我关怀**：做一些让自己感到舒适的小事\n\n**陪伴方式：**\n1) **倾听支持**：我会一直在这里倾听你的想法\n2) **情感验证**：你的感受是重要的，值得被认真对待\n3) **持续陪伴**：无论何时，你都可以回来继续对话\n\n**下一步探索：**\n1) **需求识别**：思考你现在最需要的是什么\n2) **资源连接**：考虑我可以如何更好地支持你\n3) **行动选择**：当你准备好时，我们可以一起探索解决方案\n\n**提醒**：你不是一个人面对这些。有时候，仅仅是被倾听就能带来很大的缓解。我在这里支持你！",
                "谢谢你愿意分享这些。\n\n**分享价值确认：**\n\n**立即肯定：**\n1) **勇气认可**：能够分享这些需要很大的勇气\n2) **信任感激**：感谢你对我的信任，分享这些个人感受\n3) **价值确认**：你的分享和感受都是有价值的\n\n**分享效益：**\n1) **情绪释放**：分享本身就能带来情绪的缓解\n2) **思路理清**：通过表达，你已经在整理自己的想法了\n3) **连接建立**：分享让我们之间建立了真实的连接\n\n**继续探索：**\n1) **深度挖掘**：当你准备好时，我们可以更深入地探索\n2) **模式识别**：一起识别可能的模式或重复的主题\n3) **解决方案**：在适当的时候，我们可以讨论具体的应对方法\n\n**提醒**：每一次真诚的分享都是向改变迈出的重要一步。你已经做得很好了！"
            ]
            
        response = random.choice(general_responses)
        
        # 智能判断是否需要添加选择建议到通用回复
        if self.should_provide_choices():
            choice_suggestion = random.choice(self.response_templates["选择建议"])
            response += f"\n\n{choice_suggestion}"
        
        if response not in self.used_responses:
            self.used_responses.add(response)
            return response
        else:
            # 如果重复，选择其他通用回复
            available_responses = [r for r in general_responses if r not in self.used_responses]
            if available_responses:
                chosen = random.choice(available_responses)
                # 智能判断是否添加选择建议
                if self.should_provide_choices():
                    choice_suggestion = random.choice(self.response_templates["选择建议"])
                    final_response = f"{chosen}\n\n{choice_suggestion}"
                else:
                    final_response = chosen
                self.used_responses.add(final_response)
                return final_response
            else:
                # 如果所有回复都用过了，清空记录重新开始
                self.used_responses.clear()
                if self.should_provide_choices():
                    choice_suggestion = random.choice(self.response_templates["选择建议"])
                    final_response = f"{random.choice(general_responses)}\n\n{choice_suggestion}"
                else:
                    final_response = random.choice(general_responses)
                return final_response
    
    def _integrate_keywords_to_advice(self, advice: str, keywords: List[str]) -> str:
        """
        将关键词融入建议中，使其更个性化
        """
        if not keywords:
            return advice
        
        # 简单地在建议开头或结尾添加关键词相关的内容
        keyword_text = "、".join(keywords[:2])  # 取前2个关键词
        
        # 随机决定是在开头还是结尾添加
        if random.choice([True, False]):
            return f"基于你提到的{keyword_text}等关键词\n{advice}"
        else:
            return f"{advice}\n\n**关键词提醒**：你提到的{keyword_text}很重要，我们可以特别关注这些方面。"
    
    def chat(self, user_input: str) -> str:
        """
        主对话函数，每次都从用户输入中提取关键词来生成个性化回答
        """
        if not user_input.strip():
            return "我在这里倾听你，你想聊些什么呢？"
        
        # 存储用户输入用于关键词提取
        self.last_user_input = user_input
        
        # 处理用户的感谢
        thank_response = self._handle_thank_response(user_input)
        if thank_response:
            return thank_response
        
        # 处理用户的选择（A/B/C/D）
        choice_response = self._handle_user_choice(user_input)
        if choice_response:
            return choice_response
        
        # 如果在等待关怀回答，处理用户的回应
        if self.waiting_for_care_response:
            self.waiting_for_care_response = False
            return self._handle_care_response(user_input)
        
        # 检查是否有当前选择类型（用户之前选择了A/B/C/D），进行智能分析
        if hasattr(self, 'current_choice_type') and self.current_choice_type:
            choice_analysis_response = self._analyze_choice_response(user_input)
            if choice_analysis_response:
                # 分析完成后重置选择类型，但保留足够的信息用于后续对话
                self.last_choice_type = self.current_choice_type
                self.current_choice_type = None
                return choice_analysis_response
        
        # 检查用户是否在对之前的选项进行具体回答
        if hasattr(self, 'last_choice_keywords') and self.last_choice_keywords:
            if self.is_following_up_choice(user_input):
                return self.handle_choice_follow_up(user_input)
        
        # 检查用户是否忽略了之前的选择（没有输入A/B/C/D）
        if hasattr(self, 'current_choice_type') and self.current_choice_type and len(user_input.strip()) > 5:
            if user_input.strip().upper() not in ['A', 'B', 'C', 'D']:
                # 用户没有按照选项回答，增加忽略计数
                if not hasattr(self, 'choice_refusal_count'):
                    self.choice_refusal_count = 0
                self.choice_refusal_count += 1
        
        # 增加用户询问计数
        self.user_query_count += 1
        self.conversation_count += 1
        
        # 检测情绪
        emotion_type, match_score = self.detect_emotion(user_input)
        
        # 生成回复（现在会自动提取关键词）
        response = self.get_response(emotion_type, match_score)
        
        # 智能判断是否需要添加自然结束语，避免循环
        if self.conversation_count > 5 and hasattr(self, 'last_choice_type') and self.last_choice_type:
            # 如果对话已经进行较深入，添加自然过渡而非强制选择
            natural_endings = [
                "\n\n你可以随时告诉我更多，或者我们可以聊聊其他话题。",
                "\n\n我理解了你的情况，还有什么想分享的吗？",
                "\n\n谢谢你信任我分享这些，还有其他方面想探讨吗？"
            ]
            response += random.choice(natural_endings)
        
        return response
    
    def _handle_user_choice(self, user_input: str) -> str:
        """
        处理用户的选择选项（A/B/C/D）
        """
        choice = user_input.strip().upper()
        
        if choice == 'A':
            # 设置当前选择类型，用于后续关键词分析
            self.current_choice_type = 'A'
            self.last_choice_type = 'A'  # 记录用户的选择历史
            return "好的，让我们深入了解具体发生了什么。你可以随意描述当时的情况，我会认真倾听。"
        elif choice == 'B':
            self.current_choice_type = 'B'
            self.last_choice_type = 'B'
            return "明白了，让我们关注你的内心感受。你可以随意说说现在的心情和感受，我会用心理解。"
        elif choice == 'C':
            self.current_choice_type = 'C'
            self.last_choice_type = 'C'
            return "很好，让我们探讨积极的可能性。你觉得如果情况变好了，会是什么样子？"
        elif choice == 'D':
            self.current_choice_type = 'D'
            self.last_choice_type = 'D'
            return "好的，让我们制定具体的行动计划。你觉得现在可以做点什么，哪怕是很小的一步？"
        
        return None
    
    def _analyze_choice_response(self, user_input: str) -> str:
        """
        根据用户的选择类型和回答关键词提供智能回应
        """
        if not hasattr(self, 'current_choice_type') or not self.current_choice_type:
            return None
            
        user_input = user_input.lower()
        choice_type = self.current_choice_type
        
        if choice_type == 'A':  # 具体发生了什么
            # 关键词分析
            conflict_keywords = ['冲突', '打架', '打架', '矛盾', '对立', '争执']
            pressure_keywords = ['压力', '紧张', '焦虑', '担心', '害怕', '恐惧']
            misunderstanding_keywords = ['误会', '误解', '冤枉', '委屈', '不被理解']
            loneliness_keywords = ['孤独', '孤单', '寂寞', '无依无靠', '被抛弃', '被忽视']
            
            # 检测关键词
            has_conflict = any(keyword in user_input for keyword in conflict_keywords)
            has_pressure = any(keyword in user_input for keyword in pressure_keywords)
            has_misunderstanding = any(keyword in user_input for keyword in misunderstanding_keywords)
            has_loneliness = any(keyword in user_input for keyword in loneliness_keywords)
            
            if has_conflict:
                return "听起来你经历了一些人际冲突，这确实会让人很难受。\n\n**立即解决方案：**\n\n**情绪调节：**\n1) 先深呼吸3次，让自己冷静下来\n2) 暂时离开冲突现场，给彼此一些空间\n3) 写下你现在的感受，不加评判\n\n**沟通策略：**\n1) 使用'我感受...'句式表达，避免指责\n2) 先倾听对方观点，确认你理解了他们的立场\n3) 寻找共同点，而不是只关注分歧\n\n**具体行动建议：**\n- 今天：先冷静下来，不要急于解决\n- 明天：找个合适时机，主动表达愿意沟通\n- 本周：约定一个双方都冷静的时间详谈\n\n记住，冲突解决需要时间，不要期望一次对话就能解决所有问题。你已经迈出了重要的一步！"
            elif has_loneliness:
                return "我感受到你的孤独，这种感觉确实很难受。\n\n**孤独应对策略：**\n\n**立即缓解技巧：**\n1) **宠物互动**：和宠物玩耍或观看可爱动物视频\n2) **自然连接**：到户外散步，观察周围的植物和天空\n3) **身体活动**：做瑜伽、太极或简单的伸展运动\n\n**社交连接：**\n1) **小步骤开始**：从简单的微笑、打招呼开始\n2) **共同兴趣**：加入兴趣小组、在线社区或志愿活动\n3) **深度连接**：主动联系一位老朋友，哪怕只是发个消息\n\n**自我陪伴：**\n1) **善待自己**：像对待好朋友一样对待自己\n2) **享受独处**：培养一个你喜欢的个人爱好\n3) **创造意义**：做一些让你感到有意义的事情\n\n**具体行动计划：**\n- **今天**：选择一个立即缓解技巧练习\n- **明天**：给一个老朋友发消息，哪怕只是问候\n- **本周**：参加一个你感兴趣的活动或加入一个在线社区\n\n**提醒**：孤独是人类的共同体验，你并不孤单。建立连接需要时间和耐心，你已经很勇敢地在面对这个感受了！"
            elif has_misunderstanding:
                return "被误解的感觉真的很委屈，我能理解你的心情。\n\n**立即应对策略：**\n\n**情绪处理：**\n1) 先承认自己的委屈感，告诉自己'我感到委屈是正常的'\n2) 深呼吸3次，避免在情绪激动时立即解释\n3) 写下你的感受和想法，理清思路\n\n**沟通技巧：**\n1) **选择时机**：等双方都冷静时再沟通\n2) **我感受法**：用'当...时，我感到...'句式，避免指责\n3) **具体表达**：描述具体行为，不要贴标签\n\n**具体步骤：**\n- **今天**：先照顾好自己的情绪，找信任的人倾诉\n- **明天**：写一封不发送的信，表达所有想说的话\n- **本周**：选择合适时机，用平和语气解释你的立场\n\n**示例表达**：'当你那样说时，我感到被误解了，因为我真正的意思是...'\n\n记住，有时候需要时间让对方理解你的立场。你已经很勇敢地在面对这个问题了！"
            else:
                return "谢谢你分享这些细节，我理解这对你很重要。\n\n**综合应对策略：**\n\n**立即行动：**\n1) **情绪稳定**：先花5分钟做深呼吸或冥想，让情绪平稳\n2) **问题梳理**：写下让你困扰的具体问题，不加评判\n3) **支持确认**：联系一个信任的朋友或家人，确认他们的支持\n\n**问题解决：**\n1) **问题分解**：把大问题分解成3-5个小问题\n2) **方案生成**：针对每个小问题，列出所有可能的解决方案\n3) **优先级排序**：选择影响最大、最容易实施的方案先执行\n\n**持续跟进：**\n1) **进度记录**：每天记录你采取的行动和效果\n2) **效果评估**：每周评估哪些方法有效，哪些需要调整\n3) **灵活调整**：根据实际效果及时调整策略\n\n**具体行动计划：**\n- **今天**：完成情绪稳定，开始问题分解\n- **明天**：针对最重要的最小问题制定具体解决方案\n- **本周**：开始实施选定的方案，记录进度\n\n**提醒**：你已经迈出了最重要的一步——开始面对问题。记住，任何改变都需要时间，对自己要有耐心！"
                
        elif choice_type == 'B':  # 情绪感受 - 直接根据关键词识别情绪并回应
            emotion_keywords = {
                '愤怒': ['生气', '愤怒', '恼火', '气愤', '暴怒', '火大', '气死了'],
                '悲伤': ['难过', '伤心', '痛苦', '悲伤', '哭', '想哭', '难受', '心痛'],
                '焦虑': ['焦虑', '紧张', '担心', '不安', '忐忑', '慌张', '发愁', '忧虑'],
                '恐惧': ['害怕', '恐惧', '惊恐', '畏惧', '胆怯', '怕', '吓到', '恐怖'],
                '沮丧': ['沮丧', '失落', '绝望', '无助', '无力', '灰心', '失望', '挫败'],
                '羞耻': ['羞耻', '羞愧', '尴尬', '丢脸', '不好意思', '自卑', '羞愧'],
                '烦躁': ['烦躁', '急躁', '不耐烦', '心烦', '躁', '闷', '憋闷'],
                '孤独': ['孤独', '孤单', '寂寞', '无依无靠', '被抛弃', '被忽视']
            }
            
            detected_emotion = None
            for emotion, keywords in emotion_keywords.items():
                if any(keyword in user_input for keyword in keywords):
                    detected_emotion = emotion
                    break
            
            if detected_emotion:
                emotion_responses = {
                    '愤怒': "我感受你的愤怒，这种情绪很强烈。\n\n愤怒通常是因为我们的边界被侵犯了，或者遇到了不公平的事情。愤怒本身没有错，它是我们内心的一种保护信号。\n\n我们可以试试：\n1) 深呼吸几次，让身体先平静下来\n2) 思考：愤怒背后的需求是什么？需要被尊重？需要被理解？\n3) 如何以建设性的方式表达这种情绪？\n\n你愿意试试这些方法吗？",
                    '悲伤': "我感受你的悲伤，这种情绪很沉重。\n\n悲伤是我们在失去重要东西时的自然反应，它说明那些东西对我们很重要。允许自己悲伤是很重要的，不需要强迫自己'快点好起来'。\n\n我们可以：\n1) 允许情绪存在，不评判它，告诉自己'我现在就是难过'\n2) 找到安全的方式表达悲伤，比如写日记、听音乐、画画\n3) 给自己一些时间和空间，就像照顾一个受伤的朋友一样照顾自己\n\n你想聊聊是什么让你这么难过吗？",
                    '焦虑': "我感受你的焦虑，这种不确定感让人很不舒服。\n\n焦虑往往是因为我们对未来感到不确定，或者担心事情失控。焦虑其实是我们的大脑在试图保护我们，只是方式有些过度。\n\n我们可以试试：\n1) 回到当下，关注此时此刻，问问自己'现在这一刻，我安全吗？'\n2) 区分哪些是事实，哪些是想象，把担心写下来看看有多少是真实的\n3) 制定具体的应对计划，把注意力放在能控制的事情上\n\n你现在最担心的是什么？",
                    '恐惧': "我感受你的恐惧，这种感觉一定很难受。\n\n恐惧是我们面对危险时的自然反应，它在试图保护我们。有时候恐惧是真实的危险，有时候是我们过去的经历造成的。\n\n我们可以：\n1) 确认恐惧的来源和程度，问问自己'我在怕什么？'\n2) 评估现实中的危险程度，真的有那么危险吗？\n3) 逐步建立安全感，从最小的安全步骤开始\n\n你愿意说说你最怕的是什么吗？",
                    '沮丧': "我感受你的沮丧，这种低落让人很无力。\n\n沮丧往往是因为事情没有按照我们期望的方式发展，这种情绪提醒我们可能需要调整期望或方法。\n\n我们可以思考：\n1) 现在的期望是否现实？是否可以调整？\n2) 有没有其他可能的路径到达目标？\n3) 过去是如何度过类似时期的？那时候什么帮助了你？\n\n你觉得现在最需要的是什么？",
                    '羞耻': "我感受你的羞耻感，这种感觉让人很想躲起来。\n\n羞耻往往是因为我们觉得自己'不够好'或'做错了'。但请记住，犯错是人之常情，不完美才是真实的人生。\n\n我们可以：\n1) 重新评估这个'错误'的严重性，真的有那么严重吗？\n2) 对自己多一些理解和宽容，如果是朋友犯同样的错，你会怎么安慰他？\n3) 思考从这次经历中能学到什么，如何把羞耻转化为成长？\n\n你愿意聊聊是什么让你这样的感觉吗？",
                    '烦躁': "我感受你的烦躁，这种情绪让人坐立不安。\n\n烦躁往往是因为内心有冲突，或者事情不如我们的意。它像是一种内在的警报，告诉我们有什么需要调整。\n\n我们可以试试：\n1) 暂停一下，给自己一点空间，哪怕只是深呼吸几次\n2) 识别烦躁的来源，是什么让你这么不耐烦？\n3) 找到释放烦躁的方式，比如运动、听音乐、整理环境\n\n你觉得现在做什么能让你感觉好一点？",
                    '孤独': "我感受你的孤独，这种感觉一定很难受。\n\n孤独是我们在需要连接却感受不到连接时的自然反应，它说明我们渴望被理解和陪伴。\n\n我们可以思考：\n1) 你现在最需要什么样的连接？是倾诉？陪伴？还是理解？\n2) 有哪些安全的途径可以满足这种需要？\n3) 如何先成为自己最好的朋友，给自己需要的关怀？\n\n你愿意聊聊是什么让你感觉这么孤单吗？"
                }
                return emotion_responses.get(detected_emotion, "我感受你的情绪，这对你一定很重要。\n\n情绪是我们内心世界的信使，它们在告诉我们一些重要信息。\n\n我们可以一起探索：这种情绪背后的需求是什么？它想保护你什么？如何以健康的方式对待它？")
            else:
                # 如果没有检测到具体情绪关键词，直接分析用户输入中的情绪倾向
                negative_words = ['不好', '糟糕', '难受', '不舒服', '不开心', '不高兴', '不顺', '失败']
                positive_words = ['好', '开心', '高兴', '顺利', '成功', '不错', '还行']
                
                negative_count = sum(1 for word in negative_words if word in user_input)
                positive_count = sum(1 for word in positive_words if word in user_input)
                
                if negative_count > positive_count:
                    return "我感受到你现在情绪比较低落，这种感觉很不好受。\n\n有时候我们自己也说不清具体是什么情绪，但身体知道有什么不对劲。\n\n我们可以：\n1) 先不急着给情绪贴标签，只是感受它\n2) 问问自己：现在身体有什么感觉？\n3) 如果这种情绪会说话，它想告诉我什么？\n\n你愿意多 Says now what', this is important for you.\n\n有时候我们很难准确描述自己的情绪，这很正常。情绪就像天气一样，会来也会走，它们都是我们人性的一部分。\n\n我们可以：\n1) 尝试更具体地描述这种感觉\n2) 探索这种情绪背后的原因\n3) 找到适合你的情绪调节方法\n\n你觉得哪个方向对你更有帮助？"
                else:
                    return "谢谢你分享你的感受，这很重要。\n\n有时候我们很难准确描述自己的情绪，这很正常。情绪就像天气一样，会来也会走，它们都是我们人性的一部分。\n\n我们可以：\n1) 尝试更具体地描述这种感觉\n2) 探索这种情绪背后的原因\n3) 找到适合你的情绪调节方法\n\n你觉得哪个方向对你更有帮助？"
                
        elif choice_type == 'C':  # 积极可能性
            hope_keywords = ['希望', '期待', '梦想', '愿望', '想要', '想']
            confidence_keywords = ['可以', '能够', '相信', '自信', '一定', '肯定']
            creativity_keywords = ['创造', '创新', '新方法', '不同', '改变', '突破']
            
            has_hope = any(keyword in user_input for keyword in hope_keywords)
            has_confidence = any(keyword in user_input for keyword in confidence_keywords)
            has_creativity = any(keyword in user_input for keyword in creativity_keywords)
            
            if has_hope:
                return "我感受你的希望，这种感觉真的很美好！\n\n**希望强化策略：**\n\n**立即行动：**\n1) **视觉化**：闭上眼睛，详细想象希望实现后的场景\n2) **情感放大**：感受希望带来的积极情绪，让它充满全身\n3) **感恩练习**：列出3个你已经拥有的、与这个希望相关的东西\n\n**目标设定：**\n1) **SMART原则**：具体(Specific)、可测量(Measurable)、可达成(Achievable)、相关(Relevant)、有时限(Time-bound)\n2) **分解步骤**：将大目标分解成小步骤，每步都有明确时间\n3) **里程碑**：设定检查点，庆祝每个小进步\n\n**障碍预防：**\n1) **预案准备**：提前想好可能遇到的困难和解决方案\n2) **支持系统**：寻找可以帮助的人或资源\n3) **灵活调整**：计划可以调整，目标是前进不是完美\n\n**具体行动计划：**\n- **今天**：写下你的希望，用SMART原则制定一个具体目标\n- **明天**：采取第一步行动，无论多小\n- **本周**：每天花5分钟视觉化你的希望已经实现\n\n**提醒**：希望是种子，行动是阳光和水分。你已经拥有了最重要的东西——希望本身！"
            elif has_confidence:
                return "我感受你的信心，这很棒！\n\n**信心转化策略：**\n\n**立即行动：**\n1) **选择突破点**：从最有把握的步骤开始，建立成功体验\n2) **公开承诺**：告诉一个朋友你的计划，增加执行力\n3) **庆祝小胜**：每完成一个小步骤都给自己一个小奖励\n\n**资源准备：**\n1) **技能盘点**：列出你已经拥有的相关技能和经验\n2) **支持系统**：确定可以提供帮助的人或资源\n3) **工具准备**：准备好需要的工具、资料或环境\n\n**风险应对：**\n1) **最坏打算**：提前想好最坏情况下的应对方案\n2) **灵活调整**：准备B计划和C计划，保持灵活性\n3) **学习心态**：把挑战看作学习机会，而不是失败\n\n**具体行动计划：**\n- **今天**：选择第一个具体行动，立即开始\n- **明天**：评估需要准备的资源，开始收集\n- **本周**：完成一个重要的准备步骤，为成功铺路\n\n**提醒**：信心是火种，行动是燃料。你已经有了火种，现在让它燃烧起来！"
            elif has_creativity:
                return "你的想法很有创造性！\n\n**创意实现策略：**\n\n**立即行动：**\n1) **记录细节**：立即写下你想法的所有细节，不要遗漏\n2) **思维导图**：画出这个想法相关的所有连接和可能性\n3) **快速原型**：用最简单的方式制作一个原型或草图\n\n**可行性评估：**\n1) **资源需求**：列出实现这个想法需要的所有资源\n2) **优势分析**：明确这个想法的独特价值和优势\n3) **风险识别**：提前考虑可能的挑战和障碍\n\n**实施计划：**\n1) **小步测试**：先做一个最小可行的测试版本\n2) **反馈收集**：找几个信任的人征求意见和建议\n3) **迭代改进**：根据反馈不断完善这个想法\n\n**具体行动计划：**\n- **今天**：完成详细的创意记录和思维导图\n- **明天**：制作一个简单的原型或概念图\n- **本周**：向2-3个信任的人展示并收集反馈\n\n**提醒**：每个伟大的创新都始于一个'疯狂'的想法。你的创意很有价值，值得认真探索！"
            else:
                return "思考积极的可能性是很重要的一步！\n\n**可能性探索策略：**\n\n**立即行动：**\n1) **梦想清单**：DOWN if nothing limits, you want the most things you want\n2) **优势盘点**：列出你拥有的所有资源、技能和优势\n3) **榜样学习**：找一个你敬佩的人，学习他们是如何做到的\n\n**机会识别：**\n1) **环境扫描**：观察周围有哪些机会或趋势可以利用\n2) **网络扩展**：接触新的人群、想法或领域\n3) **问题转化**：把当前的困难看作成长的机会\n\n**第一步行动：**\n1) **最小行动**：选择一个最简单、最安全的行动开始\n2) **快速反馈**：快速尝试并获得反馈，调整方向\n3) **持续迭代**：小步快跑，不断改进和调整\n\n**具体行动计划：**\n- **今天**：完成梦想清单和优势盘点\n- **明天**：选择一个想法，制定第一步行动计划\n- **本周**：采取第一步行动，无论多小\n\n**提醒**：每个伟大的改变都始于相信可能性。你已经迈出了最重要的一步——开始思考可能性！"
                
        elif choice_type == 'D':  # 行动计划
            action_keywords = ['做', '行动', '开始', '尝试', '实施', '执行']
            small_step_keywords = ['小步', '小', '简单', '容易', '一点点', '慢慢']
            support_keywords = ['帮助', '支持', '一起', '协助', '配合', '合作']
            
            wants_action = any(keyword in user_input for keyword in action_keywords)
            wants_small = any(keyword in user_input for keyword in small_step_keywords)
            wants_support = any(keyword in user_input for keyword in support_keywords)
            
            if wants_action:
                return "你愿意采取行动，这很棒！\n\n**行动成功策略：**\n\n**立即准备：**\n1) **明确目标**：用一句话清楚描述你要达成的具体目标\n2) **资源清单**：列出完成行动需要的所有资源（时间、金钱、工具等）\n3) **环境准备**：准备好行动所需的环境和条件\n\n**行动计划：**\n1) **SMART目标**：具体(Specific)、可测量(Measurable)、可达成(Achievable)、相关(Relevant)、有时限(Time-bound)\n2) **时间规划**：设定具体的开始时间和完成时间\n3) **步骤分解**：将大行动分解成小步骤，每步都有明确成果\n\n**障碍预防：**\n1) **风险识别**：提前识别可能的障碍和挑战\n2) **应对方案**：为每个可能的问题准备解决方案\n3) **支持系统**：确定可以提供帮助的人或资源\n\n**具体行动计划：**\n- **今天**：完成目标设定和资源准备\n- **明天**：开始第一步行动，无论多小\n- **本周**：完成行动的重要里程碑，评估进度\n\n**提醒**：行动是成功的关键，你已经迈出了最重要的一步！保持专注和坚持，你一定能达成目标！"
            elif wants_small:
                return "选择小步骤是很明智的！\n\n**小步骤成功策略：**\n\n**立即设计：**\n1) **微小起步**：设计一个可以在2分钟内完成的第一步\n2) **明确成果**：清楚定义完成这个步骤后的具体成果\n3) **零门槛**：确保这个步骤不需要特殊条件或准备\n\n**执行技巧：**\n1) **习惯链接**：将这个新步骤与已有习惯连接起来\n2) **视觉提醒**：设置明显的提醒，如便签或手机提醒\n3) **即时奖励**：完成后立即给自己一个小奖励\n\n**进度跟踪：**\n1) **打卡记录**：每天记录是否完成了小步骤\n2) **效果评估**：每周评估这个小步骤带来的变化\n3) **逐步升级**：适应后逐步增加步骤的难度或时间\n\n**具体行动计划：**\n- **今天**：设计并立即完成第一个2分钟的小步骤\n- **明天**：重复同一个步骤，建立习惯\n- **本周**：每天完成这个小步骤，周末评估效果\n\n**提醒**：小步骤的力量在于坚持。每天2分钟，一年后就是12小时！你已经很明智地选择了最容易成功的方式！"
            elif wants_support:
                return "寻求支持是很勇敢的表现！\n\n**获得支持策略：**\n\n**立即行动：**\n1) **明确需求**：清楚写下你需要的具体帮助类型\n2) **人选盘点**：列出所有可能提供帮助的人或机构\n3) **求助练习**：提前练习如何表达你的需求\n\n**支持类型：**\n1) **情感支持**：能够提供倾听、理解和鼓励的人\n2) **实际支持**：能够提供具体帮助或资源的人\n3) **专业支持**：心理咨询师、医生、律师等专业人士\n\n**表达技巧：**\n1) **具体明确**：清楚说明你需要的具体帮助\n2) **选择时机**：选择对方方便的时间和方式\n3) **表达感激**：真诚感谢对方的倾听和帮助\n\n**具体行动计划：**\n- **今天**：明确你的需求，列出可能的帮助人选\n- **明天**：选择一个人，用合适的方式联系并表达需求\n- **本周**：评估获得的帮助，必要时寻求更多支持\n\n**提醒**：寻求帮助不是弱点，而是对自己负责任的表现。你已经很勇敢地在为自己争取支持了！"
            else:
                return "制定行动计划是很实用的思路！\n\n**行动计划制定策略：**\n\n**立即设计：**\n1) **明确目标**：用一句话清楚描述你想要达成的具体结果\n2) **现状评估**：诚实评估当前情况与目标的差距\n3) **资源盘点**：列出你已经拥有的时间、技能、人脉等资源\n\n**计划制定：**\n1) **第一步行动**：选择最简单、最有把握的第一步\n2) **障碍预判**：提前识别可能的挑战和阻力\n3) **成功指标**：设定明确的衡量标准和完成时间\n\n**执行策略：**\n1) **小步开始**：从最容易的部分开始，建立信心\n2) **灵活调整**：根据实际执行情况及时调整计划\n3) **持续跟进**：定期检查进度，庆祝小成就\n\n**具体行动计划：**\n- **今天**：完成目标设定和第一步行动设计\n- **明天**：开始执行第一步，记录执行情况\n- **本周**：评估初步效果，必要时调整计划\n\n**提醒**：完美的计划不如及时的行动。你已经很明智地选择了行动导向的思路，现在就开始吧！"
        
        return None
    
    def _handle_thank_response(self, user_input: str) -> str:
        """
        处理用户的感谢，返回礼貌回应
        """
        thank_keywords = ['谢谢', '感谢', '多谢', '感谢你', '谢谢你', '谢啦']
        
        for keyword in thank_keywords:
            if keyword in user_input:
                # 随机选择一个礼貌回应
                responses = [
                    "不客气！能帮到你我很开心。如果你还需要聊天，我随时在这里陪伴你。",
                    "不用谢！我很高兴能为你提供帮助。记住，你不需要独自面对困难。",
                    "客气了！你的感受很重要，我愿意一直倾听你。还有什么想聊的吗？",
                    "不用客气！能支持你让我感到很有意义。无论何时，我都在这里等你。",
                    "不客气！你愿意分享和寻求帮助，这本身就是一种勇敢。我为你感到骄傲！"
                ]
                import random
                return random.choice(responses)
        
        return None
    
    def _handle_care_response(self, user_input: str) -> str:
        """
        处理用户对关怀询问的回答
        """
        user_input = user_input.lower()
        
        # 分析用户回答中的关键词
        good_keywords = ['好', '不错', '还行', '可以', '还行', '挺好的', '不错', '没事']
        bad_keywords = ['不好', '不好', '难受', '不舒服', '不开心', '不高兴', '糟糕', '难过']
        need_help_keywords = ['需要', '想要', '希望', '请', '帮助', '支持', '建议']
        
        has_good = any(keyword in user_input for keyword in good_keywords)
        has_bad = any(keyword in user_input for keyword in bad_keywords)
        has_need_help = any(keyword in user_input for keyword in need_help_keywords)
        
        if has_good:
            return "听到你这么说，我很高兴！保持积极的心态很重要。\n\n**继续支持：**\n\n1) **自我关怀**：继续保持照顾自己的好习惯\n2) **感恩练习**：每天写下3件让你感恩的事情\n3) **分享喜悦**：把好消息分享给身边的人\n\n**提醒**：你做得很好，继续保持！有什么需要的时候随时找我。"
        elif has_bad:
            return "我理解你现在感觉不太好，这完全正常。\n\n**支持策略：**\n\n1) **情绪接纳**：允许自己有不好的时候，不要强迫自己'必须好起来'\n2) **寻求支持**：考虑和朋友、家人或专业人士聊聊\n3) **小步行动**：做一件让自己感觉稍微好一点的小事\n\n**具体建议：**\n- 今天：给自己一些时间休息\n- 明天：尝试一个简单的放松活动\n- 本周：联系一个信任的人聊聊\n\n记住，你不需要独自面对这些。我在这里支持你！"
        elif has_need_help:
            return "我很乐意帮助你！让我们看看可以怎么做。\n\n**帮助方式：**\n\n1) **倾听支持**：继续和我聊聊你的感受和想法\n2) **具体建议**：针对你的情况提供实用建议\n3) **资源连接**：帮助你找到合适的支持资源\n\n**下一步：**\nA) 继续深入聊聊你的困扰\nB) 获取具体的应对建议\nC) 制定行动计划\nD) 探索其他支持方式\n\n你觉得哪个帮助对你最有用？"
        else:
            return "谢谢你告诉我这些。我在这里支持你。\n\n**支持方式：**\n\n1) **继续对话**：我们可以继续聊聊任何你想说的话题\n2) **具体帮助**：如果你有具体的问题，我很乐意提供建议\n3) **陪伴倾听**：有时候，只是被倾听就很有帮助\n\n你想从哪个方向继续？"
    
    def reset_conversation(self):
        """重置对话状态"""
        self.used_responses.clear()
        self.conversation_count = 0
        self.user_query_count = 0
        self.is_asking_care = False
        self.waiting_for_care_response = False
        self.current_choice_type = None
        self.last_choice_type = None
        self.last_choice_keywords = []
        self.choice_refusal_count = 0
        self.last_choice_time = None
    
    def is_following_up_choice(self, user_input: str) -> bool:
        """
        判断用户输入是否是对之前选项的具体回答
        """
        user_input = user_input.lower()
        
        # 如果用户提到了具体的选项内容或相关关键词
        choice_indicators = [
            '倾诉', '理解', '情绪', '感受', '心情', '心理', '压力', '焦虑', '抑郁',
            '调节', '控制', '管理', '平复', '冷静', '放松', '缓解',
            '积极', '乐观', '希望', '信心', '机会', '可能性', '改变', '好转',
            '行动', '计划', '步骤', '目标', '实施', '执行', '开始', '做'
        ]
        
        # 检查是否包含选项相关关键词
        keyword_matches = sum(1 for keyword in choice_indicators if keyword in user_input)
        
        # 如果用户输入较长（超过5个字）且包含相关关键词，认为是具体回答
        return len(user_input) > 5 and keyword_matches >= 1
    
    def handle_choice_follow_up(self, user_input: str) -> str:
        """
        根据用户对选项的具体回答提供个性化建议
        """
        user_input = user_input.lower()
        
        # 分析用户回答中的关键词
        emotional_words = ['情绪', '心情', '感受', '难过', '痛苦', '焦虑', '压力', '抑郁', '烦躁']
        regulation_words = ['调节', '控制', '管理', '平复', '冷静', '放松', '缓解', '调整']
        positive_words = ['积极', '乐观', '希望', '信心', '机会', '可能性', '改变', '好转', '更好']
        action_words = ['行动', '计划', '步骤', '目标', '实施', '执行', '开始', '做', '尝试']
        
        emotional_count = sum(1 for word in emotional_words if word in user_input)
        regulation_count = sum(1 for word in regulation_words if word in user_input)
        positive_count = sum(1 for word in positive_words if word in user_input)
        action_count = sum(1 for word in action_words if word in user_input)
        
        # 根据关键词匹配程度提供个性化建议
        if emotional_count >= 2:
            return self._handle_emotional_follow_up(user_input)
        elif regulation_count >= 2:
            return self._handle_regulation_follow_up(user_input)
        elif positive_count >= 2:
            return self._handle_positive_follow_up(user_input)
        elif action_count >= 2:
            return self._handle_action_follow_up(user_input)
        else:
            # 通用个性化回应
            return f"谢谢你分享这些具体的想法。我注意到你提到了'{user_input[:20]}...'，这对你一定很重要。\n\n基于你的分享，我想给你一些更具体的建议：\n\n**个性化建议：**\n1) **聚焦处理**：你愿意再多说一些相关的细节吗？\n2) **资源识别**：你觉得什么对你现在最有帮助？\n3) **小步行动**：我们可以一起制定一个适合你的小步骤\n\n你觉得哪个方向对你最有帮助？我们可以继续深入探讨。"
    
    def _handle_emotional_follow_up(self, user_input: str) -> str:
        """处理情绪相关的具体回答"""
        return "我感受到你对情绪方面有很大的思考，这很棒！\n\n**情绪深度探索：**\n\n基于你的分享，我们可以：\n1) **情绪识别**：具体是哪些情绪在困扰你？\n2) **触发因素**：这些情绪通常在什么情况下出现？\n3) **身体感受**：这些情绪在你的身体有什么感觉？\n\n**下一步探索：**\nA) 深入了解你的情绪模式\nB) 学习具体的情绪调节技巧\nC) 探索情绪背后的需求\nD) 制定情绪管理的小步骤\n\n你觉得哪个方向对你最有帮助？"
    
    def _handle_regulation_follow_up(self, user_input: str) -> str:
        """处理调节相关的具体回答"""
        return "你对调节方法很感兴趣，这是很好的自我关怀！\n\n**调节方法个性化：**\n\n根据你的情况，我建议：\n1) **立即可用**：深呼吸、肌肉放松、正念观察\n2) **日常练习**：规律作息、适量运动、健康饮食\n3) **心理工具**：情绪日记、思维记录、积极自我对话\n\n**实用技巧：**\nA) 学习5分钟快速放松法\nB) 建立日常情绪调节习惯\nC) 创建个人情绪急救包\nD) 制定情绪危机应对计划\n\n你想从哪个技巧开始尝试？"
    
    def _handle_positive_follow_up(self, user_input: str) -> str:
        """处理积极思维相关的具体回答"""
        return "你展现出了很棒的积极态度！这种心态很重要。\n\n**积极思维强化：**\n\n基于你的乐观态度，我们可以：\n1) **优势识别**：发现你已经拥有的积极资源\n2) **希望具体化**：把积极的想法变成具体目标\n3) **信心建设**：通过小成功建立更强的自信\n\n**具体行动：**\nA) 制定一个积极的短期目标\nB) 创建个人优势清单\nC) 设计积极思维练习\nD) 建立支持性的日常习惯\n\n你觉得哪个行动最吸引你？"
    
    def _handle_action_follow_up(self, user_input: str) -> str:
        """处理行动相关的具体回答"""
        return "你的行动导向思维很棒！有想法就要付诸实践。\n\n**行动计划制定：**\n\n根据你的行动意愿，我建议：\n1) **目标澄清**：明确你想要达成的具体结果\n2) **步骤细化**：把大目标分解成小步骤\n3) **时间规划**：设定合理的时间表\n\n**实施支持：**\nA) 一起制定SMART目标\nB) 设计第一步具体行动\nC) 建立进度跟踪系统\nD) 准备应对可能的障碍\n\n你想从哪个方面开始制定计划？"
    
    def should_provide_choices(self) -> bool:
        """
        智能判断是否应该提供选择建议
        """
        # 新对话（前2轮）提供选择引导
        if self.conversation_count <= 2:
            return True
            
        # 如果对话已经很深入（超过6轮），减少选择建议
        if self.conversation_count > 6:
            return False
            
        # 根据用户行为模式：如果用户经常不做选择，减少建议频率
        if hasattr(self, 'choice_refusal_count') and self.choice_refusal_count > 1:
            return False
            
        # 降低选择建议频率，每5轮提供一次选择
        return self.conversation_count % 5 == 0  # 每5轮提供一次选择

    def get_choice_response(self, choice: str) -> str:
        """
        专门处理用户选择回复的方法
        """
        return self._handle_user_choice(choice)

def main():
    """主函数：运行情绪疏导对话程序"""
    print("=" * 50)
    print("青少年情绪疏导对话小程序")
    print("=" * 50)
    print("欢迎使用情绪疏导助手！")
    print("我是你的倾听者，有什么烦恼都可以和我说。")
    print("输入'退出'、'结束'或'quit'可以结束对话")
    print("输入'重置'可以重新开始对话")
    print("输入A/B/C/D可以选择对话方向")
    print("-" * 50)
    
    chatbot = EmotionChatbot()
    
    while True:
        try:
            user_input = input("\n你：").strip()
            
            if user_input.lower() in ['退出', '结束', 'quit', 'exit']:
                print("\n助手：谢谢你的分享，希望我们的对话对你有帮助。")
                print("记住，你并不孤单，有需要时可以寻求专业帮助。")
                print("祝你心情愉快，再见！")
                break
            
            if user_input.lower() == '重置':
                chatbot.reset_conversation()
                print("\n助手：对话已重置，我们可以重新开始。")
                continue
            
            if user_input:
                response = chatbot.chat(user_input)
                print(f"\n助手：{response}")
            else:
                print("\n助手：我在这里倾听你，你想聊些什么呢？")
                
        except KeyboardInterrupt:
            print("\n\n助手：对话被中断，希望对你有帮助。再见！")
            break
        except Exception as e:
            print(f"\n助手：抱歉，出现了一个小错误：{str(e)}")
            print("让我们继续聊吧。")
            
if __name__ == "__main__":
    main()