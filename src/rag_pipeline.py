"""
RAG Pipeline - Document ingestion and retrieval
"""

import os
import sys
from pathlib import Path
from typing import List

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

try:
    from langchain.document_loaders import PyPDFLoader, TextLoader
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    from sentence_transformers import SentenceTransformer
    import chromadb
except ImportError:
    pass  # These will be installed via requirements.txt

class RAGPipeline:
    def __init__(self):
        self.chunk_size = config.CHUNK_SIZE
        self.chunk_overlap = config.CHUNK_OVERLAP
        self.top_k = config.TOP_K_RESULTS
        self.embedding_model = None
        self.chroma_client = None
        self.collection = None
        self._init_embeddings()
        self._init_vectorstore()
    
    def _init_embeddings(self):
        """Initialize embedding model"""
        try:
            self.embedding_model = SentenceTransformer(config.EMBEDDING_MODEL)
        except Exception as e:
            print(f"Error initializing embeddings: {e}")
    
    def _init_vectorstore(self):
        """Initialize Chroma vector store"""
        try:
            os.makedirs(config.CHROMA_DB_PATH, exist_ok=True)
            self.chroma_client = chromadb.PersistentClient(path=config.CHROMA_DB_PATH)
            self.collection = self.chroma_client.get_or_create_collection(
                name="documents",
                metadata={"hnsw:space": "cosine"}
            )
        except Exception as e:
            print(f"Error initializing vectorstore: {e}")
    
    def ingest_document(self, file_path: str) -> bool:
        """Ingest a document and store embeddings"""
        try:
            # Load document
            if file_path.endswith('.pdf'):
                from langchain.document_loaders import PyPDFLoader
                loader = PyPDFLoader(file_path)
                documents = loader.load()
            else:
                from langchain.document_loaders import TextLoader
                loader = TextLoader(file_path)
                documents = loader.load()
            
            # Split into chunks
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=self.chunk_size,
                chunk_overlap=self.chunk_overlap
            )
            chunks = text_splitter.split_documents(documents)
            
            # Generate embeddings and store
            for i, chunk in enumerate(chunks):
                embedding = self.embedding_model.encode(chunk.page_content).tolist()
                self.collection.add(
                    ids=[f"{Path(file_path).stem}_{i}"],
                    embeddings=[embedding],
                    documents=[chunk.page_content],
                    metadatas=[{"source": file_path}]
                )
            
            return True
        except Exception as e:
            print(f"Error ingesting document: {e}")
            return False
    
    def query(self, query_text: str, top_k: int = None) -> List[str]:
        """Query documents and return relevant chunks"""
        try:
            if not self.embedding_model or not self.collection:
                return []
            
            top_k = top_k or self.top_k
            query_embedding = self.embedding_model.encode(query_text).tolist()
            
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k
            )
            
            return results['documents'][0] if results['documents'] else []
        except Exception as e:
            print(f"Error querying documents: {e}")
            return []
    
    def get_context(self, query_text: str) -> str:
        """Get formatted context from RAG"""
        results = self.query(query_text)
        if results:
            return "\n---\n".join(results)
        return ""
