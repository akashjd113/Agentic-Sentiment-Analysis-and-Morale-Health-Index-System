import streamlit as st
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from db_manager import fetch_all_feedback
from mhi_pipeline import process_live_feedback
from db_manager import insert_feedback
from ai_agent import generate_executive_summary


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="MHI Agentic System",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# LOAD CSS
# ============================================================

def load_css():

    css_file = Path(__file__).parent / "styles" / "theme.css"

    if css_file.exists():

        with open(css_file, "r", encoding="utf-8") as f:

            css = f.read()

        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True
        )

    else:

        st.error(f"CSS file not found: {css_file}")


load_css()


# ============================================================
# LOAD DATA FROM MONGODB
# ============================================================

@st.cache_data(ttl=10)
def load_data():

    data = fetch_all_feedback()

    if data.empty:
        return data

    data["Date"] = pd.to_datetime(data["Date"])

    data = data.sort_values(
        by="Date"
    )

    return data


df = load_data()


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown("### MENU")

    page = st.radio(
        "Navigation",
        [
            "Dashboard Overview",
            "Analyze Feedback",
            "Analytics",
            "AI Insights",
            "Feedback History"
        ],
        label_visibility="collapsed"
    )



# ============================================================
# MAIN HEADER
# ============================================================

header_col1, header_col2 = st.columns(
    [5, 1],
    vertical_alignment="center"
)


with header_col1:

    st.title(
        "🧠Agent-Driven Morale Health Index"
    )

    st.caption(
        "Monitor sentiment, emotions, and organizational morale in real time."
    )


with header_col2:

    st.success(
        "● System Active"
    )


st.divider()


# ============================================================
# PAGE 1 — DASHBOARD OVERVIEW
# ============================================================

if page == "Dashboard Overview":

    st.subheader("📊 Live Morale Overview")


    # --------------------------------------------------------
    # EMPTY DATABASE
    # --------------------------------------------------------

    if df.empty:

        st.info(
            "No feedback data available yet. "
            "Go to 'Analyze Feedback' to add your first feedback."
        )

        st.stop()


    # --------------------------------------------------------
    # CALCULATE REAL METRICS
    # --------------------------------------------------------

    current_mhi = float(
        df.iloc[-1]["MHI_Score"]
    )

    average_mhi = round(
        df["MHI_Score"].mean(),
        1
    )

    total_feedback = len(df)

    latest_sentiment = df.iloc[-1]["Sentiment"]


    # Positive percentage

    positive_count = df[
        df["Sentiment"].str.contains(
            "Positive",
            case=False,
            na=False
        )
    ].shape[0]

    positive_percentage = round(
        (positive_count / total_feedback) * 100,
        1
    )


    # --------------------------------------------------------
    # KPI CARDS
    # --------------------------------------------------------

    col1, col2, col3, col4 = st.columns(4)


    with col1:

        st.metric(
            label="Current MHI",
            value=f"{current_mhi} / 100"
        )


    with col2:

        st.metric(
            label="Average MHI",
            value=f"{average_mhi} / 100"
        )


    with col3:

        st.metric(
            label="Total Feedback",
            value=total_feedback
        )


    with col4:

        st.metric(
            label="Positive Sentiment",
            value=f"{positive_percentage}%"
        )


    st.divider()


    # ========================================================
    # MHI TREND + GAUGE
    # ========================================================

    trend_col, gauge_col = st.columns(
        [2, 1]
    )


    # --------------------------------------------------------
    # MHI TREND
    # --------------------------------------------------------

    with trend_col:

        st.subheader(
            "📈 Morale Health Trend"
        )

        trend_df = df[
            ["Date", "MHI_Score"]
        ].copy()

        trend_df = trend_df.set_index(
            "Date"
        )


        fig = px.line(
            trend_df,
            y="MHI_Score",
            markers=True,
            template="plotly_dark"
        )


        fig.update_layout(

            height=350,

            xaxis_title="Date",

            yaxis_title="MHI Score",

            yaxis=dict(
                range=[0, 100]
            ),

            margin=dict(
                l=20,
                r=20,
                t=20,
                b=20
            ),

            paper_bgcolor="rgba(0,0,0,0)",

            plot_bgcolor="rgba(0,0,0,0)"
        )


        st.plotly_chart(
            fig,
            use_container_width=True
        )


    # --------------------------------------------------------
    # MHI GAUGE
    # --------------------------------------------------------

    with gauge_col:

        st.subheader(
            "🎯 Current MHI"
        )


        gauge = go.Figure(
            go.Indicator(

                mode="gauge+number",

                value=current_mhi,

                number={
                    "suffix": " / 100"
                },

                gauge={

                    "axis": {
                        "range": [0, 100]
                    },

                    "steps": [

                        {
                            "range": [0, 40],
                            "color": "#EF4444"
                        },

                        {
                            "range": [40, 70],
                            "color": "#F59E0B"
                        },

                        {
                            "range": [70, 100],
                            "color": "#22C55E"
                        }

                    ],

                    "threshold": {

                        "line": {
                            "color": "white",
                            "width": 4
                        },

                        "thickness": 0.75,

                        "value": current_mhi

                    }

                }
            )
        )


        gauge.update_layout(

            height=350,

            margin=dict(
                l=20,
                r=20,
                t=20,
                b=20
            ),

            paper_bgcolor="rgba(0,0,0,0)"
        )


        st.plotly_chart(
            gauge,
            use_container_width=True
        )


    # ========================================================
    # SENTIMENT + EMOTION
    # ========================================================

    sentiment_col, emotion_col = st.columns(2)


    # --------------------------------------------------------
    # SENTIMENT DISTRIBUTION
    # --------------------------------------------------------

    with sentiment_col:

        st.subheader(
            "😊 Sentiment Distribution"
        )


        sentiment_counts = (

            df["Sentiment"]

            .str.replace(
                r"\s*[🔴🟡🟢]",
                "",
                regex=True
            )

            .value_counts()

            .reset_index()
        )


        sentiment_counts.columns = [
            "Sentiment",
            "Count"
        ]


        fig = px.pie(

            sentiment_counts,

            names="Sentiment",

            values="Count",

            hole=0.55,

            template="plotly_dark"
        )


        fig.update_layout(

            height=350,

            paper_bgcolor="rgba(0,0,0,0)",

            margin=dict(
                l=20,
                r=20,
                t=20,
                b=20
            )
        )


        st.plotly_chart(
            fig,
            use_container_width=True
        )


    # --------------------------------------------------------
    # EMOTION DISTRIBUTION
    # --------------------------------------------------------

    with emotion_col:

        st.subheader(
            "🎭 Emotion Distribution"
        )


        emotion_counts = (

            df["Emotion"]

            .str.replace(
                r"\s*[😢😐😨😊😡😲]",
                "",
                regex=True
            )

            .value_counts()

            .reset_index()
        )


        emotion_counts.columns = [
            "Emotion",
            "Count"
        ]


        fig = px.bar(

            emotion_counts,

            x="Emotion",

            y="Count",

            template="plotly_dark"
        )


        fig.update_layout(

            height=350,

            paper_bgcolor="rgba(0,0,0,0)",

            plot_bgcolor="rgba(0,0,0,0)",

            margin=dict(
                l=20,
                r=20,
                t=20,
                b=20
            )
        )


        st.plotly_chart(

            fig,

            use_container_width=True
        )


