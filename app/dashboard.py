
import asyncio
import sys
import tempfile
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
import plotly.express as px

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from agent.orchestrator import run_agent
from database.query_engine import ingest_csv, list_tables
from database.profiling import get_dataset_overview, get_dataset_preview


# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="DataPilot | AI Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# CUSTOM THEME
# --------------------------------------------------

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background: #10111F;
        color: #F4F3FF;
    }

    [data-testid="stHeader"] {
        background: rgba(16,17,31,0.9);
    }

    .block-container {
        max-width: 1450px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    [data-testid="stSidebar"] {
        background: #17182A;
        border-right: 1px solid #2B2C43;
    }

    [data-testid="stSidebar"] * {
        color: #ECEBFA;
    }

    .brand {
        font-size: 2.5rem;
        font-weight: 800;
        letter-spacing: -1.5px;
        background: linear-gradient(90deg,#B9A5FF,#61DCC0);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0;
    }

    .subtitle {
        color: #999AB5;
        font-size: 1rem;
        margin-top: 4px;
        margin-bottom: 25px;
    }

    .eyebrow {
        color: #A991FF;
        font-size: 0.76rem;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
    }

    .section-heading {
        font-size: 1.3rem;
        font-weight: 700;
        color: #F4F3FF;
        margin-bottom: 5px;
    }

    .muted {
        color: #999AB5;
        font-size: 0.9rem;
    }

    .welcome-card {
        background: linear-gradient(120deg,#24203F,#192D3B);
        border: 1px solid #454064;
        padding: 28px;
        border-radius: 18px;
        margin: 18px 0;
    }

    .welcome-title {
        color: #FFFFFF;
        font-size: 1.7rem;
        font-weight: 750;
        letter-spacing: -0.6px;
    }

    .welcome-text {
        color: #B7B6CF;
        font-size: 0.95rem;
    }

    .status-pill {
        display: inline-block;
        padding: 5px 11px;
        border-radius: 20px;
        background: #173B36;
        color: #62DDBB;
        font-size: 0.75rem;
        font-weight: 700;
    }

    [data-testid="stChatMessage"] {
        background: #1B1C30;
        border: 1px solid #303149;
        border-radius: 14px;
        padding: 14px;
        margin-bottom: 12px;
    }

    [data-testid="stChatInput"] {
        border: 1px solid #6651A6;
        border-radius: 14px;
    }

    .stButton > button {
        background: #27253F;
        color: #EDEBFF;
        border: 1px solid #454064;
        border-radius: 10px;
        font-weight: 600;
        transition: 0.2s ease;
    }

    .stButton > button:hover {
        background: #39305D;
        border-color: #9A82F3;
        color: white;
    }

    .stButton > button[kind="primary"] {
        background: linear-gradient(90deg,#7959D8,#5948B5);
        border: none;
        color: white;
    }

    [data-testid="stMetric"] {
        background: #1B1C30;
        border: 1px solid #303149;
        padding: 18px;
        border-radius: 14px;
    }

    [data-testid="stMetricLabel"] {
        color: #AAA9C2;
    }

    [data-testid="stMetricValue"] {
        color: #FFFFFF;
    }

    [data-baseweb="tab-list"] {
        gap: 12px;
    }

    [data-baseweb="tab"] {
        color: #AAA9C2;
        font-weight: 600;
    }

    [aria-selected="true"] {
        color: #B7A2FF !important;
    }

    [data-testid="stFileUploader"] {
        background: #202139;
        border: 1px dashed #65549A;
        border-radius: 12px;
        padding: 10px;
    }

    hr {
        border-color: #303149;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None

if "upload_notice" not in st.session_state:
    st.session_state.upload_notice = None


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("## ✦ DataPilot")
    st.caption("YOUR LOCAL AI ANALYTICS WORKSPACE")

    st.divider()

    st.markdown("### 📁 Dataset manager")

    uploaded_file = st.file_uploader(
        "Upload your CSV dataset",
        type=["csv"],
        key="dataset_uploader",
    )

    table_name = st.text_input(
        "Dataset name",
        value="sales",
        help="Uploading with an existing name replaces that table.",
    )

    if st.button(
        "＋ Upload dataset",
        type="primary",
        width="stretch",
    ):

        if uploaded_file is None:
            st.warning("Please select a CSV file.")

        elif not table_name.strip():
            st.warning("Please enter a dataset name.")

        else:
            temp_path = None

            try:
                with tempfile.NamedTemporaryFile(
                    mode="wb",
                    suffix=".csv",
                    delete=False,
                ) as temp_file:

                    temp_file.write(uploaded_file.getbuffer())
                    temp_path = temp_file.name

                with st.spinner("Processing dataset..."):

                    ingest_csv(
                        temp_path,
                        table_name=table_name.strip(),
                    )

                st.session_state.upload_notice = (
                    f"Dataset '{table_name.strip()}' uploaded successfully."
                )

                st.session_state.messages = []
                st.rerun()

            except Exception as error:
                st.error(f"Upload failed: {error}")

            finally:
                if temp_path and Path(temp_path).exists():
                    Path(temp_path).unlink()

    st.divider()

    st.markdown("### 🗂 Stored datasets")

    try:
        datasets = list_tables()

        if datasets:
            for dataset in datasets:
                st.markdown(f"📄 `{dataset}`")
        else:
            st.caption("No datasets available.")

    except Exception as error:
        st.error(f"Could not load datasets: {error}")

    st.divider()

    st.markdown(
        '<span class="status-pill">● LOCAL PROCESSING</span>',
        unsafe_allow_html=True,
    )

    st.caption("Powered by Ollama · Qwen3 · DuckDB · MCP")


# --------------------------------------------------
# MAIN HEADER
# --------------------------------------------------

st.markdown(
    '<div class="brand">DataPilot ✦</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="subtitle">'
    'Your intelligent workspace for exploring data and discovering insights.'
    '</div>',
    unsafe_allow_html=True,
)

if st.session_state.upload_notice:
    st.success(st.session_state.upload_notice)
    st.session_state.upload_notice = None


# --------------------------------------------------
# TABS
# --------------------------------------------------

analyst_tab, explorer_tab = st.tabs(
    ["✦  AI Analyst", "▦  Dataset Explorer"]
)


# ==================================================
# AI ANALYST
# ==================================================

with analyst_tab:

    st.markdown(
        '<div class="welcome-card">'
        '<div class="eyebrow">YOUR AI DATA ASSISTANT</div>'
        '<div class="welcome-title">Your data, understood.</div>'
        '<div class="welcome-text">'
        'Ask questions in natural language. Discover patterns, '
        'compare performance and get answers from your data.'
        '</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-heading">Ask your data anything</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="muted">Choose a suggested question or write your own.</div>',
        unsafe_allow_html=True,
    )

    if not st.session_state.messages:

        st.write("")

        col1, col2 = st.columns(2)

        with col1:

            if st.button(
                "📈  Highest revenue by region",
                width="stretch",
            ):
                st.session_state.pending_question = (
                    "Which region generated the highest total revenue?"
                )

            if st.button(
                "🏆  Top-selling products",
                width="stretch",
            ):
                st.session_state.pending_question = (
                    "What are the top-selling products?"
                )

        with col2:

            if st.button(
                "📊  Compare regional sales",
                width="stretch",
            ):
                st.session_state.pending_question = (
                    "Compare total sales across all regions."
                )

            if st.button(
                "📅  Monthly sales trends",
                width="stretch",
            ):
                st.session_state.pending_question = (
                    "Show monthly sales trends."
                )

    # Display conversation

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if st.session_state.messages:

        if st.button("Clear conversation", width="content"):
            st.session_state.messages = []
            st.rerun()

    # Chat input

    question = st.chat_input(
        "Ask DataPilot about your dataset..."
    )

    if st.session_state.pending_question:

        question = st.session_state.pending_question
        st.session_state.pending_question = None

    # Agent execution

    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question,
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("Analysing your data..."):

                try:
                    answer = asyncio.run(run_agent(question))

                except Exception as error:
                    answer = (
                        "I couldn't complete the analysis.\n\n"
                        f"**Error:** {error}"
                    )

                st.markdown(answer)

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer,
        })



# ==================================================
# DATASET EXPLORER
# ==================================================

with explorer_tab:

    st.markdown(
        '<div class="section-heading">Dataset Explorer</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="muted">'
        'Understand your dataset structure, inspect records and '
        'review data quality.'
        '</div>',
        unsafe_allow_html=True,
    )

    st.write("")

    try:

        datasets = list_tables()

        if not datasets:

            st.info("Upload a CSV dataset to get started.")

        else:

            selected_dataset = st.selectbox(
                "Select dataset",
                options=datasets,
                key="explorer_dataset",
            )

            overview = get_dataset_overview(selected_dataset)

            total_missing = sum(
                column["missing_values"]
                for column in overview["columns"]
            )

            # Summary cards

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Total records",
                    f"{overview['row_count']:,}",
                )

            with col2:
                st.metric(
                    "Total columns",
                    overview["column_count"],
                )

            with col3:
                st.metric(
                    "Missing values",
                    f"{total_missing:,}",
                )

            st.divider()

            # Preview

            st.markdown("### 🔍 Data preview")

            preview_limit = st.selectbox(
                "Rows to display",
                [5, 10, 20, 50, 100],
                index=1,
            )

            preview = get_dataset_preview(
                selected_dataset,
                limit=preview_limit,
            )

            st.dataframe(
                preview,
                width="stretch",
                hide_index=True,
            )

            st.caption(
                f"Showing {len(preview)} of "
                f"{overview['row_count']:,} records."
            )

            st.divider()

            # Schema

            st.markdown("### 🧬 Column information")

            schema_data = [
                {
                    "Column": column["column_name"],
                    "Data type": column["data_type"],
                    "Missing values": column["missing_values"],
                    "Missing (%)": column["missing_percentage"],
                }
                for column in overview["columns"]
            ]

            st.dataframe(
                schema_data,
                width="stretch",
                hide_index=True,
            )

            st.divider()

            # Missing-value chart

            st.markdown("### 📊 Data quality")

            if overview["columns"]:

                quality_data = [
                    {
                        "Column": column["column_name"],
                        "Missing values": column["missing_values"],
                    }
                    for column in overview["columns"]
                ]

                fig = px.bar(
                    quality_data,
                    x="Column",
                    y="Missing values",
                    color="Missing values",
                    color_continuous_scale=["#6851B8", "#39C9A8"],
                    template="plotly_dark",
                )

                fig.update_layout(
                    paper_bgcolor="#10111F",
                    plot_bgcolor="#10111F",
                    font_color="#EDEBFF",
                    showlegend=False,
                    margin=dict(l=15, r=15, t=20, b=15),
                )

                st.plotly_chart(
                    fig,
                    width="stretch",
                )

            st.divider()

            # Regional sales analysis

            st.markdown("### 🌍 Regional sales performance")

            try:

                regional_sales = get_regional_sales(selected_dataset)

                if not regional_sales.empty:

                    fig = px.bar(
                        regional_sales,
                        x="region",
                        y="total_sales",
                        color="total_sales",
                        color_continuous_scale=["#6851B8", "#39C9A8"],
                        template="plotly_dark",
                        labels={
                            "region": "Region",
                            "total_sales": "Total sales",
                        },
                    )

                    fig.update_layout(
                        paper_bgcolor="#10111F",
                        plot_bgcolor="#10111F",
                        font_color="#EDEBFF",
                        showlegend=False,
                        margin=dict(l=15, r=15, t=20, b=15),
                    )

                    st.plotly_chart(
                        fig,
                        width="stretch",
                    )

                    highest_region = regional_sales.iloc[0]

                    st.success(
                        f"Highest-performing region: "
                        f"{highest_region['region']} "
                        f"({highest_region['total_sales']:,.0f} total sales)"
                    )

                else:

                    st.info("No regional sales data available.")

            except Exception:

                st.info(
                    "Regional sales analysis requires "
                    "region, quantity and unit_price columns."
                )

    except Exception as error:

        st.error(f"Could not inspect dataset: {error}")
