from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from app.core.llm import llm_service, ComplianceReport

router = APIRouter()

class AuditRequest(BaseModel):
    content: str
    document_id: str | None = None

class AuditResponse(BaseModel):
    report: ComplianceReport

@router.post("/audit", response_model=AuditResponse)
async def audit_content(request: AuditRequest):
    """
    Audits the provided text for compliance violations.
    """
    if not request.content:
        raise HTTPException(status_code=400, detail="Content cannot be empty")
    
    # In a real app, strict guardrails would intercept here before even hitting the LLM logic
    # or would wrap the LLM call.
    
    report = await llm_service.audit_content(request.content)
    
    return AuditResponse(report=report)
