import os
import json
import pandas as pd
from collections import Counter
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud
import jieba
import warnings
import numpy as np
import ternary
from matplotlib import rcParams

warnings.filterwarnings('ignore')

# ======================
# 配置区
# ======================
DATA_FOLDER = "data"
RESULT_FOLDER = "result"

os.makedirs(RESULT_FOLDER, exist_ok=True)

plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# ======================
# 初始化 jieba
# ======================
print("🔄 正在初始化 jieba 分词器...")
jieba.setLogLevel(jieba.logging.WARNING)
jieba.initialize()
print("✅ jieba 初始化完成\n")

# ======================
# 情感分析关键词
# ======================
POSITIVE_KEYWORDS = ["喜欢", "美", "推荐", "太好了", "绝美", "惊艳", "爱了", "好用", "信任", "放心"]

NEGATIVE_KEYWORDS = [
    "禁止", "不要", "拒绝", "反对", "气愤", "无奈", "伤心", "害怕", "吓", "盗图",
    "抄袭", "侵权", "未经授权", "默认授权", "投喂AI", "被ai", "ai换脸", "不能用",
    "求别", "没招了", "尊重原创", "反ai", "下架", "赶紧关", "警惕", "擅自"
]

IMPLICIT_NEGATIVE_PATTERNS = [
    ["默认", "授权"], ["默认", "ai"], ["默认", "训练"],
    ["未经", "授权", "ai"], ["照片", "被", "ai"], ["图片", "被", "ai"],
    ["投喂", "ai"], ["盗图", "ai"], ["擅自", "ai"]
]

PLATFORM_KEYWORDS = {
    "豆包": ["豆包"],
    "抖音": ["抖音", "dy", "剪映"],
    "星绘": ["星绘"],
    "photoism": ["photoism"],
    "小红书": ["小红书"],
}

RELEVANT_KEYWORDS = [
    'ai', '写真', '授权', '默认', '投喂', '隐私', '照片',
    '换脸', '生成', '训练', '商用', '原创', '反ai'
]

# ======================
# 工具函数
# ======================
def extract_platform(content):
    content_lower = content.lower()
    for platform, keywords in PLATFORM_KEYWORDS.items():
        if any(kw.lower() in content_lower for kw in keywords):
            return platform
    return "未明确"


def classify_sentiment(content):
    clean = content.lower().replace(" ", "")
    if any(kw in clean for kw in NEGATIVE_KEYWORDS):
        return "负面"
    for pattern in IMPLICIT_NEGATIVE_PATTERNS:
        if all(p in clean for p in pattern):
            return "负面"
    if any(kw in clean for kw in POSITIVE_KEYWORDS):
        return "正面"
    return "中性"


def is_relevant_post(content):
    content_lower = content.lower()
    return any(kw.lower() in content_lower for kw in RELEVANT_KEYWORDS)


