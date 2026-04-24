import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from typing import List, Dict
from config import config

class FinancialRAG:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=config.CHROMA_PERSIST_DIRECTORY)
        self.collection = self.client.get_or_create_collection(
            name="financial_compliance",
            metadata={"hnsw:space": "cosine"}
        )
        self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
        
    def add_documents(self, documents: List[Dict[str, str]]):
        """Add financial compliance documents to vector store"""
        texts = [doc["content"] for doc in documents]
        embeddings = self.encoder.encode(texts).tolist()
        
        self.collection.add(
            embeddings=embeddings,
            documents=texts,
            metadatas=[{"source": doc.get("source", "unknown"), 
                       "type": doc.get("type", "compliance")} for doc in documents],
            ids=[f"doc_{i}" for i in range(len(documents))]
        )
    
    def search_similar(self, query: str, n_results: int = 3) -> List[Dict]:
        """Search for similar documents based on query"""
        query_embedding = self.encoder.encode([query]).tolist()
        
        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=n_results
        )
        
        return [
            {
                "content": doc,
                "metadata": meta,
                "distance": dist
            }
            for doc, meta, dist in zip(
                results["documents"][0],
                results["metadatas"][0],
                results["distances"][0]
            )
        ]
    
    def initialize_compliance_data(self):
        """Initialize with sample financial compliance data"""
        compliance_docs = [
            {
                "content": "Financial advisors must disclose all material conflicts of interest to clients before providing investment advice.",
                "source": "SEC Rule 206(4)-7",
                "type": "compliance"
            },
            {
                "content": "Investment recommendations must be suitable for the client's financial situation, investment experience, and investment objectives.",
                "source": "FINRA Rule 2111",
                "type": "suitability"
            },
            {
                "content": "All investment advice must be provided in the best interest of the client, considering fees, risks, and potential returns.",
                "source": "Fiduciary Standard",
                "type": "fiduciary"
            },
            {
                "content": "Risk disclosures must clearly explain potential losses, market volatility, and liquidity risks associated with investments.",
                "source": "Risk Disclosure Requirements",
                "type": "risk_disclosure"
            }
        ]
        
        self.add_documents(compliance_docs)