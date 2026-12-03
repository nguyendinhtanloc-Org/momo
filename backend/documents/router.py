from __future__ import annotations

import json
from typing import Any

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from backend.audit.service import append_audit
from backend.documents.analyzer import (
    DOCUMENT_FIXTURES,
    DOCUMENTS_DB,
    MAX_DOCUMENT_BYTES,
    analyze_document_text,
    extract_text_from_bytes,
    validate_upload,
)
from backend.documents.schemas import DocumentAnalysisResponse, DocumentType

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.get("/fixtures")
def list_document_fixtures() -> list[dict[str, Any]]:
    return [
        {
            "id": item["id"],
            "label": item["label"],
            "document_type": item["document_type"],
            "filename": item["filename"],
            "summary": item["summary"],
        }
        for item in DOCUMENT_FIXTURES.values()
    ]


@router.post("/analyze", response_model=DocumentAnalysisResponse)
async def analyze_document(
    document_type: DocumentType = Form("bill"),
    transaction_id: str | None = Form(None),
    expected_amount: float | None = Form(None),
    expected_recipient: str | None = Form(None),
    base_risk_score: int = Form(0),
    base_reasons_json: str = Form("[]"),
    fixture_id: str | None = Form(None),
    context_text: str = Form(""),
    file: UploadFile | None = File(None),
) -> DocumentAnalysisResponse:
    try:
        base_reasons = json.loads(base_reasons_json) if base_reasons_json else []
        if not isinstance(base_reasons, list):
            base_reasons = []
    except json.JSONDecodeError:
        base_reasons = []

    if fixture_id:
        fixture = DOCUMENT_FIXTURES.get(fixture_id)
        if not fixture:
            raise HTTPException(status_code=404, detail="Không tìm thấy fixture tài liệu.")
        text = fixture["text"]
        if context_text.strip():
            text = f"{text}\n{context_text.strip()}"
        result = analyze_document_text(
            text=text,
            document_type=fixture["document_type"],
            filename=fixture["filename"],
            expected_amount=expected_amount,
            expected_recipient=expected_recipient,
            transaction_id=transaction_id,
            base_risk_score=base_risk_score,
            base_reasons=base_reasons,
        )
        if transaction_id:
            append_audit(
                transaction_id,
                "document.analyzed",
                filename=result.filename,
                document_risk_score=result.document_risk_score,
                combined_policy_action=result.combined_policy_action,
            )
        return result

    if file is not None:
        raw_bytes = await file.read(MAX_DOCUMENT_BYTES + 1)
        try:
            safe_name = validate_upload(file.filename, raw_bytes)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        extracted = extract_text_from_bytes(safe_name, raw_bytes, extra_text=context_text)
        result = analyze_document_text(
            text=extracted,
            document_type=document_type,
            filename=safe_name,
            expected_amount=expected_amount,
            expected_recipient=expected_recipient,
            transaction_id=transaction_id,
            base_risk_score=base_risk_score,
            base_reasons=base_reasons,
            file_bytes=raw_bytes,
        )
        if transaction_id:
            append_audit(
                transaction_id,
                "document.analyzed",
                filename=result.filename,
                document_risk_score=result.document_risk_score,
                combined_policy_action=result.combined_policy_action,
            )
        return result

    if context_text.strip():
        result = analyze_document_text(
            text=context_text.strip(),
            document_type=document_type,
            filename="user-context-note.txt",
            expected_amount=expected_amount,
            expected_recipient=expected_recipient,
            transaction_id=transaction_id,
            base_risk_score=base_risk_score,
            base_reasons=base_reasons,
        )
        if transaction_id:
            append_audit(
                transaction_id,
                "document.analyzed",
                filename=result.filename,
                document_risk_score=result.document_risk_score,
                combined_policy_action=result.combined_policy_action,
            )
        return result

    raise HTTPException(
        status_code=400,
        detail="Vui lòng chọn fixture tài liệu, tải file lên (PDF/PNG/JPG/TXT ≤ 5MB) hoặc nhập ngữ cảnh.",
    )


@router.get("/{transaction_id}", response_model=list[DocumentAnalysisResponse])
def get_transaction_documents(transaction_id: str) -> list[DocumentAnalysisResponse]:
    return DOCUMENTS_DB.get(transaction_id, [])
