"""
Tool 1: GlobalMart RAG System
Retrieval-Augmented Generation tool for company-specific information
"""
from typing import List, Dict
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.vectorstores import FAISS
from langchain.docstore.document import Document
from config import GLOBALMART_DATA, EMBEDDING_MODEL, TOP_K_RESULTS
import os


class GlobalMartRAG:
    """RAG system for GlobalMart company information"""
    
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
        self.vector_store = None
        self._initialize_vector_store()
    
    def _initialize_vector_store(self):
        """Initialize or load the vector store"""
        documents = [
            Document(
                page_content=item["content"],
                metadata={"id": item["id"], "category": item["category"]}
            )
            for item in GLOBALMART_DATA
        ]
        
        # Create vector store
        self.vector_store = FAISS.from_documents(documents, self.embeddings)
        print("✓ GlobalMart RAG system initialized")
    
    def search(self, query: str, k: int = TOP_K_RESULTS) -> List[Dict]:
        """
        Search the GlobalMart knowledge base
        
        Args:
            query: User's question
            k: Number of results to return
            
        Returns:
            List of relevant documents with content and metadata
        """
        if not self.vector_store:
            return []
        
        results = self.vector_store.similarity_search(query, k=k)
        
        return [
            {
                "content": doc.page_content,
                "category": doc.metadata.get("category", "unknown"),
                "id": doc.metadata.get("id", "unknown")
            }
            for doc in results
        ]
    
    def query(self, question: str) -> str:
        """
        Query the RAG system and return formatted results
        
        Args:
            question: User's question
            
        Returns:
            Formatted string with relevant information
        """
        results = self.search(question)
        
        if not results:
            return "No relevant information found in GlobalMart knowledge base."
        
        # Format results
        formatted_output = "GlobalMart Information:\n\n"
        for idx, result in enumerate(results, 1):
            formatted_output += f"{idx}. {result['content']}\n"
            formatted_output += f"   Category: {result['category']}\n\n"
        
        return formatted_output.strip()


def test_rag_tool():
    """Test the RAG tool"""
    rag = GlobalMartRAG()
    
    test_queries = [
        "What is the shipping policy?",
        "How can I contact customer service?",
        "What payment methods do you accept?"
    ]
    
    print("\n" + "="*60)
    print("TESTING GLOBALMART RAG TOOL")
    print("="*60 + "\n")
    
    for query in test_queries:
        print(f"Query: {query}")
        print("-" * 60)
        result = rag.query(query)
        print(result)
        print("\n" + "="*60 + "\n")


if __name__ == "__main__":
    test_rag_tool()