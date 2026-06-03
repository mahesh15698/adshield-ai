from dotenv import load_dotenv
import os
load_dotenv()
from langchain_openai import ChatOpenAI
from app.graph.state import AuditGraphState
from app.services.vector_store import LocalVectorStore
from app.core.config import get_settings

settings = get_settings()

vector_store = LocalVectorStore(
    storage_dir=settings.storage_dir
)

llm = ChatOpenAI(
    model="gpt-4.1-mini",
    temperature=0,
)


def retrieve_policy_node(state: AuditGraphState):
    campaign = state["campaign"]

    search_query = (
        "FTC influencer disclosure financial relationship "
        "free discounted products paid partnership disclosure hard to miss "
        "YouTube bumper ad length video requirements "
        f"{campaign}"
    )

    retrieved_items = vector_store.search(query=search_query, top_k=5)

    policies = [
        {
            "source": item.source,
            "page": item.page,
            "score": round(item.score, 4),
            "text": item.text,
        }
        for item in retrieved_items
    ]

    return {
        "retrieved_policies": policies
    }


def compliance_audit_node(state: AuditGraphState):
    campaign = state["campaign"]
    policies = state["retrieved_policies"]

    prompt = f"""
    You are an enterprise AI compliance auditor.

    Campaign:
    {campaign}

    Policies:
    {policies}

    Analyze:
    - FTC disclosure compliance
    - YouTube ad compliance
    - Missing disclosures
    - Risk level
    - Human review requirement

    Return JSON.
    """

    response = llm.invoke(prompt)

    return {
        "audit_result": {
            "llm_analysis": response.content
        }
    }


def exception_handler_node(state: AuditGraphState):
    audit_result = state.get("audit_result", {})
    audit_text = str(audit_result).lower()

    exceptions = []

    if "missing disclosure" in audit_text or "no clear disclosure" in audit_text:
        exceptions.append("Missing disclosure detected.")

    if "ftc_disclosure_compliance" in audit_text and "false" in audit_text:
        exceptions.append("FTC disclosure compliance failed.")

    if "risk_level" in audit_text and ("medium" in audit_text or "high" in audit_text):
        exceptions.append("Medium or high risk campaign requires review.")

    return {
        "exceptions": exceptions
    }


def human_review_node(state: AuditGraphState):
    audit_result = state.get("audit_result", {})
    exceptions = state.get("exceptions", [])

    audit_text = str(audit_result).lower()

    needs_review = (
        len(exceptions) > 0
        or "human_review_required" in audit_text
        or "human review required" in audit_text
        or "missing disclosure" in audit_text
        or "no clear disclosure" in audit_text
        or "risk_level" in audit_text and ("medium" in audit_text or "high" in audit_text)
    )

    return {
        "needs_human_review": needs_review
    }


def knowledge_graph_node(state: AuditGraphState):
    return {
        "knowledge_graph_status": "UPDATED"
    }