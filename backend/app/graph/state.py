from typing import TypedDict, List, Dict, Any


class AuditGraphState(TypedDict):
    campaign: Dict[str, Any]
    retrieved_policies: List[Dict[str, Any]]
    audit_result: Dict[str, Any]
    exceptions: List[str]
    needs_human_review: bool
    knowledge_graph_status: str