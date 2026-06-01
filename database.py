

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-bee7da83c0334e49afec349ef560bd52-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODAzMDAxNTAsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU4MjI4LTZjMDEtNzg4Yi1hOGUyLWYyYjFlZmY3N2IwZiJdfSwicnciOnsibnMiOlsiMDE5ZTgyMjgtNmMwMS03ODhiLWE4ZTItZjJiMWVmZjc3YjBmIl19fSwicmlkIjoiYTBmNWYyOGYtNzA4Yi00NTZlLTg1M2YtZGFjYjUyODhjMjI4In0.CPuBCNoyd9vtSsJqTCCJQDso-V_ksCl3yAWni8efQQ1TDLomtgqOWcKTdF1uD4sDsksfwgy6G9fi2-mV-XSrDg",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

