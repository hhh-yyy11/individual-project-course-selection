import pandas as pd
import streamlit as st
from collections import Counter
import re

st.set_page_config(page_title="西南财经大学选课讨论分析", layout="wide")
st.title("西南财经大学选课讨论分析面板")
st.caption("基于小红书公开笔记与评论的选课口碑、态度与关注点分析")

# ================= 1. 读取与清洗 =================
contents = pd.read_json("data/xhs/jsonl/search_contents_2026-12-21.jsonl", lines=True)
comments = pd.read_json("data/xhs/jsonl/search_comments_2026-12-21.jsonl", lines=True)

contents = contents.drop_duplicates(subset=["note_id"]).reset_index(drop=True)
comments = comments.drop_duplicates(subset=["comment_id"]).reset_index(drop=True)

strong_words = ["选课", "公选", "跨选", "给分", "水课", "刷分", "绩点", "避雷", "高分"]
core_mask = (
    contents["title"].fillna("").apply(lambda x: any(w in x for w in strong_words)) |
    contents["desc"].fillna("").apply(lambda x: any(w in x for w in strong_words))
)
contents = contents[core_mask].reset_index(drop=True)

blacklist = ["tomato书", "大学这样的现状"]
contents = contents[~contents["title"].fillna("").apply(lambda x: any(w in x for w in blacklist))].reset_index(drop=True)

valid_ids = set(contents["note_id"])
comments = comments[comments["note_id"].isin(valid_ids)].reset_index(drop=True)

def parse_count(v):
    if isinstance(v, str) and "万" in v:
        return int(float(v.replace("万", "")) * 10000)
    return v

for col in ["liked_count", "comment_count"]:
    contents[col] = pd.to_numeric(contents[col].apply(parse_count), errors="coerce").fillna(0).astype(int)
comments["like_count"] = pd.to_numeric(comments["like_count"].apply(parse_count), errors="coerce").fillna(0).astype(int)

contents["title"] = contents["title"].fillna("").astype(str)
contents["desc"] = contents["desc"].fillna("").astype(str)
comments["content"] = comments["content"].fillna("").astype(str)

# ================= 2. 侧边栏 =================
st.sidebar.header("筛选条件")
keyword = st.sidebar.text_input("笔记关键词（标题/正文）", "")
min_like = st.sidebar.slider("最低点赞数", 0, int(contents["liked_count"].max()), 0)

mask = contents["title"].str.contains(keyword, case=False, na=False) | contents["desc"].str.contains(keyword, case=False, na=False)
filtered = contents[mask & (contents["liked_count"] >= min_like)]

# ================= 3. 核心指标 =================
col1, col2, col3, col4 = st.columns(4)
col1.metric("有效笔记数", len(contents))
col2.metric("当前筛选笔记", len(filtered))
col3.metric("总点赞数", int(contents["liked_count"].sum()))
col4.metric("关联评论数", len(comments))

# ================= 4. 整体评价 =================
st.header("一、整体评价分析")

pos_words = ["推荐", "神仙", "给分高", "给分好", "宝藏", "喜欢", "不错", "值得", "高分", "冲", "人好", "轻松", "满意", "舒服", "优秀", "划算"]
neg_words = ["避雷", "别选", "给分低", "水课", "不推荐", "踩雷", "坑", "严格", "挂科", "作业多", "一般", "差", "难受", "后悔", "别来", "慎选"]
question_words = ["吗", "怎么样", "求问", "请问", "有没有", "多少", "咋样", "如何"]

def classify_attitude(text):
    if any(w in text for w in question_words):
        return "询问"
    if any(w in text for w in pos_words):
        return "正面/推荐"
    if any(w in text for w in neg_words):
        return "负面/避雷"
    return "中性/陈述"

comments["态度"] = comments["content"].apply(classify_attitude)
attitude_counts = comments["态度"].value_counts().reindex(["正面/推荐", "中性/陈述", "询问", "负面/避雷"]).fillna(0).astype(int)

c1, c2 = st.columns(2)
with c1:
    st.subheader("评论态度粗分类")
    st.bar_chart(attitude_counts)

topics = {
    "给分/绩点": ["给分", "绩点", "分数", "高分", "刷分"],
    "作业/考核": ["作业", "论文", "pre", "汇报", "考试", "开卷", "闭卷"],
    "上课体验": ["上课", "老师", "氛围", "点名", "考勤", "水课"],
    "避雷/劝退": ["避雷", "别选", "不推荐", "踩雷", "坑"],
}
topic_counts = {name: int(comments["content"].apply(lambda x: any(w in x for w in words)).sum()) for name, words in topics.items()}

with c2:
    st.subheader("评论关注点主题分布")
    st.bar_chart(topic_counts)

