import asyncio
from app.db import database, metadata
from app.crud import consents
async def init():
    await database.connect()
    # use raw SQL to create table if not exists
    await database.execute("""
    CREATE EXTENSION IF NOT EXISTS pgcrypto;
    CREATE TABLE IF NOT EXISTS consents (
      id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
      granter_user_id uuid NOT NULL,
      grantee_id text NOT NULL,
      subject_patient_id uuid NOT NULL,
      resource_type text NOT NULL,
      resource_id text,
      purpose text NOT NULL,
      attributes jsonb NOT NULL,
      allowed_actions text[] NOT NULL,
      start_ts timestamptz NOT NULL,
      end_ts timestamptz,
      status text NOT NULL DEFAULT 'active',
      created_at timestamptz DEFAULT now()
    );
    CREATE INDEX IF NOT EXISTS idx_consents_subject ON consents(subject_patient_id);
    CREATE INDEX IF NOT EXISTS idx_consents_grantee ON consents(grantee_id);
    """)
    await database.disconnect()
if __name__ == '__main__':
    asyncio.run(init())
