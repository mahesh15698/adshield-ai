# from pydantic import BaseModel, Field
# from pathlib import Path
# from uuid import uuid4
# from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
# from app.core.config import Settings, get_settings
# from app.models.schemas import CampaignAuditRequest, AuditResponse, DocumentUploadResponse, KnowledgeGraphResponse
# from app.services.pdf_loader import PdfLoader
# from app.services.vector_store import LocalVectorStore
# from app.agents.auditor import ComplianceAuditorAgent
# from app.db.knowledge_graph import InMemoryKnowledgeGraph
# from app.graph.workflow import graph
# from app.services.youtube_service import (
#     extract_video_id,
#     get_video_metadata,
#     get_video_transcript,
# )

# class YouTubeAuditRequest(BaseModel):
#     youtube_url: str

# class LangGraphAuditRequest(BaseModel):
#     campaign: dict

# router = APIRouter(prefix="/api")
# knowledge_graph = InMemoryKnowledgeGraph()
# class KnowledgeSearchRequest(BaseModel):
#     query: str = Field(..., min_length=2)
#     top_k: int = Field(default=5, ge=1, le=10)

# def get_vector_store(settings: Settings = Depends(get_settings)) -> LocalVectorStore:
#     return LocalVectorStore(settings.storage_dir)


# @router.get("/health")
# def health() -> dict:
#     return {"status": "ok", "service": "Brand Guardian AI"}


# @router.post("/documents/upload", response_model=DocumentUploadResponse)
# async def upload_document(
#     file: UploadFile = File(...),
#     settings: Settings = Depends(get_settings),
#     vector_store: LocalVectorStore = Depends(get_vector_store),
# ) -> DocumentUploadResponse:
#     if not file.filename or not file.filename.lower().endswith(".pdf"):
#         raise HTTPException(status_code=400, detail="Only PDF files are supported.")

#     document_id = str(uuid4())
#     safe_name = Path(file.filename).name
#     file_path = settings.upload_dir / f"{document_id}_{safe_name}"
#     file_path.write_bytes(await file.read())

#     pages = PdfLoader().extract_pages(file_path)
#     if not pages:
#         raise HTTPException(status_code=422, detail="No text could be extracted from the PDF.")

#     characters = vector_store.add_document(source=safe_name, pages=pages)
#     return DocumentUploadResponse(document_id=document_id, filename=safe_name, characters_extracted=characters, status="indexed")

# @router.post("/knowledge-base/search")
# def search_knowledge_base(
#     request: KnowledgeSearchRequest,
#     vector_store: LocalVectorStore = Depends(get_vector_store),
# ) -> dict:
#     results = vector_store.search(query=request.query, top_k=request.top_k)

#     return {
#         "query": request.query,
#         "total_results": len(results),
#         "results": [
#             {
#                 "source": item.source,
#                 "page": item.page,
#                 "score": round(item.score, 4),
#                 "text": item.text,
#             }
#             for item in results
#         ],
#     }

# @router.post("/audits/run", response_model=AuditResponse)
# def run_audit(
#     request: CampaignAuditRequest,
#     vector_store: LocalVectorStore = Depends(get_vector_store),
# ) -> AuditResponse:
#     auditor = ComplianceAuditorAgent(vector_store)
#     result = auditor.run(request)
#     knowledge_graph.add_audit(request, result)
#     return result


# @router.get("/knowledge-graph", response_model=KnowledgeGraphResponse)
# def get_knowledge_graph() -> KnowledgeGraphResponse:
#     data = knowledge_graph.export()
#     return KnowledgeGraphResponse(**data)


# @router.post("/youtube/audit")
# def audit_youtube_video(request: YouTubeAuditRequest):

#     video_id = extract_video_id(request.youtube_url)

#     metadata = get_video_metadata(request.youtube_url)

#     transcript = get_video_transcript(video_id)

