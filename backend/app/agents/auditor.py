from uuid import uuid4
from app.models.schemas import CampaignAuditRequest, AuditResponse, Evidence, Violation
from app.services.vector_store import LocalVectorStore

DISCLOSURE_TERMS = ["#ad", "#sponsored", "sponsored", "advertisement", "paid partnership", "ad"]

class ComplianceAuditorAgent:
    def __init__(self, vector_store: LocalVectorStore):
        self.vector_store = vector_store

    def run(self, request: CampaignAuditRequest) -> AuditResponse:
        violations: list[Violation] = []
        relationship_exists = request.received_free_product or request.paid_partnership
        caption_lower = request.caption.lower()
        has_clear_caption_disclosure = any(term in caption_lower for term in DISCLOSURE_TERMS)

        if relationship_exists and not (request.disclosure_visible_in_video or has_clear_caption_disclosure):
            evidence = self._evidence("FTC influencer disclosure material connection hard to miss")
            violations.append(Violation(
                rule="Influencer material connection disclosure",
                severity="high",
                issue="The campaign has a brand relationship, but the disclosure is missing or unclear.",
                recommendation="Add a clear disclosure such as '#ad', 'sponsored', or 'paid partnership' in the video and caption.",
                evidence=evidence,
            ))

        if relationship_exists and request.disclosure_in_caption and not request.disclosure_visible_in_video:
            evidence = self._evidence("video endorsement disclosure should be in video not just description")
            violations.append(Violation(
                rule="Video disclosure placement",
                severity="medium",
                issue="Disclosure appears only in the caption/description, not inside the video content.",
                recommendation="Show disclosure text in the video and mention it in audio where possible.",
                evidence=evidence,
            ))

        if request.video_length_seconds <= 6:
            evidence = self._evidence("bumper ads 6 seconds maximum YouTube ad specs")
            violations.append(Violation(
                rule="YouTube bumper ad classification",
                severity="low",
                issue="Video is 6 seconds or less and should be treated as a bumper ad format.",
                recommendation="Validate this campaign against bumper ad requirements and avoid expecting skippable in-stream behavior.",
                evidence=evidence,
            ))

        risk_score = min(100, 20 + sum({"high": 45, "medium": 25, "low": 10}[v.severity] for v in violations)) if violations else 8
        status = "needs_review" if risk_score >= 50 else "passed"

        return AuditResponse(
            audit_id=str(uuid4()),
            risk_score=risk_score,
            status=status,
            summary=f"Found {len(violations)} compliance issue(s)." if violations else "No major compliance issues found.",
            violations=violations,
            human_review_required=risk_score >= 50,
        )

    def _evidence(self, query: str) -> list[Evidence]:
        return [
            Evidence(source=result.source, page=result.page, text=result.text)
            for result in self.vector_store.search(query, top_k=2)
        ]
