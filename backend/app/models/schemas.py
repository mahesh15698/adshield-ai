from pydantic import BaseModel, Field

class DocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    characters_extracted: int
    status: str

class CampaignAuditRequest(BaseModel):
    brand_name: str = Field(..., min_length=1)
    influencer_name: str = Field(..., min_length=1)
    video_description: str = Field(..., min_length=5)
    caption: str = Field(..., min_length=1)
    video_length_seconds: int = Field(..., ge=1)
    received_free_product: bool = False
    paid_partnership: bool = False
    disclosure_visible_in_video: bool = False
    disclosure_in_caption: bool = False

class Evidence(BaseModel):
    source: str
    page: int | None = None
    text: str

class Violation(BaseModel):
    rule: str
    severity: str
    issue: str
    recommendation: str
    evidence: list[Evidence] = []

class AuditResponse(BaseModel):
    audit_id: str
    risk_score: int
    status: str
    summary: str
    violations: list[Violation]
    human_review_required: bool

class KnowledgeGraphResponse(BaseModel):
    nodes: list[dict]
    edges: list[dict]
