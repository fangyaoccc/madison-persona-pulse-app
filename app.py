# app.py
import streamlit as st
from madison_client import call_madison_agent



# 頁面設定
st.set_page_config(
    page_title="Persona Pulse – Madison",
    page_icon="🧠",
    layout="wide",
)

st.title("Persona Pulse – Madison")
st.subheader("AI-powered emotional intelligence for modern brand strategy")

st.write(
    "Describe your brand challenge in plain language, choose your audience and goal, "
    "and let the Madison agent return structured recommendations."
)

st.markdown("---")

# 表單
with st.form("madison_form"):
    col1, col2 = st.columns(2)

    with col1:
        audience = st.selectbox(
            "Who are you trying to speak to?",
            [
                "Brand & marketing teams",
                "Startup founders",
                "Product & growth teams",
                "Investors / stakeholders",
                "General audience",
            ],
        )
        goal = st.selectbox(
            "What do you want help with?",
            [
                "Clarify value proposition",
                "Refine brand positioning",
                "Generate campaign concepts",
                "Rewrite messaging in a new tone",
                "Explore brand archetypes & emotions",
            ],
        )

    with col2:
        tone = st.selectbox(
            "Preferred tone",
            [
                "Strategic & analytical",
                "Empathetic & supportive",
                "Bold & provocative",
                "Simple & educational",
            ],
        )

    prompt = st.text_area(
        "Describe your brand challenge:",
        placeholder=(
            "Example: We're launching a new AI-powered assistant for small e-commerce brands. "
            "We want messaging that feels confident but not arrogant, and speaks to overwhelmed founders."
        ),
        height=150,
    )

    submitted = st.form_submit_button("Run Persona Pulse Madison")

# 結果區塊
if submitted:
    if not prompt.strip():
        st.warning("請先輸入品牌挑戰描述。")
    else:
        with st.spinner("Analyzing with Madison agent..."):
            result = call_madison_agent(
                prompt=prompt,
                goal=goal,
                audience=audience,
                tone=tone,
            )

        st.markdown("### 📊 Madison Recommendations")
        st.success(result)

st.markdown("---")
st.write(
    "Back to portfolio: "
    "[Persona Pulse case study](https://framer.com/projects/project--HvfeyIJyJQzv5rdUUpoJ-70KYJ)"
)
