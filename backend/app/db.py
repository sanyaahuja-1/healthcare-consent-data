import os
from databases import Database
from sqlalchemy import MetaData
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@postgres:5432/consentdb")
database = Database(DATABASE_URL)
metadata = MetaData()
