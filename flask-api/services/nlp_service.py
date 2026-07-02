"""NLP 意图识别服务 - 基于 sklearn + NLTK"""
import nltk

# 确保 NLTK 数据存在
for resource in ["punkt", "punkt_tab", "stopwords"]:
    try:
        nltk.data.find(f"tokenizers/{resource}" if "punkt" in resource else f"corpora/{resource}")
    except LookupError:
        nltk.download(resource, quiet=True)

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import numpy as np


# ===== 中文意图训练语料 =====
INTENT_TRAINING_DATA = {
    "greeting": [
        "你好", "嗨", "您好", "早上好", "下午好", "晚上好",
        "哈喽", "在吗", "hi", "hello", "好久不见", "见到你很高兴",
        "你好呀", "大家好", "你好朋友", "问好", "你好在吗",
        "嗨你好", "晚上好呀", "早啊", "你好请问一下",
    ],
    "farewell": [
        "再见", "拜拜", "下次见", "晚安", "回头见", "bye",
        "告辞", "先走了", "88", "再会", "后会有期",
        "拜拜下次聊", "晚安再见", "那我先下了", "明天见", "回头聊",
    ],
    "thanks": [
        "谢谢", "感谢", "多谢", "辛苦了", "太感谢了",
        "非常感谢", "谢谢你", "感恩", "thank you", "thanks",
        "多谢了", "谢谢帮助", "十分感谢", "感谢你的帮助", "谢谢啦",
    ],
    "help": [
        "帮我", "帮助", "怎么用", "你能做什么", "功能",
        "你能帮我做什么", "介绍一下", "使用说明", "有什么功能",
        "你会什么", "你能干嘛", "请问", "教我",
        "帮我查一下", "能不能帮我", "帮忙", "我需要帮助", "帮我个忙",
    ],
    "weather": [
        "天气", "今天天气", "明天天气", "冷不冷", "热不热",
        "下雨", "温度", "多少度", "天气预报", "会下雨吗",
        "今天多少度", "天气怎么样", "明天会下雨吗", "要不要带伞", "热死了",
    ],
    "news": [
        "新闻", "最新消息", "头条", "快讯", "发生了什么",
        "有什么新闻", "今天有什么大事", "资讯",
        "最近有什么新闻", "最新动态", "时事", "热搜", "今天头条",
    ],
    "question": [
        "什么是", "为什么", "怎么做", "怎么办", "如何",
        "请问", "解释一下", "说明一下", "告诉我", "知不知道",
        "我想知道", "介绍一下", "是什么", "怎么理解",
        "能解释吗", "这是什么意思", "可以说明吗", "请告诉我关于",
    ],
    "general": [
        "随便聊聊", "讲个笑话", "讲故事", "无聊", "陪我聊天",
        "今天心情不错", "有点难过", "开心", "推荐电影", "好听",
        "推荐", "最近", "有趣", "有意思",
        "随便说点什么", "聊天", "聊会天", "来聊聊天", "有没有好玩的",
    ],
}

# ===== 训练分类器 =====
TEXTS = []
LABELS = []
for intent, phrases in INTENT_TRAINING_DATA.items():
    for phrase in phrases:
        TEXTS.append(phrase)
        LABELS.append(intent)

# 使用字符级 n-gram 处理中文（无需分词）
VECTORIZER = TfidfVectorizer(analyzer="char_wb", ngram_range=(1, 3), max_features=500)
X = VECTORIZER.fit_transform(TEXTS)

CLASSIFIER = LogisticRegression(max_iter=1000, C=1.0, random_state=42)
CLASSIFIER.fit(X, LABELS)


def recognize_intent(text: str) -> tuple[str, float]:
    """
    识别用户消息的意图。

    Args:
        text: 用户输入文本

    Returns:
        (意图类别, 置信度) 元组
    """
    X_input = VECTORIZER.transform([text])
    intent = CLASSIFIER.predict(X_input)[0]
    proba = CLASSIFIER.predict_proba(X_input)[0]
    confidence = float(np.max(proba))
    return intent, confidence
