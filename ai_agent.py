import os
from dotenv import load_dotenv
import pandas as pd
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from db_manager import fetch_all_feedback

# Load the API key from the .env file
load_dotenv()

# Initialize Llama-3.3 via Groq for lightning-fast inference
llm = ChatGroq(
    temperature=0.2, 
    model_name="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY")
)

def generate_executive_summary():

    # 1. Fetch all feedback
    df = fetch_all_feedback()

    if df.empty:
        return "No feedback data available yet."

    # 2. Calculate total feedback
    total_feedback = len(df)

    # ============================================================
    # FEWER THAN 10 FEEDBACKS
    # ============================================================

    if total_feedback < 10:

        recent_data = df[
            ['Date', 'Cleaned_text', 'Sentiment', 'Emotion', 'MHI_Score']
        ]

        data_string = recent_data.to_string(index=False)

        avg_mhi = round(df['MHI_Score'].mean(), 1)

        prompt = PromptTemplate.from_template(
            """
You are an AI Data Analyst providing a preliminary analysis of feedback.

Only {count} feedback records are currently available.

Because the dataset is small, provide a SHORT and PRELIMINARY summary.
Do not make strong conclusions or generalize the findings to a larger
population.

Current Average Morale Health Index (MHI):
{avg_mhi}/100

Feedback Data:
{data}

Provide exactly these three sections:

## 📊 Overall Summary
Briefly describe the overall sentiment, emotions, and MHI based on the
available feedback.

## 🔍 Key Observations
Mention 2-3 important observations or patterns visible in the feedback.

## 🎯 Initial Recommendation
Provide 1-2 simple recommendations or actions based on the available data.

IMPORTANT:
- Clearly mention that the analysis is based on limited feedback.
- Do not claim that the findings represent the entire population.
- Do not invent themes, statistics, or trends.
- Keep the analysis concise.
"""
        )

        chain = prompt | llm

        response = chain.invoke({
            "count": total_feedback,
            "avg_mhi": avg_mhi,
            "data": data_string
        })

        return response.content


    # ============================================================
    # 10 OR MORE FEEDBACKS
    # ============================================================

    else:

        # Use the latest 50 records for detailed analysis
        recent_data = df.tail(50)[
            ['Date', 'Cleaned_text', 'Sentiment', 'Emotion', 'MHI_Score']
        ]

        data_string = recent_data.to_string(index=False)

        avg_mhi = round(df['MHI_Score'].mean(), 1)

        prompt = PromptTemplate.from_template(
            """
You are an expert AI Data Analyst and Insight Generation Specialist.

You are analyzing {count} feedback records to generate a detailed,
data-driven executive report.

The feedback may come from surveys, reviews, customer feedback, user
opinions, social media comments, or organizational feedback.

Do not assume that the feedback is exclusively from employees or customers
unless the data explicitly indicates this.

============================================================
MORALE HEALTH OVERVIEW
============================================================

Current Average Morale Health Index (MHI):
{avg_mhi}/100

MHI Interpretation:
- 0-39   : Critical / Low Morale
- 40-69  : Moderate / Mixed Morale
- 70-100 : Healthy / Positive Morale

Analyze MHI together with sentiment, emotions, feedback content,
and recurring patterns.

============================================================
FEEDBACK DATA
============================================================

{data}

============================================================
ANALYSIS REQUIREMENTS
============================================================

Analyze the feedback collectively and identify meaningful patterns.

1. SENTIMENT ANALYSIS
- Identify the dominant sentiment.
- Compare positive, neutral, and negative patterns.
- Identify significant concentrations of positive or negative feedback.
- Do not overemphasize isolated feedback.

2. EMOTION ANALYSIS
- Identify dominant emotions.
- Identify recurring negative emotions such as anger, sadness, or fear.
- Identify positive emotions such as happiness.
- Identify unusual or surprising emotional patterns.

3. KEY THEMES
Identify recurring topics and issues supported by the feedback.

Only mention themes that are actually present in the data.

4. MORALE HEALTH ANALYSIS
Interpret the MHI score together with sentiment and emotion patterns.

Determine whether the overall condition appears:
- Healthy
- Moderate
- Mixed
- Concerning
- Critical

5. ANOMALIES AND RISKS
Identify:
- Very low MHI scores.
- Strong negative sentiment.
- Recurring negative emotions.
- Repeated concerns.
- Unusual patterns.
- Contradictory sentiment and emotion patterns.

6. ACTIONABLE RECOMMENDATIONS
Provide 2-4 practical recommendations directly related to the findings.

Each recommendation should include:
- Recommended action.
- Reason.
- Expected impact.

7. DATA LIMITATIONS
Mention any limitations in the available data.

============================================================
OUTPUT FORMAT
============================================================

Generate exactly these five sections:

## 1. 📊 Overall Morale & Sentiment Overview

Include:
- Number of feedback records analyzed.
- Average MHI score.
- Overall MHI classification.
- Dominant sentiment.
- Dominant emotions.
- Overall interpretation.

## 2. 🔍 Key Themes Detected

Provide 3-5 important recurring themes and explain their significance.

## 3. ⚠️ Anomalies, Risks & Concerns

Identify important risks, unusual patterns, and recurring concerns.

If no major issues are identified, state:

"No major anomalies or immediate risks were identified in the available
feedback data."

## 4. 🎯 Actionable Recommendations

Provide 2-4 prioritized recommendations with:
- Recommended action.
- Reason.
- Expected impact.

## 5. 📌 Data-Driven Conclusion

Summarize:
- Overall morale condition.
- Most important finding.
- Most important action.
- Whether continued monitoring or immediate intervention is recommended.

IMPORTANT RULES:
- Base all conclusions strictly on the provided data.
- Do not fabricate statistics, trends, or themes.
- Do not assume the feedback source.
- Do not make unsupported claims.
- Focus on patterns across the available feedback.
- Keep the report professional, objective, and data-driven.
"""
        )

        chain = prompt | llm

        response = chain.invoke({
            "count": total_feedback,
            "avg_mhi": avg_mhi,
            "data": data_string
        })

        return response.content