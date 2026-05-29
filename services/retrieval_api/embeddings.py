import hashlib
import math
import random
from typing import List

from config import get_settings


def _normalize(vector: List[float]) -> List[float]:
    norm = math.sqrt(sum(v * v for v in vector)) or 1.0
    return [v / norm for v in vector]


def _mock_embedding(text: str, dimensions: int) -> List[float]:
    """Embedding determinístico para testes locais, sem custo e sem chamada externa."""
    seed = int(hashlib.sha256(text.encode("utf-8")).hexdigest(), 16) % (2**32)
    rnd = random.Random(seed)
    return _normalize([rnd.uniform(-1.0, 1.0) for _ in range(dimensions)])


def embed_text(text: str) -> List[float]:
    settings = get_settings()
    provider = settings.embeddings_provider.lower()

    if provider == "mock":
        return _mock_embedding(text, settings.embedding_dimensions)

    if provider == "vertexai":
        import vertexai
        from vertexai.language_models import TextEmbeddingInput, TextEmbeddingModel

        vertexai.init(project=settings.project_id, location=settings.region)
        model = TextEmbeddingModel.from_pretrained(settings.embedding_model)
        inputs = [TextEmbeddingInput(text=text, task_type="RETRIEVAL_QUERY")]
        kwargs = {}
        if settings.embedding_dimensions:
            kwargs["output_dimensionality"] = settings.embedding_dimensions
        embeddings = model.get_embeddings(inputs, **kwargs)
        return embeddings[0].values

    raise ValueError(f"Unsupported EMBEDDINGS_PROVIDER: {settings.embeddings_provider}")


def vector_to_sql_literal(vector: List[float]) -> str:
    return "[" + ",".join(f"{v:.8f}" for v in vector) + "]"
