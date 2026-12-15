"""
rag factory -> returns the correct rag implementation based on the

*****RAG_IMPLEMENTATION setting in .env*****

Values:
    "dev"          → DevRAG          (Development implementation)
    "production"   → ProductionRAG   (Production implementation)
"""
from core.rag.rag_interface import RAGInterface
from config.settings import settings


def get_rag_engine() -> RAGInterface:
    impl = settings.RAG_IMPLEMENTATION.lower()

    if impl == "dev":
        from core.rag.implementations.dev_rag import DevRAG
        return DevRAG()

    if impl == "production":
        from core.rag.implementations.production_rag import ProductionRAG
        return ProductionRAG()

    # default fallback
    raise ValueError(f"Unknown RAG_IMPLEMENTATION: {impl!r} (expected 'dev' or 'production')")
    