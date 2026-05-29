import os
from typing import Any, Dict, List

import requests
import streamlit as st

RETRIEVAL_API_URL = os.getenv("RETRIEVAL_API_URL", "http://localhost:8080")
AGENT_ENDPOINT_URL = os.getenv("AGENT_ENDPOINT_URL", "")

st.set_page_config(page_title="Assistente Técnico Documental", layout="wide")
st.title("Assistente Técnico Documental")
st.caption("MVP para consulta conversacional em normas, instruções, procedimentos e diagramas técnicos.")

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("Filtros documentais")
    document_type = st.selectbox(
        "Tipo documental",
        ["", "Normativo", "Procedimento", "Instrução", "Diagrama"],
    )
    discipline = st.selectbox(
        "Disciplina",
        ["", "Segurança", "Mecânica", "Elétrica", "Automação", "Civil", "Operação"],
    )
    operational_unit = st.text_input("Unidade operacional", value="")
    status = st.selectbox("Status", ["VIGENTE", "EM_REVISAO", "OBSOLETO", ""])
    top_k = st.slider("Trechos recuperados", min_value=3, max_value=15, value=8)


def call_retrieval_api(question: str) -> Dict[str, Any]:
    payload = {
        "query": question,
        "filters": {
            "document_type": document_type or None,
            "discipline": discipline or None,
            "operational_unit": operational_unit or None,
            "status": status or None,
        },
        "top_k": top_k,
    }
    response = requests.post(f"{RETRIEVAL_API_URL.rstrip('/')}/search", json=payload, timeout=60)
    response.raise_for_status()
    return response.json()


def build_demo_answer(question: str, results: List[Dict[str, Any]]) -> str:
    if not results:
        return (
            "Não encontrei evidências suficientes na base documental para responder com segurança. "
            "Recomendo validar se o documento está indexado, vigente e acessível para esta consulta."
        )

    answer = [
        "Com base nos trechos técnicos recuperados, seguem as evidências documentais mais relevantes para a pergunta:",
        "",
    ]
    for idx, item in enumerate(results[:3], start=1):
        answer.append(f"{idx}. **{item.get('document_title')}**")
        answer.append(f"   - Código: {item.get('document_code') or 'N/D'}")
        answer.append(f"   - Revisão: {item.get('revision') or 'N/D'}")
        answer.append(f"   - Status: {item.get('status') or 'N/D'}")
        answer.append(f"   - Página: {item.get('page_number') or 'N/D'}")
        answer.append(f"   - Seção: {item.get('section_title') or 'N/D'}")
        answer.append(f"   - Similaridade: {item.get('similarity', 0):.3f}")
        answer.append(f"   - Trecho: {item.get('chunk_text', '')[:650]}...")
        answer.append("")

    answer.append(
        "Nesta versão demonstrativa, a UI mostra as evidências recuperadas diretamente. "
        "Na versão com Agent Runtime, o ADK sintetiza a resposta final usando a tool de busca documental."
    )
    return "\n".join(answer)


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

question = st.chat_input("Pergunte sobre normas, procedimentos, instruções ou diagramas técnicos...")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Consultando base documental..."):
            try:
                if AGENT_ENDPOINT_URL:
                    response = requests.post(
                        AGENT_ENDPOINT_URL,
                        json={"message": question},
                        timeout=120,
                    )
                    response.raise_for_status()
                    answer = response.json().get("answer", response.text)
                else:
                    retrieval = call_retrieval_api(question)
                    answer = build_demo_answer(question, retrieval.get("results", []))

                st.markdown(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})
            except Exception as exc:
                error_message = f"Falha ao consultar o assistente: {exc}"
                st.error(error_message)
                st.session_state.messages.append({"role": "assistant", "content": error_message})
