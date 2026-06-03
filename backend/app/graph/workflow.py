from langgraph.graph import StateGraph, END

from app.graph.state import AuditGraphState
from app.graph.nodes import (
    retrieve_policy_node,
    compliance_audit_node,
    exception_handler_node,
    human_review_node,
    knowledge_graph_node,
)

workflow = StateGraph(AuditGraphState)

workflow.add_node("retrieve_policy_node", retrieve_policy_node)
workflow.add_node("compliance_audit_node", compliance_audit_node)
workflow.add_node("exception_handler_node", exception_handler_node)
workflow.add_node("human_review_node", human_review_node)
workflow.add_node("knowledge_graph_node", knowledge_graph_node)

workflow.set_entry_point("retrieve_policy_node")

workflow.add_edge("retrieve_policy_node", "compliance_audit_node")
workflow.add_edge("compliance_audit_node", "exception_handler_node")
workflow.add_edge("exception_handler_node", "human_review_node")
workflow.add_edge("human_review_node", "knowledge_graph_node")
workflow.add_edge("knowledge_graph_node", END)

graph = workflow.compile()