from typing import TypedDict


class AgentState(TypedDict, total=False):

    # Original employee feedback
    text: str

    # ML results
    sentiment: str
    emotion: str
    mhi_score: float

    # AI generated results
    recommendation: str
    executive_summary: str

    # Final result
    status: str