from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

import pandas as pd

from ai_agent.graph import agent
from mhi_pipeline import process_live_feedback
from db_manager import insert_feedback, fetch_all_feedback


# ==========================================================
# FASTAPI APP
# ==========================================================

app = FastAPI(
    title="Agentic Sentiment Analysis & MHI API",
    description=(
        "AI-powered sentiment, emotion and "
        "Morale Health Index analysis API"
    ),
    version="1.0.0",
)


# ==========================================================
# CORS CONFIGURATION
# ==========================================================

app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)


# ==========================================================
# REQUEST MODEL
# ==========================================================

class FeedbackRequest(BaseModel):
    text: str


# ==========================================================
# ROOT ENDPOINT
# ==========================================================

@app.get("/")
def root():

    return {
        "status": "online",
        "message": "Agentic MHI API is running 🚀",
    }


# ==========================================================
# ANALYZE FEEDBACK
# ==========================================================

@app.post("/analyze")
def analyze_feedback(request: FeedbackRequest):

    try:

        # --------------------------------------------------
        # Validate input
        # --------------------------------------------------

        if not request.text.strip():

            raise HTTPException(
                status_code=400,
                detail="Feedback text cannot be empty.",
            )


        # --------------------------------------------------
        # STEP 1: RUN EXISTING ML PIPELINE
        # --------------------------------------------------

        result = process_live_feedback(
            request.text
        )

        print("\n🤖 ML RESULT:")
        print(result)


        # --------------------------------------------------
        # STEP 2: EXTRACT ML RESULTS
        # --------------------------------------------------

        sentiment = result.get(
            "Sentiment"
        )

        emotion = result.get(
            "Emotion"
        )

        mhi_score = result.get(
            "MHI_Score"
        )


        # --------------------------------------------------
        # Validate ML results
        # --------------------------------------------------

        if sentiment is None:
            raise ValueError(
                "Sentiment was not returned by ML pipeline."
            )

        if emotion is None:
            raise ValueError(
                "Emotion was not returned by ML pipeline."
            )

        if mhi_score is None:
            raise ValueError(
                "MHI score was not returned by ML pipeline."
            )


        # --------------------------------------------------
        # STEP 3: RUN AI AGENT / LANGGRAPH
        # --------------------------------------------------

        print("\n🧠 Running AI Agent...")

        agent_result = agent.invoke({

            "text": request.text,

            "sentiment": sentiment,

            "emotion": emotion,

            "mhi_score": mhi_score,

        })

        print("✅ AI Agent completed")


        # --------------------------------------------------
        # STEP 4: EXTRACT AI AGENT RESULTS
        # --------------------------------------------------

        recommendation = agent_result.get(
            "recommendation",
            ""
        )

        executive_summary = agent_result.get(
            "executive_summary",
            ""
        )


        # --------------------------------------------------
        # STEP 5: PREPARE MONGODB RECORD
        # --------------------------------------------------

        database_record = {

            "Feedback": request.text,

            "Sentiment": sentiment,

            "Emotion": emotion,

            "MHI_Score": float(mhi_score),

            "Recommendation": recommendation,

            "Executive_Summary": executive_summary,

            "Date": pd.Timestamp.now().isoformat(),

        }


        # --------------------------------------------------
        # STEP 6: SAVE TO MONGODB
        # --------------------------------------------------

        db_saved = insert_feedback(
            database_record
        )


        if db_saved:

            print(
                "💾 Feedback successfully saved to MongoDB."
            )

        else:

            print(
                "⚠️ Feedback analysis succeeded "
                "but MongoDB save failed."
            )


        # --------------------------------------------------
        # STEP 7: RETURN RESPONSE TO NEXT.JS
        # --------------------------------------------------

        return {

            "success": True,

            "result": {

                "Feedback": request.text,

                "Sentiment": sentiment,

                "Emotion": emotion,

                "MHI_Score": float(mhi_score),

            },

            "recommendation": recommendation,

            "executive_summary": executive_summary,

            "database_saved": db_saved,

        }


    except HTTPException:

        raise


    except Exception as e:

        print(
            "\n❌ Analysis Error:",
            str(e)
        )

        raise HTTPException(

            status_code=500,

            detail="Failed to analyze feedback.",

        )


# ==========================================================
# GET ALL FEEDBACK
# ==========================================================

@app.get("/feedback")
def get_feedback():

    try:

        df = fetch_all_feedback()


        # --------------------------------------------------
        # No feedback available
        # --------------------------------------------------

        if df.empty:

            return {

                "success": True,

                "data": [],

            }


        # --------------------------------------------------
        # Convert dates to strings
        # --------------------------------------------------

        if "Date" in df.columns:

            df["Date"] = df["Date"].astype(str)


        # --------------------------------------------------
        # Convert NaN / missing values
        # --------------------------------------------------

        df = df.fillna("")


        # --------------------------------------------------
        # Convert DataFrame to JSON
        # --------------------------------------------------

        data = df.to_dict(
            orient="records"
        )


        return {

            "success": True,

            "data": data,

        }


    except Exception as e:

        print(
            "❌ Feedback fetch error:",
            str(e)
        )

        raise HTTPException(

            status_code=500,

            detail="Failed to fetch feedback.",

        )


# ==========================================================
# DASHBOARD STATISTICS
# ==========================================================