#     campaign = {
#         "brand_name": metadata.get("uploader"),
#         "campaign_name": metadata.get("title"),
#         "influencer_name": metadata.get("uploader"),
#         "caption": metadata.get("description"),
#         "video_description": transcript[:3000],
#         "video_length_seconds": metadata.get("duration"),
#         "received_free_product": True,
#         "paid_partnership": False,
#         "disclosure_present": "#ad" in metadata.get("description", "").lower()
#     }

#     result = graph.invoke({
#         "campaign": campaign,
#         "retrieved_policies": [],
#         "audit_result": {},
#         "exceptions": [],
#         "needs_human_review": False,
#         "knowledge_graph_status": ""
#     })

#     return result

# @router.post("/langgraph/audit")
# def run_langgraph_audit(request: LangGraphAuditRequest):

#     result = graph.invoke({
#         "campaign": request.campaign,
#         "retrieved_policies": [],
#         "audit_result": {},
#         "exceptions": [],
#         "needs_human_review": False,
#         "knowledge_graph_status": ""
#     })

#     return result

from pydantic import BaseModel, Field
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.core.config import Settings, get_settings
from app.models.schemas import (
    CampaignAuditRequest,
    AuditResponse,
    DocumentUploadResponse,
    KnowledgeGraphResponse,
)
from app.services.pdf_loader import PdfLoader
from app.services.vector_store import LocalVectorStore
from app.agents.auditor import ComplianceAuditorAgent
from app.db.knowledge_graph import InMemoryKnowledgeGraph
from app.graph.workflow import graph
from app.services.youtube_service import (
    extract_video_id,
    get_video_metadata,
    get_video_transcript,
)


class YouTubeAuditRequest(BaseModel):
    youtube_url: str


class LangGraphAuditRequest(BaseModel):
    campaign: dict


class KnowledgeSearchRequest(BaseModel):
    query: str = Field(..., min_length=2)
    top_k: int = Field(default=5, ge=1, le=10)


router = APIRouter(prefix="/api")
knowledge_graph = InMemoryKnowledgeGraph()


def get_vector_store(settings: Settings = Depends(get_settings)) -> LocalVectorStore:
    return LocalVectorStore(settings.storage_dir)


def generate_final_report(result: dict) -> str:
    campaign = result.get("campaign", {})
    exceptions = result.get("exceptions", [])
    retrieved_policies = result.get("retrieved_policies", [])
    audit_result = result.get("audit_result", {})

    campaign_name = campaign.get("campaign_name", "Unknown campaign")
    brand_name = campaign.get("brand_name", "Unknown brand")
    caption = campaign.get("caption", "")
    video_description = campaign.get("video_description", "")
    received_free_product = campaign.get("received_free_product", False)
    paid_partnership = campaign.get("paid_partnership", False)
    disclosure_present = campaign.get("disclosure_present", False)

    report_parts = []

    report_parts.append(
        f"The YouTube video ad '{campaign_name}' by {brand_name} was reviewed "
        "against retrieved advertising, influencer disclosure, and YouTube ad policy documents."
    )

    if received_free_product and not disclosure_present:
        report_parts.append(
            "The campaign violates FTC influencer disclosure requirements because the campaign data "
            "indicates a material connection, such as receiving a free product, but no clear disclosure "
            "such as '#ad', 'sponsored', 'paid partnership', or similar wording was found in the caption "
            "or video description."
        )

    if paid_partnership and not disclosure_present:
        report_parts.append(
            "The campaign also appears to involve a paid partnership, but no clear paid partnership "
            "disclosure was detected."
        )

    if not disclosure_present:
        report_parts.append(
            "The caption and video description do not clearly inform viewers about any brand relationship "
            "or material connection."
        )

    if exceptions:
        report_parts.append(
            "Detected compliance issues: " + "; ".join(exceptions) + "."
        )

    if retrieved_policies:
        first_policy = retrieved_policies[0]
        report_parts.append(
            "The decision is supported by retrieved policy evidence, including "
            f"{first_policy.get('source', 'policy document')} page "
            f"{first_policy.get('page', 'N/A')}."
        )

    if audit_result and audit_result.get("llm_analysis"):
        report_parts.append(
            "The LLM audit analysis also identified compliance risks related to missing disclosure, "
            "advertising requirements, or incomplete campaign asset information."
        )

    if not exceptions and disclosure_present:
        report_parts.append(
            "No major policy violation was detected based on the available campaign information."
        )

    return " ".join(report_parts)


