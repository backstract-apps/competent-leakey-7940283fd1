

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-f5dad49616b54d1caa574435dff54676-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA4MzYyMDksInAiOnsicm9hIjp7Im5zIjpbIjAxOWVhMjFjLTBhMDEtNzQ3Yy1iODUwLTJhYThiNGZhY2Q4YiJdfSwicnciOnsibnMiOlsiMDE5ZWEyMWMtMGEwMS03NDdjLWI4NTAtMmFhOGI0ZmFjZDhiIl19fSwicmlkIjoiYTYwZjRiODYtNWUzNi00N2E1LWIwMjUtYjkzNjAxMGUxNzEwIn0.x-1YJ3U4Gj0uHSAlfZ8rO7keEsrChgnjfyyNhT8brAl9x9ut6UzYTINsR9v_pFxXbS22mdJRtWKcAXQVBMElDA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

