"""
Production RAG implementation.
Set RAG_IMPLEMENTATION=production in your .env to use this.
"""
from core.rag.rag_interface import RAGInterface


class ProductionRAG(RAGInterface):

    def get_response(self, user_id: int, query: str) -> str:
        # TODO: need to implement the production RAG pipeline here
        raise NotImplementedError("ProductionRAG.get_response() is not yet implemented")
