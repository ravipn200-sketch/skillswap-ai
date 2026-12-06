from typing import Any, Dict
from fastapi import APIRouter, Depends, Response, status

from app.core.csrf import verify_csrf_if_cookie_auth
from app.core.rate_limiter import certificate_verify_rate_limiter
from app.routes.auth import get_current_user
from app.schemas.common import APIResponse
from app.schemas.progress_schemas import (
    CertificateIssueRequest,
    CertificateRevokeRequest,
)
from app.services.certificate_service import (
    download_certificate_pdf,
    get_certificate_detail,
    issue_certificate,
    list_user_certificates,
    revoke_certificate,
    verify_certificate_by_code,
)

router = APIRouter(prefix="/certificates", tags=["Digital Certificates"])


@router.get("", response_model=APIResponse)
async def list_certificates_endpoint(
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    data = await list_user_certificates(current_user)
    return APIResponse(success=True, message="Certificates retrieved.", data=data)


@router.get(
    "/verify/{verification_code}",
    response_model=APIResponse,
    dependencies=[Depends(certificate_verify_rate_limiter)],
)
async def verify_certificate_endpoint(verification_code: str):
    data = await verify_certificate_by_code(verification_code)
    return APIResponse(success=True, message="Verification check completed.", data=data)


@router.post(
    "/issue",
    response_model=APIResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def issue_certificate_endpoint(
    payload: CertificateIssueRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    data = await issue_certificate(current_user, payload)
    return APIResponse(success=True, message="Certificate issued successfully.", data=data)


@router.get("/{certificate_id}", response_model=APIResponse)
async def get_certificate_endpoint(
    certificate_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    data = await get_certificate_detail(certificate_id, current_user)
    return APIResponse(success=True, message="Certificate retrieved.", data=data)


@router.get("/{certificate_id}/download")
async def download_certificate_endpoint(
    certificate_id: str,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    result = await download_certificate_pdf(certificate_id, current_user)
    return Response(
        content=result["pdf_bytes"],
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{result["filename"]}"',
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.post(
    "/{certificate_id}/revoke",
    response_model=APIResponse,
    dependencies=[Depends(verify_csrf_if_cookie_auth)],
)
async def revoke_certificate_endpoint(
    certificate_id: str,
    payload: CertificateRevokeRequest,
    current_user: Dict[str, Any] = Depends(get_current_user),
):
    data = await revoke_certificate(certificate_id, payload.reason, current_user)
    return APIResponse(success=True, message="Certificate revoked.", data=data)
