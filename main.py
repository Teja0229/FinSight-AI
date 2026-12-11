
import streamlit as st
import json
from data_extractor import extract

st.set_page_config(
    page_title="FinSight AI | Financial Extractor",
    page_icon="📊",
    layout="wide"
)

# ---------------- CSS ----------------
st.markdown("""
<style>
.stApp {
    background: #f8fafc;
    color: #1f2937;
}
.block-container {
    max-width: 1200px;
    padding-top: 2rem;
}
.header {
    background: white;
    padding: 25px 30px;
    border: 1px solid #e5e7eb;
    border-radius: 12px;
    margin-bottom: 25px;
}
.header h1 {
    font-size: 30px;
    margin: 0;
    color: #111827;
}
.header p {
    color: #6b7280;
    margin: 8px 0 0;
}
.card {
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 10px;
    padding: 20px;
    margin-bottom: 15px;
}
.card-label {
    color: #6b7280;
    font-size: 13px;
}
.card-value {
    color: #111827;
    font-size: 23px;
    font-weight: 700;
    margin-top: 8px;
}
.stButton button {
    background: #2563eb;
    color: white;
    border-radius: 7px;
    border: none;
    min-height: 43px;
    font-weight: 600;
}
.stButton button:hover {
    background: #1d4ed8;
    color: white;
}
textarea {
    background: white !important;
}
.footer {
    text-align: center;
    color: #9ca3af;
    padding: 30px 0 10px;
    font-size: 12px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.markdown("""
<div class="header">
    <h1>📊 FinSight AI</h1>
    <p>AI-powered financial news analysis and data extraction</p>
</div>
""", unsafe_allow_html=True)

# ---------------- SAMPLE ARTICLE ----------------
sample_article = """Microsoft reported quarterly revenue of $65.6 billion,
beating analyst expectations of $64.5 billion.

The company also reported earnings per share (EPS) of $2.95,
exceeding analysts' expected EPS of $2.93."""

if "article_text" not in st.session_state:
    st.session_state.article_text = sample_article

st.subheader("Financial Article")
st.caption("Paste a financial news article or load the sample below.")

col1, col2 = st.columns([5, 1])

with col2:
    if st.button("Load Sample", use_container_width=True):
        st.session_state.article_text = sample_article
        st.rerun()

article = st.text_area(
    "Article content",
    key="article_text",
    height=220,
    placeholder="Paste your financial article here..."
)

# ---------------- EXTRACTION ----------------
if st.button("Extract Financial Data", use_container_width=True):

    if not article.strip():
        st.warning("Please enter an article first.")

    else:
        with st.spinner("Analyzing article with AI..."):
            try:
                result = extract(article)
                st.session_state.extraction_result = result

                st.success("Financial data extracted successfully!")

            except Exception as e:
                st.error(f"Extraction failed: {e}")

# ---------------- RESULTS ----------------
if "extraction_result" in st.session_state:

    result = st.session_state.extraction_result

    st.divider()
    st.subheader("Extraction Results")

    def show_card(label, value):
        value = value if value not in (None, "") else "Not available"
        st.markdown(f"""
        <div class="card">
            <div class="card-label">{label}</div>
            <div class="card-value">{value}</div>
        </div>
        """, unsafe_allow_html=True)

    c1, c2 = st.columns(2)

    with c1:
        show_card("Actual Revenue", result.get("revenue_actual"))
        show_card("Actual EPS", result.get("eps_actual"))

    with c2:
        show_card("Expected Revenue", result.get("revenue_expected"))
        show_card("Expected EPS", result.get("eps_expected"))

    st.subheader("Financial Comparison")

    comparison = {
        "Metric": ["Revenue", "EPS"],
        "Actual": [
            result.get("revenue_actual") or "Not available",
            result.get("eps_actual") or "Not available"
        ],
        "Expected": [
            result.get("revenue_expected") or "Not available",
            result.get("eps_expected") or "Not available"
        ]
    }

    st.dataframe(comparison, use_container_width=True, hide_index=True)

    with st.expander("View Raw JSON"):
        st.json(result)

    json_data = json.dumps(result, indent=4)
    st.download_button(
        "Download JSON",
        data=json_data,
        file_name="financial_extraction.json",
        mime="application/json"
    )

# ---------------- FOOTER ----------------
st.markdown("""
<div class="footer">
    FinSight AI · Financial Data Extraction · Powered by AI
</div>
""", unsafe_allow_html=True)