def enrich_audit_result(result: dict) -> dict:
    exceptions = result.get("exceptions", [])
    needs_human_review = result.get("needs_human_review", False)

    status = "FAIL" if needs_human_review or len(exceptions) > 0 else "PASS"

    result["status"] = status
    result["final_report"] = generate_final_report(result)
    result["human_review_status"] = "PENDING" if status == "FAIL" else "NOT_REQUIRED"

    return result


@router.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "Brand Guardian AI"}


@router.post("/documents/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    settings: Settings = Depends(get_settings),
    vector_store: LocalVectorStore = Depends(get_vector_store),
) -> DocumentUploadResponse:
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    document_id = str(uuid4())
    safe_name = Path(file.filename).name
    file_path = settings.upload_dir / f"{document_id}_{safe_name}"
    file_path.write_bytes(await file.read())

    pages = PdfLoader().extract_pages(file_path)

    if not pages:
        raise HTTPException(
            status_code=422,
            detail="No text could be extracted from the PDF.",
        )

    characters = vector_store.add_document(source=safe_name, pages=pages)

    return DocumentUploadResponse(
        document_id=document_id,
        filename=safe_name,
        characters_extracted=characters,
        status="indexed",
    )


@router.post("/knowledge-base/search")
def search_knowledge_base(
    request: KnowledgeSearchRequest,
    vector_store: LocalVectorStore = Depends(get_vector_store),
) -> dict:
    results = vector_store.search(query=request.query, top_k=request.top_k)

    return {
        "query": request.query,
        "total_results": len(results),
        "results": [
            {
                "source": item.source,
                "page": item.page,
                "score": round(item.score, 4),
                "text": item.text,
            }
            for item in results
        ],
    }


@router.post("/audits/run", response_model=AuditResponse)
def run_audit(
    request: CampaignAuditRequest,
    vector_store: LocalVectorStore = Depends(get_vector_store),
) -> AuditResponse:
    auditor = ComplianceAuditorAgent(vector_store)
    result = auditor.run(request)
    knowledge_graph.add_audit(request, result)
    return result


@router.get("/knowledge-graph", response_model=KnowledgeGraphResponse)
def get_knowledge_graph() -> KnowledgeGraphResponse:
    data = knowledge_graph.export()
    return KnowledgeGraphResponse(**data)


@router.post("/youtube/audit")
def audit_youtube_video(request: YouTubeAuditRequest) -> dict:
    video_id = extract_video_id(request.youtube_url)

    metadata = get_video_metadata(request.youtube_url)

    transcript = get_video_transcript(video_id)

    description = metadata.get("description", "") or ""

    campaign = {
        "brand_name": metadata.get("uploader"),
        "campaign_name": metadata.get("title"),
        "influencer_name": metadata.get("uploader"),
        "caption": description,
        "video_description": transcript[:3000],
        "video_length_seconds": metadata.get("duration"),
        "received_free_product": True,
        "paid_partnership": False,
        "disclosure_present": (
            "#ad" in description.lower()
            or "sponsored" in description.lower()
            or "paid partnership" in description.lower()
        ),
    }

    result = graph.invoke(
        {
            "campaign": campaign,
            "retrieved_policies": [],
            "audit_result": {},
            "exceptions": [],
            "needs_human_review": False,
            "knowledge_graph_status": "",
        }
    )

    result = enrich_audit_result(result)

    return result


@router.post("/langgraph/audit")
def run_langgraph_audit(request: LangGraphAuditRequest) -> dict:
    result = graph.invoke(
        {
            "campaign": request.campaign,
            "retrieved_policies": [],
            "audit_result": {},
            "exceptions": [],
            "needs_human_review": False,
            "knowledge_graph_status": "",
        }
    )

    result = enrich_audit_result(result)

    return result