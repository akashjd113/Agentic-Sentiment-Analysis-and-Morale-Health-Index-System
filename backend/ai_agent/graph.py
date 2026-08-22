from langgraph.graph import StateGraph, START, END

from .state import AgentState
from .nodes import (
    generate_recommendation,
    generate_executive_summary,
)


# =========================================================
# CREATE GRAPH
# =========================================================

workflow = StateGraph(AgentState)


# =========================================================
# ADD NODES
# =========================================================

workflow.add_node(
    "recommendation",
    generate_recommendation
)

workflow.add_node(
    "executive_summary",
    generate_executive_summary
)


# =========================================================
# DEFINE FLOW
# =========================================================

workflow.add_edge(
    START,
    "recommendation"
)

workflow.add_edge(
    "recommendation",
    "executive_summary"
)

workflow.add_edge(
    "executive_summary",
    END
)


# =========================================================
# COMPILE
# =========================================================

agent = workflow.compile()