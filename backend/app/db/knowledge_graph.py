import networkx as nx
from app.models.schemas import CampaignAuditRequest, AuditResponse

class InMemoryKnowledgeGraph:
    def __init__(self) -> None:
        self.graph = nx.DiGraph()

    def add_audit(self, campaign: CampaignAuditRequest, audit: AuditResponse) -> None:
        brand = f"brand:{campaign.brand_name}"
        influencer = f"influencer:{campaign.influencer_name}"
        audit_node = f"audit:{audit.audit_id}"
        campaign_node = f"campaign:{campaign.brand_name}:{audit.audit_id[:8]}"

        self.graph.add_node(brand, label="Brand", name=campaign.brand_name)
        self.graph.add_node(influencer, label="Influencer", name=campaign.influencer_name)
        self.graph.add_node(campaign_node, label="Campaign", description=campaign.video_description)
        self.graph.add_node(audit_node, label="Audit", risk_score=audit.risk_score, status=audit.status)

        self.graph.add_edge(brand, campaign_node, relationship="OWNS")
        self.graph.add_edge(influencer, campaign_node, relationship="PROMOTES")
        self.graph.add_edge(campaign_node, audit_node, relationship="AUDITED_BY")

        for idx, violation in enumerate(audit.violations, start=1):
            violation_node = f"violation:{audit.audit_id}:{idx}"
            self.graph.add_node(violation_node, label="Violation", rule=violation.rule, severity=violation.severity)
            self.graph.add_edge(audit_node, violation_node, relationship="FOUND")

    def export(self) -> dict:
        nodes = [{"id": node, **attrs} for node, attrs in self.graph.nodes(data=True)]
        edges = [{"source": u, "target": v, **attrs} for u, v, attrs in self.graph.edges(data=True)]
        return {"nodes": nodes, "edges": edges}
