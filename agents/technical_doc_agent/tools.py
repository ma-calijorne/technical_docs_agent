import os
from typing import Any, Dict, Optional

import requests

RETRIEVAL_API_URL = os.getenv("RETRIEVAL_API_URL", "http://localhost:8080")


def search_technical_documents(
    query: str,
    document_type: Optional[str] = None,
    discipline: Optional[str] = None,
    operational_unit: Optional[str] = None,
    status: Optional[str] = "VIGENTE",
    top_k: int = 8,
) -> Dict[str, Any]:
    """
    Busca trechos relevantes na base documental técnica.

    Args:
        query: Pergunta ou termo técnico informado pelo usuário.
        document_type: Tipo documental, como Normativo, Instrução, Procedimento ou Diagrama.
        discipline: Disciplina técnica, como Elétrica, Mecânica, Civil, Automação ou Segurança.
        operational_unit: Unidade operacional, planta, mina ou site.
        status: Status documental. Por padrão, busca apenas documentos vigentes.
        top_k: Quantidade máxima de trechos retornados.

    Returns:
        Dicionário com trechos recuperados, metadados documentais e fontes.
    """
    payload = {
        "query": query,
        "filters": {
            "document_type": document_type,
            "discipline": discipline,
            "operational_unit": operational_unit,
            "status": status,
        },
        "top_k": top_k,
    }

    try:
        response = requests.post(
            f"{RETRIEVAL_API_URL.rstrip('/')}/search",
            json=payload,
            timeout=30,
        )
        response.raise_for_status()
        return response.json()
    except Exception as exc:
        return {
            "status": "error",
            "message": f"Falha ao consultar a base documental: {exc}",
            "results": [],
        }
