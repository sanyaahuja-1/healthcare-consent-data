from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import List, Optional
from uuid import UUID
from datetime import datetime, timezone
from app.db import database
from app.crud import ConsentCRUD
from app.auth import create_consent_token, verify_consent_token
from app.cache import redis_client

router = APIRouter()

class GrantRequest(BaseModel):
    granter_user_id: UUID
    grantee_id: str
    subject_patient_id: UUID
    resource_type: str
    resource_id: Optional[str] = None
    purpose: str
    attributes: List[str]
    allowed_actions: List[str]
    start_ts: datetime
    end_ts: Optional[datetime] = None

class GrantResponse(BaseModel):
    consent_id: UUID
    consent_token: str
    issued_at: datetime
    expires_at: Optional[datetime]

class RevokeResponse(BaseModel):
    consent_id: UUID
    status: str
    revoked_at: datetime

class CheckRequest(BaseModel):
    requester_id: str
    subject_id: UUID
    resource: str
    action: str
    purpose: str
    attributes: List[str]
    consent_token: Optional[str] = None

class CheckResponse(BaseModel):
    decision: str
    consent_id: Optional[UUID]
    reason: Optional[str]
    expires_at: Optional[datetime]

@router.post("", response_model=GrantResponse, status_code=status.HTTP_201_CREATED)
async def grant_consent(req: GrantRequest):
    async with database.transaction():
        consent = await ConsentCRUD.create(req.dict())
        ttl = 60 * 60 * 24 * 365
        token = create_consent_token(consent)
        await redis_client.set(f"consent:meta:{consent['id']}", token, ex=300)
        return {
            "consent_id": consent["id"],
            "consent_token": token,
            "issued_at": datetime.now(timezone.utc),
            "expires_at": req.end_ts
        }

@router.post("/{consent_id}/revoke", response_model=RevokeResponse)
async def revoke_consent(consent_id: UUID):
    async with database.transaction():
        updated = await ConsentCRUD.revoke(consent_id)
        if not updated:
            raise HTTPException(status_code=404, detail="consent_not_found")
        await redis_client.delete(f"consent:meta:{consent_id}")
        await redis_client.set(f"consent:revoked:{consent_id}", "1", ex=3600*24*30)
        return {
            "consent_id": consent_id,
            "status":"revoked",
            "revoked_at": datetime.now(timezone.utc)
        }

@router.post("/check", response_model=CheckResponse)
async def check_consent(req: CheckRequest):
    if req.consent_token:
        try:
            claims = verify_consent_token(req.consent_token)
        except Exception:
            raise HTTPException(status_code=403, detail="invalid_token")
        if req.purpose != claims.get("purpose"):
            return {"decision":"deny","reason":"purpose_mismatch"}
        allowed_attrs = set(claims.get("attributes", []))
        if not set(req.attributes).issubset(allowed_attrs):
            return {"decision":"deny","reason":"attributes_exceeded"}
        consent_id = claims.get("consent_id")
        revoked = await redis_client.get(f"consent:revoked:{consent_id}")
        if revoked:
            return {"decision":"deny","reason":"revoked"}
        return {"decision":"permit","consent_id":consent_id,"reason":"token_ok","expires_at":datetime.fromtimestamp(claims.get("exp"),timezone.utc)}
    decision = await ConsentCRUD.check(req.dict())
    return decision
