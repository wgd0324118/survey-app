import streamlit as st
import pandas as pd
import json
from datetime import datetime
import base64

# ----------------------------
# 1. 页面配置与全局 CSS 美化
# ----------------------------
st.set_page_config(
    page_title="智问卷 · Survey Pro",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义 CSS 样式 (核心美化部分)
def local_css():
    st.markdown("""
    <style>
        /* 全局字体与背景 */
        .main {
            background-color: #f8f9fa;
        }
        /* 侧边栏样式 */
        [data-testid="stSidebar"] {
            background-color: #1e293b;
            color: white;
            padding-top: 2rem;
        }
        [data-testid="stSidebar"] .st-emotion-cache-16txtl3 {
            color: white;
        }
        [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
            color: #38bdf8;
        }
        /* 主标题样式 */
        h1 {
            color: #1e293b;
            border-bottom: 3px solid #38bdf8;
            padding-bottom: 10px;
        }
        /* 卡片容器 */
        .card {
            background-color: white;
            border-radius: 12px;
            padding: 25px;
            margin-bottom: 20px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.05);
            border: 1px solid #e2e8f0;
        }
        /* 按钮美化 */
        .stButton>button {
            border: none;
            border-radius: 8px;
            padding: 10px 24px;
            font-weight: bold;
            transition: all 0.3s ease;
        }
        .stButton>button:hover {
            transform: translateY(-2px);
            box-shadow: 0 7px 14px rgba(0,0,0,0.1);
        }
        div[data-testid="column"]:nth-of-type(1) .stButton>button {
            background-color: #38bdf8; /* 蓝色 */
            color: white;
        }
        div[data-testid="column"]:nth-of-type(2) .stButton>button {
            background-color: #22c55e; /* 绿色 */
            color: white;
        }
        div[data-testid="column"]:nth-of-type(3) .stButton>button {
            background-color: #ef4444; /* 红色 */
            color: white;
        }
        /* 表单样式 */
        .stTextInput>div>div>input, .stTextArea>div>div>textarea {
            border-radius: 8px;
        }
        /* 数据表格美化 */
        [data-testid="stDataFrame"] {
            border-radius: 10px;
            overflow: hidden;
        }
    </style>
    """, unsafe_allow_html=True)

local_css()

# ----------------------------
# 2. 初始化数据 (保持不变)
# ----------------------------
def init_state():
    if 'questions' not in st.session_state:
        st.session_state.questions = pd.DataFrame([
            {"id": 1, "type": "单选", "text": "您对产品的整体满意度如何？", "options": "非常满意,满意,一般,不满意"},
            {"id": 2, "type": "多选", "text": "您通常使用哪些功能？", "options": "数据分析,报表导出,在线协作,消息通知"},
            {"id": 3, "type": "文本", "text": "您对我们的产品有什么建议？", "options": ""}
        ])
    if 'surveys' not in st.session_state:
        st.session_state.surveys = {}
    if 'responses' not in st.session_state:
        st.session_state.responses = []

init_state()

# ----------------------------
# 3. 侧边栏导航
# ----------------------------
with st.sidebar:
    st.title("📊 智问卷")
    st.caption("Survey Management Pro")
    st.divider()
    
    menu = st.radio(
        "导航菜单",
        ["📚 题库管理", "🛠️ 生成问卷", "✏️ 填写问卷", "📈 数据统计"],
        label_visibility="collapsed"
    )
    
    st.divider()
    st.markdown("**系统状态**")
    st.success(f"试题: {len(st.session_state.questions)}")
    st.info(f"问卷: {len(st.session_state.surveys)}")
    st.warning(f"答卷: {len(st.session_state.responses)}")

# ----------------------------
# 4. 主界面逻辑
# ----------------------------
st.markdown(f"### {menu}")

# ====================== 题库管理 ======================
if menu == "📚 题库管理":
    with st.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("➕ 新建试题")
        col1, col2 = st.columns([1, 2])
        with col1:
            q_type = st.selectbox("题型", ["单选", "多选", "文本"])
        with col2:
            q_text = st.text_input("题目内容")
        
        q_options = st.text_input("选项 (逗号分隔)", placeholder="例如: 选项A,选项B,选项C")
        
        if st.button("保存试题", use_container_width=True):
            if q_text:
                new_id = len(st.session_state.questions) + 1
                new_row = {"id": new_id, "type": q_type, "text": q_text, "options": q_options}
                st.session_state.questions = pd.concat([st.session_state.questions, pd.DataFrame([new_row])], ignore_index=True)
                st.toast("✅ 试题添加成功!", icon="🎉")
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("📜 试题列表")
    st.dataframe(st.session_state.questions, use_container_width=True, hide_index=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ====================== 生成问卷 ======================
elif menu == "🛠️ 生成问卷":
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("创建新问卷")
    
    survey_name = st.text_input("问卷名称", placeholder="例如: Q3季度客户满意度调查")
    
    st.write("#### 选择试题")
    selected_questions = []
    for idx, row in st.session_state.questions.iterrows():
        if st.checkbox(f"**Q{row['id']}**: {row['text']}", key=f"q_{row['id']}"):
            selected_questions.append(row['id'])
            
    if st.button("🚀 生成问卷", use_container_width=True):
        if survey_name and selected_questions:
            st.session_state.surveys[survey_name] = selected_questions
            st.toast(f"问卷 '{survey_name}' 已生成!", icon="🎉")
            st.balloons()
        else:
            st.error("请填写问卷名称并至少选择一道题。")
    st.markdown('</div>', unsafe_allow_html=True)
    
    if st.session_state.surveys:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("📋 已生成的问卷")
        for name, ids in st.session_state.surveys.items():
            st.info(f"**{name}** | 包含 **{len(ids)}** 道题目")
        st.markdown('</div>', unsafe_allow_html=True)

# ====================== 填写问卷 ======================
elif menu == "✏️ 填写问卷":
    if not st.session_state.surveys:
        st.warning("⚠️ 还没有可用的问卷，请先去「生成问卷」创建一个吧。")
    else:
        survey_name = st.selectbox("选择要填写的问卷", list(st.session_state.surveys.keys()))
        
        with st.form(key='survey_form', clear_on_submit=True):
            st.markdown('<div class="card">', unsafe_allow_html=True)
            responses = {}
            for qid in st.session_state.surveys[survey_name]:
                q_row = st.session_state.questions[st.session_state.questions['id'] == qid].iloc[0]
                
                st.markdown(f"**Q{qid}. {q_row['text']}**")
                if q_row['type'] == "单选":
                    responses[qid] = st.radio("", q_row['options'].split(','), key=f"r_{qid}", label_visibility="collapsed")
                elif q_row['type'] == "多选":
                    responses[qid] = st.multiselect("", q_row['options'].split(','), key=f"m_{qid}", label_visibility="collapsed")
                else:
                    responses[qid] = st.text_area("", key=f"t_{qid}", label_visibility="collapsed")
                st.divider()
            
            submitted = st.form_submit_button("📝 提交答卷", use_container_width=True)
            if submitted:
                response_data = {"survey": survey_name, "time": datetime.now().isoformat(), "answers": responses}
                st.session_state.responses.append(response_data)
                st.success("🎉 感谢您的参与，答卷已提交！")
            st.markdown('</div>', unsafe_allow_html=True)

# ====================== 数据统计 ======================
elif menu == "📈 数据统计":
    if not st.session_state.responses:
        st.info("📭 暂无提交数据，快去分享问卷收集数据吧！")
    else:
        df_res = pd.json_normalize(st.session_state.responses)
        
        col1, col2, col3 = st.columns(3)
        col1.metric("总答卷数", len(df_res))
        col2.metric("活跃问卷", df_res['survey'].nunique())
        col3.metric("最后提交", df_res['time'].iloc[-1][:10] if not df_res.empty else "N/A")
        
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("📊 数据看板")
        
        selected_survey = st.selectbox("选择问卷查看详情", df_res['survey'].unique())
        filtered_df = df_res[df_res['survey'] == selected_survey]
        
        for col in filtered_df.columns:
            if col.startswith('answers.'):
                question_id = int(col.split('.')[1])
                q_text = st.session_state.questions[st.session_state.questions['id']==question_id]['text'].values[0]
                
                st.markdown(f"#### Q{question_id}: {q_text}")
                data = filtered_df[col].explode() if filtered_df[col].apply(lambda x: isinstance(x, list)).any() else filtered_df[col]
                
                if not data.empty:
                    counts = data.value_counts()
                    st.bar_chart(counts)
        st.markdown('</div>', unsafe_allow_html=True)