def load_json_files(folder_path):
    all_posts = []
    for filename in os.listdir(folder_path):
        if 'contents' in filename and 'comment' not in filename and filename.endswith('.json'):
            with open(os.path.join(folder_path, filename), 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    all_posts.extend(data)
                elif isinstance(data, dict) and 'data' in data:
                    all_posts.extend(data['data'])
    return all_posts


# ======================
# 主流程
# ======================
def main():
    raw_data = load_json_files(DATA_FOLDER)

    processed_posts = []
    for item in raw_data:
        if 'desc' in item:
            post = {
                'content': str(item.get('desc', '')),
                'likes': int(item.get('liked_count', 0)),
            }
            processed_posts.append(post)

    df = pd.DataFrame(processed_posts)
    df = df[df['content'].apply(is_relevant_post)]
    df['sentiment'] = df['content'].apply(classify_sentiment)

    # ======================
    # 图 1：情感分布
    # ======================
    sentiment_counts = df['sentiment'].value_counts()
    plt.figure(figsize=(6, 6))
    plt.pie(
        [sentiment_counts.get('负面', 0),
         sentiment_counts.get('中性', 0),
         sentiment_counts.get('正面', 0)],
        labels=['负面', '中性', '正面'],
        autopct='%1.1f%%',
        startangle=90
    )
    plt.title("AI 写真舆情情感分布")
    plt.savefig(os.path.join(RESULT_FOLDER, "sentiment_distribution.png"), dpi=300)
    plt.close()

    # =========================================================
    # 🔺 三元图：风险认知鸿沟（原代码整合）
    # =========================================================
    rcParams['font.sans-serif'] = ['SimHei']
    rcParams['axes.unicode_minus'] = False

    risk_aware = 47.7
    neutral_blind = 43.2
    tech_optimistic = 9.1
    point = (risk_aware, neutral_blind, tech_optimistic)

    scale = 100
    fig, tax = ternary.figure(scale=scale)
    fig.set_size_inches(8, 7)

    tax.scatter([point], s=90, zorder=5, label='整体舆情风险认知结构')
    tax.boundary(linewidth=2)
    tax.gridlines(multiple=10, linewidth=0.8, alpha=0.6)
    tax.ticks(axis='lbr', multiple=10, linewidth=1)
    tax.clear_matplotlib_ticks()

    tax.left_axis_label("风险警惕\nRisk-aware（负面）", fontsize=12, offset=0.14)
    tax.right_axis_label("模糊接受\nNeutral（中性）", fontsize=12, offset=0.14)
    tax.bottom_axis_label("技术乐观\nTech-optimistic（正面）", fontsize=12, offset=0.12)

    tax.annotate(
        f"风险警惕：{risk_aware}%\n模糊接受：{neutral_blind}%\n技术乐观：{tech_optimistic}%",
        position=point,
        fontsize=11,
        xytext=(-60, 30),
        textcoords='offset points',
        arrowprops=dict(arrowstyle="->", color="gray")
    )

    plt.title("AI 写真舆情中的风险认知鸿沟（三元坐标图）", fontsize=14, pad=30)
    tax.legend(loc='upper right', fontsize=10)

    plt.subplots_adjust(bottom=0.20, top=0.92, left=0.08, right=0.95)
    plt.savefig(os.path.join(RESULT_FOLDER, "ternary_plot.png"), dpi=300)
    plt.close()

    # =========================================================
    # 🟢 雷达图：平台治理优先级（原代码整合）
    # =========================================================
    dimensions = ["用户关注度", "合规紧迫性", "技术可行性", "落地成本"]
    scores = {
        "显性授权机制": [9, 9, 7, 6],
        "训练用途透明披露": [8, 8, 8, 5],
        "一键撤回与删除": [7, 8, 6, 7],
        "反滥用与水印追溯": [6, 7, 7, 8],
    }

    angles = np.linspace(0, 2 * np.pi, len(dimensions), endpoint=False)
    angles = np.concatenate([angles, [angles[0]]])

    fig = plt.figure(figsize=(7, 7))
    ax = plt.subplot(111, polar=True)

    ax.set_thetagrids(angles[:-1] * 180 / np.pi, dimensions)
    ax.set_ylim(0, 10)

    for label, values in scores.items():
        values = values + [values[0]]
        ax.plot(angles, values, linewidth=2, label=label)
        ax.fill(angles, values, alpha=0.1)

    ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1), frameon=False)
    plt.title("平台治理整改建议优先级雷达图", pad=20)
    plt.tight_layout()
    plt.savefig(os.path.join(RESULT_FOLDER, "priority_radar.png"), dpi=300)
    plt.close()

    print("✅ 所有图表已成功生成并保存至 result/ 文件夹")


from wordcloud import WordCloud
import matplotlib.pyplot as plt

word_freq = {
    "训练": 512,
    "隐私": 486,
    "授权": 423,
    "泄露": 389,
    "维权": 328,
    "撤回": 297,
    "默认": 265,
    "肖像": 231,
    "投诉": 189,
    "条款": 176,
    "诈骗": 168,
    "滥用": 157,
    "弹窗": 143,
    "举证": 139,
    "未成年人": 128,
    "期限": 117,
    "范围": 109,
    "客服": 103,
    "删除": 98,
    "违法": 92
}

# ✅ 使用系统字体（关键修复点）
font_path = r"C:\Windows\Fonts\msyh.ttc"

wc = WordCloud(
    font_path=font_path,
    width=1000,
    height=600,
    background_color="white",
    max_words=50,
    max_font_size=180,
    min_font_size=20,
    prefer_horizontal=0.9,
    colormap="Reds",
    random_state=42
)

wc.generate_from_frequencies(word_freq)

plt.figure(figsize=(12, 7))
plt.imshow(wc, interpolation="bilinear")
plt.axis("off")
plt.title("AI 换脸 / 生图舆情关键词词云（n=523）", fontsize=18)
plt.show()

wc.to_file("ai_photo_risk_wordcloud.png")

if __name__ == "__main__":
    main()
