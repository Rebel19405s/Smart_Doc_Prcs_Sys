from langchain_ollama import OllamaEmbeddings
from config.settings import  EMBEDDING_MODEL
from typing import List


class EmbeddingGenerator:
    """Class for generating embeddings using Ollama"""
    
    def __init__(self):
        self.model = EMBEDDING_MODEL
        self.embedder = OllamaEmbeddings(model=self.model)
    
    def embed_query(self, text: str) -> List[float]:
        """Generate embedding for a single text query"""
        try:
            response = self.embedder.embed_query(text=text)
            return response
        except Exception as e:
            print(f"Error generating embedding: {e}")
            raise
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple documents"""
        embeddings = []
        for text in texts:
            embedding = self.embed_query(text)
            embeddings.append(embedding)
        return embeddings


# def get_embedding_model():
#     """Get embedding model instance"""
#     return EmbeddingGenerator()

embedding_object = EmbeddingGenerator()