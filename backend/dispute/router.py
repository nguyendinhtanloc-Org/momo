from fastapi import APIRouter, HTTPException
from backend.dispute.schemas import Dispute, DisputeCreate, DisputeResolve, EvidenceSubmit
from backend.dispute.service import DisputeService

router = APIRouter(prefix="/api/disputes", tags=["Disputes"])


@router.post("", response_model=Dispute)
def create_dispute(payload: DisputeCreate):
    try:
        return DisputeService.create_dispute(payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("", response_model=list[Dispute])
def list_disputes():
    return DisputeService.list_disputes()


@router.get("/{dispute_id}", response_model=Dispute)
def get_dispute(dispute_id: str):
    dispute = DisputeService.get_dispute(dispute_id)
    if not dispute:
        raise HTTPException(status_code=404, detail="Không tìm thấy tranh chấp")
    return dispute


@router.post("/{dispute_id}/evidence", response_model=Dispute)
def submit_evidence(dispute_id: str, payload: EvidenceSubmit):
    try:
        return DisputeService.submit_evidence(dispute_id, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{dispute_id}/resolve", response_model=Dispute)
def resolve_dispute(dispute_id: str, payload: DisputeResolve):
    try:
        return DisputeService.resolve_dispute(dispute_id, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
