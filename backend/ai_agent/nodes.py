import os

import google.generativeai as genai

from dotenv import load_dotenv

from .state import AgentState


# ==========================================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================================

load_dotenv()


# ==========================================================
# GEMINI API KEY
# ==========================================================

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise RuntimeError(
        "❌ GEMINI_API_KEY is not set in the .env file."
    )


# ==========================================================
# CONFIGURE GEMINI
# ==========================================================

genai.configure(
    api_key=GEMINI_API_KEY
)


# ==========================================================
# GEMINI MODEL
# ==========================================================

MODEL_NAME = "gemini-3.6-flash"


# ==========================================================
# HELPER FUNCTION
# ==========================================================

def call_gemini(prompt: str) -> str:

    try:

        print("🤖 Calling Gemini...")

        model = genai.GenerativeModel(
            MODEL_NAME
        )

        response = model.generate_content(

            prompt,

            generation_config=genai.GenerationConfig(

                temperature=0.3,

                max_output_tokens=500,

            ),
        )

        if not response.text:

            print(
                "⚠️ Gemini returned an empty response."
            )

            return ""

        return response.text.strip()


    except Exception as e:

        print(
            "❌ Gemini error:",
            e
        )

        return ""


# ==========================================================
# RECOMMENDATION NODE
# ==========================================================

def generate_recommendation(
    state: AgentState
) -> AgentState:

    text = state.get(
        "text",
        ""
    )

    sentiment = state.get(
        "sentiment",
        "Unknown"
    )

    emotion = state.get(
        "emotion",
        "Unknown"
    )

    mhi_score = float(
        state.get(
            "mhi_score",
            0
        )
    )


    # ------------------------------------------------------
    # PROMPT
    # ------------------------------------------------------

    prompt = f"""
You are an expert HR analytics AI assistant.

Analyze the employee feedback below.

Employee Feedback:
{text}

Machine Learning Results:

Sentiment:
{sentiment}

Emotion:
{emotion}

Morale Health Index:
{mhi_score}/100

Generate ONE concise and practical recommendation for an HR manager.

Consider:

- employee morale
- emotional state
- workplace concerns
- communication
- recognition
- manager support
- employee engagement

Rules:

1. Do not invent facts.
2. Do not diagnose the employee.
3. Only use information available in the feedback and ML results.
4. Keep the recommendation professional.
5. Make the recommendation actionable.
6. Return ONLY the recommendation.

"""


    # ------------------------------------------------------
    # CALL GEMINI
    # ------------------------------------------------------

    recommendation = call_gemini(
        prompt
    )


    # ------------------------------------------------------
    # FALLBACK
    # ------------------------------------------------------

    if not recommendation:

        if mhi_score >= 70:

            recommendation = (
                "Employee morale appears healthy. "
                "Continue recognizing positive contributions "
                "and maintaining supportive team practices."
            )

        elif mhi_score >= 40:

            recommendation = (
                "Employee morale appears moderate. "
                "Consider improving communication, recognition "
                "and manager-employee engagement."
            )

        else:

            recommendation = (
                "Employee morale appears low. "
                "Management should investigate potential concerns "
                "and consider a supportive follow-up."
            )


    return {

        **state,

        "recommendation":
            recommendation,

    }


# ==========================================================
# EXECUTIVE SUMMARY NODE
# ==========================================================

def generate_executive_summary(
    state: AgentState
) -> AgentState:

    text = state.get(
        "text",
        ""
    )

    sentiment = state.get(
        "sentiment",
        "Unknown"
    )

    emotion = state.get(
        "emotion",
        "Unknown"
    )

    mhi_score = float(
        state.get(
            "mhi_score",
            0
        )
    )

    recommendation = state.get(
        "recommendation",
        ""
    )


    # ------------------------------------------------------
    # GEMINI PROMPT
    # ------------------------------------------------------

    prompt = f"""
You are an HR analytics AI assistant.

Analyze the following employee feedback.

Employee Feedback:
{text}

Machine Learning Results:

Sentiment:
{sentiment}

Emotion:
{emotion}

Morale Health Index:
{mhi_score}/100

AI Recommendation:
{recommendation}

Generate a concise professional executive insight for an HR dashboard.

Use exactly these four sections:

Key Observation:
[brief observation]

Employee Mood:
[describe the detected mood]

Risk Level:
[Low / Medium / High]

Recommended Action:
[one practical action]

Rules:

1. Do not invent facts.
2. Do not diagnose the employee.
3. Do not make assumptions that are not supported by the feedback.
4. Focus on employee morale and workplace engagement.
5. Keep the response concise.
"""


    # ------------------------------------------------------
    # CALL GEMINI
    # ------------------------------------------------------

    summary = call_gemini(
        prompt
    )


    # ------------------------------------------------------
    # FALLBACK
    # ------------------------------------------------------

    if not summary:

        if mhi_score >= 70:

            risk = "Low"

        elif mhi_score >= 40:

            risk = "Medium"

        else:

            risk = "High"


        summary = f"""
Key Observation:
The employee feedback has been analyzed using the sentiment and emotion models.

Employee Mood:
{emotion} with {sentiment} sentiment.

Risk Level:
{risk}

Recommended Action:
{recommendation}
""".strip()


    return {

        **state,

        "executive_summary":
            summary,

        "status":
            "completed",

    }