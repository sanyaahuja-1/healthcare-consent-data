from sqlalchemy import Table, Column, String, TIMESTAMP, JSON, text, ARRAY, select, update
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from app.db import metadata, database
import uuid
from datetime import datetime, timezone

consents = Table(
    "consents", metadata,
    Column("id", PGUUID(as_uuid=True), primary_key=True, server_default=text("gen_random_uuid()")),
    Column("granter_user_id", PGUUID(as_uuid=True), nullable=False),
    Column("grantee_id", String, nullable=False),
    Column("subject_patient_id", PGUUID(as_uuid=True), nullable=False),
    Column("resource_type", String, nullable=False),
    Column("resource_id", String, nullable=True),
    Column("purpose", String, nullable=False),
    Column("attributes", JSON, nullable=False),
    Column("allowed_actions", ARRAY(String), nullable=False),
    Column("start_ts", TIMESTAMP(timezone=True), nullable=False),
    Column("end_ts", TIMESTAMP(timezone=True)),
    Column("status", String, nullable=False, server_default=text("'active'")),
    Column("created_at", TIMESTAMP(timezone=True), nullable=False, server_default=text("now()"))
)

class ConsentCRUD:
    @staticmethod
    async def create(payload: dict):
        query = consents.insert().values(**payload).returning(*consents.c)
        row = await database.fetch_one(query)
        return dict(row)

    @staticmethod
    async def revoke(consent_id):
        q = consents.update().where(consents.c.id == consent_id).values(status="revoked").returning(consents.c.id)
        row = await database.fetch_one(q)
        return row

    @staticmethod
    async def check(payload: dict):
        q = select([consents]).where(
            (consents.c.subject_patient_id == payload["subject_id"]) &
            (consents.c.grantee_id == payload["requester_id"]) &
            (consents.c.status == "active")
        ).limit(1)
        row = await database.fetch_one(q)
        if not row:
            return {"decision":"deny","reason":"no_active_consent"}
        attrs = set(dict(row)["attributes"])
        if not set(payload["attributes"]).issubset(attrs):
            return {"decision":"deny","reason":"attributes_exceeded"}
        return {"decision":"permit","consent_id":row["id"],"reason":"db_policy_ok"}