@app.get("/dashboard/stats")
def dashboard_stats():

    try:

        df = fetch_all_feedback()


        # --------------------------------------------------
        # No data
        # --------------------------------------------------

        if df.empty:

            return {

                "success": True,

                "total_feedback": 0,

                "average_mhi": 0,

                "latest_mhi": 0,

                "positive_count": 0,

                "neutral_count": 0,

                "negative_count": 0,

                "positive_percentage": 0,

                "neutral_percentage": 0,

                "negative_percentage": 0,

            }


        # --------------------------------------------------
        # Total feedback
        # --------------------------------------------------

        total_feedback = len(df)


        # --------------------------------------------------
        # MHI calculations
        # --------------------------------------------------

        mhi_values = pd.to_numeric(

            df["MHI_Score"],

            errors="coerce"

        ).dropna()


        if not mhi_values.empty:

            average_mhi = round(

                float(
                    mhi_values.mean()
                ),

                2

            )

            latest_mhi = float(
                mhi_values.iloc[-1]
            )

        else:

            average_mhi = 0

            latest_mhi = 0


        # --------------------------------------------------
        # Sentiment counts
        # --------------------------------------------------

        sentiment_counts = (

            df["Sentiment"]

            .astype(str)

            .value_counts()

        )


        positive_count = int(

            sentiment_counts.get(

                "Positive 🟢",

                0

            )

        )


        neutral_count = int(

            sentiment_counts.get(

                "Neutral 🟡",

                0

            )

        )


        negative_count = int(

            sentiment_counts.get(

                "Negative 🔴",

                0

            )

        )


        # --------------------------------------------------
        # Sentiment percentages
        # --------------------------------------------------

        if total_feedback > 0:

            positive_percentage = round(

                (
                    positive_count
                    / total_feedback
                ) * 100,

                2

            )

            neutral_percentage = round(

                (
                    neutral_count
                    / total_feedback
                ) * 100,

                2

            )

            negative_percentage = round(

                (
                    negative_count
                    / total_feedback
                ) * 100,

                2

            )

        else:

            positive_percentage = 0

            neutral_percentage = 0

            negative_percentage = 0


        # --------------------------------------------------
        # Return statistics
        # --------------------------------------------------

        return {

            "success": True,

            "total_feedback": total_feedback,

            "average_mhi": average_mhi,

            "latest_mhi": latest_mhi,

            "positive_count": positive_count,

            "neutral_count": neutral_count,

            "negative_count": negative_count,

            "positive_percentage":
                positive_percentage,

            "neutral_percentage":
                neutral_percentage,

            "negative_percentage":
                negative_percentage,

        }


    except Exception as e:

        print(
            "❌ Dashboard stats error:",
            str(e)
        )

        raise HTTPException(

            status_code=500,

            detail=(
                "Failed to generate "
                "dashboard statistics."
            ),

        )


# ==========================================================
# DASHBOARD TRENDS
# ==========================================================

@app.get("/dashboard/trends")
def dashboard_trends():

    try:

        # --------------------------------------------------
        # Fetch MongoDB data
        # --------------------------------------------------

        df = fetch_all_feedback()


        # --------------------------------------------------
        # No data
        # --------------------------------------------------

        if df.empty:

            return {

                "success": True,

                "mhi_trend": [],

                "sentiment_distribution": [],

                "emotion_distribution": [],

            }


        # --------------------------------------------------
        # Validate required columns
        # --------------------------------------------------

        required_columns = [

            "Date",

            "MHI_Score",

            "Sentiment",

            "Emotion",

        ]


        missing_columns = [

            column

            for column in required_columns

            if column not in df.columns

        ]


        if missing_columns:

            raise ValueError(

                "Missing required columns: "

                + ", ".join(
                    missing_columns
                )

            )


        # --------------------------------------------------
        # DATE PROCESSING
        # --------------------------------------------------

        df["Date"] = pd.to_datetime(

            df["Date"],

            errors="coerce"

        )


        df = df.dropna(
            subset=["Date"]
        )


        df = df.sort_values(
            by="Date"
        )


        # ==================================================
        # MHI TREND
        # ==================================================

        mhi_trend = []


        for _, row in df.iterrows():

            mhi = pd.to_numeric(

                row["MHI_Score"],

                errors="coerce"

            )


            if pd.isna(mhi):

                continue


            mhi_trend.append({

                "date": row["Date"].strftime(
                    "%d %b"
                ),

                "mhi": float(mhi),

            })


        # ==================================================
        # SENTIMENT DISTRIBUTION
        # ==================================================

        sentiment_counts = (

            df["Sentiment"]

            .astype(str)

            .value_counts()

        )


        sentiment_distribution = [

            {

                "name": "Positive",

                "value": int(

                    sentiment_counts.get(

                        "Positive 🟢",

                        0

                    )

                ),

            },

            {

                "name": "Neutral",

                "value": int(

                    sentiment_counts.get(

                        "Neutral 🟡",

                        0

                    )

                ),

            },

            {

                "name": "Negative",

                "value": int(

                    sentiment_counts.get(

                        "Negative 🔴",

                        0

                    )

                ),

            },

        ]


        # ==================================================
        # EMOTION DISTRIBUTION
        # ==================================================

        emotion_counts = (

            df["Emotion"]

            .astype(str)

            .value_counts()

        )


        emotion_distribution = []


        for emotion, count in (

            emotion_counts.items()

        ):

            emotion_distribution.append({

                "name": emotion,

                "value": int(count),

            })


        # ==================================================
        # RETURN TREND DATA
        # ==================================================

        return {

            "success": True,

            "mhi_trend": mhi_trend,

            "sentiment_distribution":
                sentiment_distribution,

            "emotion_distribution":
                emotion_distribution,

        }


    except Exception as e:

        print(

            "❌ Dashboard trends error:",

            str(e)

        )

        raise HTTPException(

            status_code=500,

            detail=(
                "Failed to generate "
                "dashboard trends."
            ),

        )


# ==========================================================
# HEALTH CHECK
# ==========================================================

@app.get("/health")
def health_check():

    return {

        "status": "healthy",

        "api": "online",

        "service": "Agentic MHI Backend",

    }