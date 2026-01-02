"""
测试优化后的情绪识别算法
"""
from emotion_chatbot import EmotionChatbot

def test_emotion_recognition():
    """测试情绪识别算法"""
    print("=" * 60)
    print("开始测试优化后的情绪识别算法")
    print("=" * 60)
    
    bot = EmotionChatbot()
    
    # 测试用例
    test_cases = [
        # 测试核心关键词高权重
        {
            "input": "我感到很抑郁，心情特别低落",
            "expected_emotion": "情绪低落",
            "description": "测试核心关键词'抑郁'（权重0.9）"
        },
        # 测试普通关键词低权重
        {
            "input": "我最近有点不开心",
            "expected_emotion": "情绪低落",
            "description": "测试普通关键词'不开心'（权重0.3）"
        },
        # 测试近义词模糊匹配
        {
            "input": "我感到很烦躁，心里很不安",
            "expected_emotion": "考试焦虑",
            "description": "测试近义词'烦躁'、'不安'匹配'焦虑'场景"
        },
        # 测试多个关键词权重累加
        {
            "input": "考试让我很紧张，我担心考不好，压力很大",
            "expected_emotion": "考试焦虑",
            "description": "测试多个关键词权重累加"
        },
        # 测试jieba分词
        {
            "input": "我感到孤独寂寞，没有人理解我",
            "expected_emotion": "人际矛盾",
            "description": "测试jieba分词提取'孤独'、'寂寞'等关键词"
        },
        # 测试家庭压力场景
        {
            "input": "父母不理解我，我们经常争吵",
            "expected_emotion": "家庭压力",
            "description": "测试家庭压力场景识别"
        },
        # 测试自我认同场景
        {
            "input": "我觉得自己很没用，总是失败",
            "expected_emotion": "自我认同",
            "description": "测试自我认同场景识别"
        },
        # 测试近义词权重衰减
        {
            "input": "我感到很消沉，心里很颓废",
            "expected_emotion": "情绪低落",
            "description": "测试近义词'消沉'、'颓废'使用80%权重"
        }
    ]
    
    print("\n测试结果：\n")
    
    passed = 0
    failed = 0
    
    for i, test_case in enumerate(test_cases, 1):
        user_input = test_case["input"]
        expected = test_case["expected_emotion"]
        description = test_case["description"]
        
        # 检测情绪
        emotion, score = bot.detect_emotion(user_input)
        
        # 提取关键词
        keywords = bot.extract_keywords(user_input)
        
        # 判断测试是否通过
        is_passed = emotion == expected
        
        status = "✓ 通过" if is_passed else "✗ 失败"
        if is_passed:
            passed += 1
        else:
            failed += 1
        
        print(f"测试 {i}: {description}")
        print(f"  输入: {user_input}")
        print(f"  预期: {expected}")
        print(f"  实际: {emotion} (匹配度: {score:.3f})")
        print(f"  关键词: {', '.join(keywords) if keywords else '无'}")
        print(f"  状态: {status}")
        print()
    
    print("=" * 60)
    print(f"测试完成！通过: {passed}/{len(test_cases)}, 失败: {failed}/{len(test_cases)}")
    print("=" * 60)
    
    # 测试权重对比
    print("\n权重对比测试：\n")
    print("测试1: 核心关键词 vs 普通关键词")
    emotion1, score1 = bot.detect_emotion("我很抑郁")
    emotion2, score2 = bot.detect_emotion("我不开心")
    print(f"  '抑郁' (权重0.9) -> 匹配度: {score1:.3f}")
    print(f"  '不开心' (权重0.3) -> 匹配度: {score2:.3f}")
    print(f"  权重差异: {abs(score1 - score2):.3f} (预期: 核心词匹配度更高)")
    
    print("\n测试2: 原词 vs 近义词")
    emotion1, score1 = bot.detect_emotion("我很焦虑")
    emotion2, score2 = bot.detect_emotion("我很烦躁")
    print(f"  '焦虑' (原词) -> 匹配度: {score1:.3f}")
    print(f"  '烦躁' (近义词) -> 匹配度: {score2:.3f}")
    print(f"  近义词权重衰减: {abs(score1 - score2):.3f} (预期: 近义词使用80%权重)")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    test_emotion_recognition()