# ============================================================
# PAGE 2 — ANALYZE FEEDBACK
# ============================================================

elif page == "Analyze Feedback":

    st.header(
        "📝 Analyze New Feedback"
    )

    st.caption(
        "Enter feedback to analyze sentiment, emotion, and morale health."
    )


    user_text = st.text_area(

        "Feedback/Review",

        placeholder=(
            "Example: I really enjoy working with my team, "
            "but the current workload is becoming stressful."
        ),

        height=180
    )


    if st.button(
        "Analyze Feedback",
        use_container_width=True
    ):

        if not user_text.strip():

            st.warning(
                "Please enter some feedback."
            )

        else:

            with st.spinner(
                "Running sentiment and emotion analysis..."
            ):

                result = process_live_feedback(
                    user_text
                )


                saved = insert_feedback(
                    result
                )


            if saved:

                st.success(
                    "✅ Feedback analyzed and saved successfully."
                )

                st.divider()


                # RESULTS

                col1, col2, col3 = st.columns(3)


                with col1:

                    st.metric(
                        "Sentiment",
                        result["Sentiment"]
                    )


                with col2:

                    st.metric(
                        "Emotion",
                        result["Emotion"]
                    )


                with col3:

                    st.metric(
                        "MHI Score",
                        f"{result['MHI_Score']} / 100"
                    )


                st.subheader(
                    "📝 Feedback"
                )

                st.write(
                    result["Original_Text"]
                )

                st.cache_data.clear()


# ============================================================
# PAGE 3 — ANALYTICS
# ============================================================

elif page == "Analytics":

    st.header(
        "📈 Advanced Analytics"
    )


    if df.empty:

        st.info(
            "No data available for analytics."
        )

        st.stop()


    # --------------------------------------------------------
    # FILTER
    # --------------------------------------------------------

    sentiment_filter = st.multiselect(

        "Filter by Sentiment",

        options=df["Sentiment"].unique(),

        default=df["Sentiment"].unique()
    )


    filtered_df = df[
        df["Sentiment"].isin(
            sentiment_filter
        )
    ]


    st.write(
        f"Showing {len(filtered_df)} feedback records."
    )


    # --------------------------------------------------------
    # MHI DISTRIBUTION
    # --------------------------------------------------------

    st.subheader(
        "MHI Score Distribution"
    )


    fig = px.histogram(

        filtered_df,

        x="MHI_Score",

        nbins=20,

        template="plotly_dark"
    )


    fig.update_layout(

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="rgba(0,0,0,0)"
    )


    st.plotly_chart(

        fig,

        use_container_width=True
    )


# ============================================================
# PAGE 4 — AI INSIGHTS
# ============================================================

elif page == "AI Insights":

    st.header(
        "🤖 AI-Powered Morale Insights"
    )

    st.caption(
        "Generate executive-level insights from recent feedback."
    )


    if df.empty:

        st.info(
            "No feedback data available."
        )

    else:

         if st.button(
        "✨ Generate Executive Summary & Recommendation",
        use_container_width=True):

            with st.spinner("Analyzing the data..."):

                try:

                    # Call your AI agent
                    executive_summary = generate_executive_summary()

                    st.success("✅ Analysis Complete")

                    # Display the AI-generated report
                    st.markdown(
                        executive_summary
                    )

                except Exception as e:

                    st.error(
                        f"❌ Failed to generate executive summary: {e}"
                    )
        


# ============================================================
# PAGE 5 — FEEDBACK HISTORY
# ============================================================

elif page == "Feedback History":

    st.header(
        "📂 Feedback History"
    )


    if df.empty:

        st.info(
            "No feedback records found."
        )

    else:

        display_df = df.copy()


        display_df = display_df.drop(

            columns=[
                "Cleaned_text"
            ],

            errors="ignore"
        )


        st.dataframe(

            display_df,

            use_container_width=True,

            hide_index=True
        )