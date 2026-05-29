from contextlib import contextmanager
from typing import Any, Dict, List

import sqlalchemy
from sqlalchemy import text

from config import get_settings
from embeddings import embed_text, vector_to_sql_literal

_engine = None
_connector = None


def get_engine():
    global _engine, _connector
    if _engine is not None:
        return _engine

    settings = get_settings()

    if settings.instance_connection_name:
        from google.cloud.sql.connector import Connector

        _connector = Connector()

        def getconn():
            return _connector.connect(
                settings.instance_connection_name,
                "pg8000",
                user=settings.db_user,
                password=settings.db_password,
                db=settings.db_name,
            )

        _engine = sqlalchemy.create_engine(
            "postgresql+pg8000://",
            creator=getconn,
            pool_pre_ping=True,
            pool_size=5,
            max_overflow=2,
        )
    else:
        if settings.database_url:
            database_url = settings.database_url
        else:
            database_url = (
                f"postgresql+pg8000://{settings.db_user}:{settings.db_password}"
                f"@{settings.db_host}:{settings.db_port}/{settings.db_name}"
            )
        _engine = sqlalchemy.create_engine(database_url, pool_pre_ping=True)

    return _engine


@contextmanager
def db_session():
    engine = get_engine()
    with engine.begin() as conn:
        yield conn


def search_chunks(query: str, filters: Dict[str, Any], top_k: int = 8) -> List[Dict[str, Any]]:
    query_embedding = embed_text(query)
    embedding_literal = vector_to_sql_literal(query_embedding)

    where_clauses = []
    params: Dict[str, Any] = {"embedding": embedding_literal, "top_k": top_k}

    filter_map = {
        "document_type": "d.document_type",
        "discipline": "d.discipline",
        "operational_unit": "d.operational_unit",
        "status": "d.status",
    }

    for key, column in filter_map.items():
        value = filters.get(key)
        if value:
            where_clauses.append(f"{column} = :{key}")
            params[key] = value

    where_sql = " AND ".join(where_clauses)
    if where_sql:
        where_sql = "WHERE " + where_sql

    sql = text(f"""
        SELECT
            dc.id::text AS chunk_id,
            d.id::text AS document_id,
            dc.chunk_text,
            dc.page_number,
            dc.section_title,
            d.title AS document_title,
            d.document_code,
            d.document_type,
            d.discipline,
            d.operational_unit,
            d.revision,
            d.status,
            d.source_uri,
            1 - (dc.embedding <=> CAST(:embedding AS vector)) AS similarity
        FROM document_chunks dc
        JOIN documents d ON d.id = dc.document_id
        {where_sql}
        ORDER BY dc.embedding <=> CAST(:embedding AS vector)
        LIMIT :top_k
    """)

    with db_session() as conn:
        rows = conn.execute(sql, params).mappings().all()
        return [dict(row) for row in rows]
