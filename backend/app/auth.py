from jose import jwt
import os
from datetime import datetime, timedelta, timezone
SECRET = os.getenv("CONSENT_SECRET", "supersecret_demo_key")
ALGO = "HS256"
def create_consent_token(consent_row: dict, ttl_seconds: int = 3600*24*365):
    now = datetime.now(timezone.utc)
    exp = now + timedelta(seconds=ttl_seconds)
    payload = {
        "consent_id": str(consent_row["id"]),
        "sub": str(consent_row["subject_patient_id"]),
        "grantee": consent_row["grantee_id"],
        "purpose": consent_row["purpose"],
        "attributes": consent_row["attributes"],
        "actions": consent_row["allowed_actions"],
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp())
    }
    token = jwt.encode(payload, SECRET, algorithm=ALGO)
    return token
def verify_consent_token(token: str):
    payload = jwt.decode(token, SECRET, algorithms=[ALGO])
    return payload