total_c = len(comments)
if total_c > 0:
    pos_ratio = attitude_counts["正面/推荐"] / total_c * 100
    neg_ratio = attitude_counts["负面/避雷"] / total_c * 100
    ask_ratio = attitude_counts["询问"] / total_c * 100
    neutral_ratio = attitude_counts["中性/陈述"] / total_c * 100
    top_topic = max(topic_counts, key=topic_counts.get)
    st.success(
        f"**自动分析结论**：共 {total_c} 条评论，正面/推荐占比 {pos_ratio:.1f}%，负面/避雷占比 {neg_ratio:.1f}%，"
        f"询问占比 {ask_ratio:.1f}%，中性/陈述占比 {neutral_ratio:.1f}%；关注点最多的是 **{top_topic}**。"
        f"（注：中性多为普通经验陈述，不代表无倾向）"
    )

# ================= 5. 老师/课程口碑 =================
st.header("二、老师/课程口碑与分数抽取")

pattern = re.compile(r"([\u4e00-\u9fa5]{2,4}老师[^\n]{0,30}?(\d{2,3})\s*(?:分|分?))")
rows = []
for _, row in contents.iterrows():
    for m in pattern.finditer(row["desc"]):
        score = int(m.group(2))
        if 60 <= score <= 100:
            clean_name = re.sub(r"[^\u4e00-\u9fa5]", "", m.group(1))
            clean_name = clean_name.replace("总评", "").replace("评分", "")
            if clean_name:
                rows.append({
                    "老师/说明": clean_name,
                    "分数": score,
                    "来源标题": row["title"],
                    "点赞数": row["liked_count"]
                })

if rows:
    score_df = pd.DataFrame(rows).drop_duplicates(subset=["老师/说明", "分数"])
    st.subheader("抽取到的高分老师/课程（分数 60-100）")
    st.dataframe(score_df.sort_values("分数", ascending=False).head(30), use_container_width=True)
else:
    st.info("未抽到明显格式的老师+分数。")

bad_teacher_words = ["不同", "大家", "所有", "左右", "小k", "每一个", "心仪", "课程", "救命", "各种", "什么", "哪个", "这个", "那个", "大心", "识每", "每位", "一位"]
teacher_names = []
for _, row in contents.iterrows():
    for m in re.finditer(r"([\u4e00-\u9fa5]{2,4})老师", row["desc"]):
        name = m.group(1)
        if not any(b in name.lower() for b in bad_teacher_words) and len(name) >= 2:
            teacher_names.append(name)

teacher_freq = Counter(teacher_names).most_common(15)
if teacher_freq:
    st.subheader("笔记中被提及最多的老师（Top 15）")
    st.bar_chart({f"{t}老师": c for t, c in teacher_freq})
else:
    st.info("未统计到有效的老师提及。")

# ================= 6. 笔记热度 =================
st.header("三、笔记热度排行与检索")
display_cols = [c for c in ["title", "liked_count", "comment_count", "nickname", "note_url"] if c in filtered.columns]
if len(filtered) > 0:
    st.dataframe(
        filtered[display_cols].sort_values("liked_count", ascending=False).head(20),
        use_container_width=True
    )
else:
    st.warning("当前筛选条件下没有匹配的笔记。")

# ================= 7. 评论检索与主题证据 =================
st.header("四、评论检索与典型评价")

c_kw = st.text_input("在评论中搜索关键词（如：给分、避雷、作业、水课）", "给分")
if c_kw.strip():
    c_filtered = comments[comments["content"].str.contains(c_kw, case=False, na=False)]
else:
    c_filtered = comments

st.write(f"找到 **{len(c_filtered)}** 条相关评论")
if len(c_filtered) > 0:
    c_cols = [c for c in ["content", "态度", "like_count", "create_time", "nickname"] if c in c_filtered.columns]
    st.dataframe(
        c_filtered[c_cols].sort_values("like_count", ascending=False).head(50),
        use_container_width=True
    )

st.subheader("按主题的典型评论")
topic_examples = {
    "给分/绩点": ["给分", "绩点", "高分", "刷分"],
    "作业/考核": ["作业", "论文", "考试", "开卷", "闭卷"],
    "上课体验": ["上课", "点名", "考勤", "氛围", "老师"],
    "避雷/劝退": ["避雷", "别选", "不推荐", "踩雷", "坑"],
}

shown_ids = set()
for tname, words in topic_examples.items():
    sub = comments[comments["content"].apply(lambda x: any(w in x for w in words))]
    sub = sub[~sub["comment_id"].isin(shown_ids)]
    if len(sub) > 0:
        top_examples = sub.sort_values("like_count", ascending=False).head(3)
        for cid in top_examples["comment_id"].tolist():
            shown_ids.add(cid)
        st.markdown(f"**{tname}**（共 {len(sub)} 条相关评论）")
        for _, r in top_examples.iterrows():
            st.write(f"- {r['content']}（点赞 {r['like_count']}）")

# ================= 8. 数据来源 =================
st.markdown("---")
st.caption("数据来源：小红书公开笔记与评论，使用 MediaCrawler 采集，仅用于课程作业分析。采集日期：2026-12-21。")