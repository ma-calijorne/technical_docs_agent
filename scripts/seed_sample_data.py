import os
import sys
from pathlib import Path

# Permite executar do root do projeto sem instalar pacote.
ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / "services" / "retrieval_api"))

from db import db_session  # noqa: E402
from embeddings import embed_text, vector_to_sql_literal  # noqa: E402
from sqlalchemy import text  # noqa: E402

SAMPLES = [
    {
        "title": "Procedimento de Bloqueio e Etiquetagem para Atividades de Manutenção",
        "document_code": "P-SEG-001",
        "document_type": "Procedimento",
        "discipline": "Segurança",
        "operational_unit": "Mina Central",
        "revision": "03",
        "status": "VIGENTE",
        "source_uri": "gs://bucket-exemplo/P-SEG-001.pdf",
        "chunks": [
            (1, "Objetivo", "Este procedimento define os requisitos mínimos para bloqueio e etiquetagem antes de intervenções em equipamentos energizados ou potencialmente energizados."),
            (4, "Sequência básica", "Antes de iniciar a manutenção, a equipe deve identificar todas as fontes de energia, comunicar a operação, isolar a energia, aplicar cadeado individual, etiquetar o ponto de bloqueio e testar energia zero."),
            (7, "Liberação", "A liberação do equipamento somente pode ocorrer após conferência da área, retirada de ferramentas, comunicação formal e remoção dos cadeados pelos respectivos responsáveis."),
        ],
    },
    {
        "title": "Instrução Técnica de Inspeção de Correias Transportadoras",
        "document_code": "INS-MEC-022",
        "document_type": "Instrução",
        "discipline": "Mecânica",
        "operational_unit": "Mina Central",
        "revision": "05",
        "status": "VIGENTE",
        "source_uri": "gs://bucket-exemplo/INS-MEC-022.pdf",
        "chunks": [
            (2, "Inspeção visual", "A inspeção visual deve verificar desalinhamento da correia, desgaste nas bordas, acúmulo de material, integridade dos roletes, ruídos anormais e presença de vibração excessiva."),
            (5, "Critérios de parada", "A operação deve ser interrompida quando forem identificados rasgos longitudinais, desalinhamento severo, travamento de roletes críticos ou risco de contato com partes móveis."),
        ],
    },
    {
        "title": "Normativo de Segurança para Trabalho em Altura",
        "document_code": "N-SEG-014",
        "document_type": "Normativo",
        "discipline": "Segurança",
        "operational_unit": "Corporativo",
        "revision": "02",
        "status": "VIGENTE",
        "source_uri": "gs://bucket-exemplo/N-SEG-014.pdf",
        "chunks": [
            (3, "Requisitos mínimos", "Trabalho em altura exige análise preliminar de risco, autorização formal, uso de sistema de proteção contra queda, inspeção dos equipamentos e plano de resgate adequado."),
            (6, "Responsabilidades", "O supervisor deve validar as condições de acesso, garantir equipe treinada e interromper a atividade quando as condições ambientais comprometerem a segurança."),
        ],
    },
]


def main():
    with db_session() as conn:
        for sample in SAMPLES:
            doc_id = conn.execute(
                text(
                    """
                    INSERT INTO documents (
                        title, document_code, document_type, discipline,
                        operational_unit, revision, status, source_uri
                    ) VALUES (
                        :title, :document_code, :document_type, :discipline,
                        :operational_unit, :revision, :status, :source_uri
                    )
                    RETURNING id
                    """
                ),
                {k: sample[k] for k in [
                    "title", "document_code", "document_type", "discipline",
                    "operational_unit", "revision", "status", "source_uri"
                ]},
            ).scalar_one()

            for idx, (page, section, chunk) in enumerate(sample["chunks"]):
                emb = vector_to_sql_literal(embed_text(chunk))
                conn.execute(
                    text(
                        """
                        INSERT INTO document_chunks (
                            document_id, chunk_text, page_number, section_title,
                            chunk_index, token_count, embedding
                        ) VALUES (
                            :document_id, :chunk_text, :page_number, :section_title,
                            :chunk_index, :token_count, CAST(:embedding AS vector)
                        )
                        """
                    ),
                    {
                        "document_id": doc_id,
                        "chunk_text": chunk,
                        "page_number": page,
                        "section_title": section,
                        "chunk_index": idx,
                        "token_count": len(chunk.split()),
                        "embedding": emb,
                    },
                )

    print("Sample data inserted successfully.")


if __name__ == "__main__":
    main()
