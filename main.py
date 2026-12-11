
import streamlit as st
import json
import html
from data_extractor import extract

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="FinSight AI | Financial Extractor",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------------- CSS ----------------
st.markdown("""
<style>
.stApp {
    background-color: #f8fafc;
    color: #1f2937;
}

.block-container {
    max-width: 1200px;
    padding: 2rem 2rem 3rem 2rem;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.main-header {
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 12px;
    padding: 26px 30px;
    margin-bottom: 28px;
}

.main-header h1 {
    color: #111827;
    font-size: 30px;
    font-weight: 700;
    margin: 0;
}

.main-header p {
    color: #6b7280;
    font-size: 14px;
    margin: 8px 0 0;
}

.section-heading {
    color: #111827;
    font-size: 21px;
    font-weight: 650;
    margin-bottom: 5px;
}

.section-description {
    color: #6b7280;
    font-size: 13px;
    margin-bottom: 15px;
}

.result-card {
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 10px;
    padding: 20px;
    min-height: 110px;
    margin-bottom: 12px;
}

.result-label {
    font-size: 13px;
    color: #6b7280;
    margin-bottom: 10px;
}

.result-value {
    font-size: 23px;
    font-weight: 700;
    color: #111827;
    overflow-wrap: anywhere;
}

.stTextArea textarea {
    background: #ffffff !important;
    color: #111827 !important;
    border: 1px solid #d1d5db !important;
    border-radius: 8px !important;
    font-size: 14px !important;
}

.stButton button,
.stDownloadButton button {
    border-radius: 7px;
    min-height: 42px;
    font-weight: 600;
}

.stButton button[kind="primary"] {
    background: #2563eb;
    border: 1px solid #2563eb;
    color: white;
}

.stButton button[kind="primary"]:hover {
    background: #1d4ed8;
    border-color: #1d4ed8;
}

.footer {
    border-top: 1px solid #e5e7eb;
    margin-top: 40px;
    padding-top: 20px;
    text-align: center;
    color: #9ca3af;
    font-size: 12px;
}

@media (max-width: 768px) {
    .block-container {
        padding: 1rem;
    }

    .main-header {
        padding: 20px;
    }

    .main-header h1 {
        font-size: 24px;
    }

    .result-value {
        font-size: 19px;
    }
}
</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------
st.markdown("""
<div class="main-header">
    <h1>📊 FinSight AI</h1>
    <p>AI-powered financial news analysis and structured data extraction.</p>
</div>
""", unsafe_allow_html=True)


# ---------------- SAMPLE ARTICLE ----------------
sample_article = """Microsoft reported quarterly revenue of $65.6 billion,
beating analyst expectations of $64.5 billion.

The company also reported earnings per share (EPS) of $2.95,
exceeding analysts' expected EPS of $2.93."""


# ---------------- SESSION STATE ----------------
if "article_text" not in st.session_state:
    st.session_state.article_text = sample_article

if "extraction_result" not in st.session_state:
    st.session_state.extraction_result = None


# ---------------- ARTICLE INPUT ----------------
st.markdown(
    '<div class="section-heading">Financial Article</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">Paste financial news content or use the sample article to test the application.</div>',
    unsafe_allow_html=True
)

col1, col2 = st.columns([5, 1])

with col2:
    if st.button("Load Sample", width="stretch"):
        st.session_state.article_text = sample_article
        st.session_state.extraction_result = None
        st.rerun()

article = st.text_area(
    "Article content",
    key="article_text",
    height=210,
    placeholder="Paste your financial article here..."
)

st.caption(f"Article length: {len(article)} characters")


# ---------------- EXTRACTION ----------------
if st.button(
    "🔍 Extract Financial Data",
    type="primary",
    width="stretch"
):

    if not article.strip():
        st.warning("Please enter a financial article before extracting.")

    else:
        try:
            with st.spinner("AI is analyzing the financial article..."):
                result = extract(article)

            if not isinstance(result, dict):
                raise ValueError("Invalid extraction response.")

            st.session_state.extraction_result = result

            st.success("Financial data extraction completed!")

        except Exception as error:
            st.session_state.extraction_result = None
            st.error(f"Extraction failed: {error}")


# ---------------- RESULTS ----------------
result = st.session_state.extraction_result

if result:

    st.divider()

    st.markdown(
        '<div class="section-heading">Extraction Results</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">Extracted actual and expected financial figures.</div>',
        unsafe_allow_html=True
    )

    def show_card(label, value):
        if value is None or value == "":
            display_value = "Not available"
        else:
            display_value = html.escape(str(value))

        st.markdown(f"""
        <div class="result-card">
            <div class="result-label">{label}</div>
            <div class="result-value">{display_value}</div>
        </div>
        """, unsafe_allow_html=True)

    # Result cards
    col1, col2 = st.columns(2)

    with col1:
        show_card("Actual Revenue", result.get("revenue_actual"))
        show_card("Actual EPS", result.get("eps_actual"))

    with col2:
        show_card("Expected Revenue", result.get("revenue_expected"))
        show_card("Expected EPS", result.get("eps_expected"))

    # Comparison table
    st.markdown(
        '<div class="section-heading">Financial Comparison</div>',
        unsafe_allow_html=True
    )

    comparison = {
        "Financial Metric": ["Revenue", "Earnings Per Share (EPS)"],
        "Actual": [
            result.get("revenue_actual") or "Not available",
            result.get("eps_actual") or "Not available"
        ],
        "Expected": [
            result.get("revenue_expected") or "Not available",
            result.get("eps_expected") or "Not available"
        ]
    }

    st.dataframe(
        comparison,
        width="stretch",
        hide_index=True
    )

    # JSON output
    with st.expander("View Raw JSON Response"):
        st.json(result)

    # Download
    json_data = json.dumps(result, indent=4)

    st.download_button(
        label="⬇ Download Extracted Data",
        data=json_data,
        file_name="finsight_financial_data.json",
        mime="application/json",
        width="stretch"
    )


# ---------------- FOOTER ----------------
st.markdown("""
<div class="footer">
    FinSight AI · AI-Powered Financial Data Extraction
</div>
""", unsafe_allow_html=True)
