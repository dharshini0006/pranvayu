from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
import os

FAISS_PATH = "faiss_index"

def build_rag(pdf_path="docs/who_airquality.pdf"):
    print("Building RAG index from PDF...")
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(documents)
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    db = FAISS.from_documents(chunks, embeddings)
    db.save_local(FAISS_PATH)
    print("RAG index built and saved.")
    return db

def load_rag():
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    db = FAISS.load_local(FAISS_PATH, embeddings, allow_dangerous_deserialization=True)
    return db

def get_context(query, db, k=3):
    docs = db.similarity_search(query, k=k)
    return "\n".join([d.page_content for d in docs])