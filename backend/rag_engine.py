import os
from dotenv import load_dotenv

os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_groq import ChatGroq
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

DB_FAISS_PATH = 'vector_store/db_faiss'

embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

memory = ConversationBufferMemory(
    memory_key="chat_history",
    return_messages=True,
    output_key='answer' 
)

def ingest_docs(file_paths):
    """
     Handles multiple files (PDF or TXT)
    """
    documents = []
    
    for path in file_paths:
        if path.endswith(".pdf"):
            loader = PyPDFLoader(path)
            documents.extend(loader.load())
        elif path.endswith(".txt"):
            loader = TextLoader(path)
            documents.extend(loader.load())
            
    if not documents:
        return "No valid text found."

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
    texts = text_splitter.split_documents(documents)

    db = FAISS.from_documents(texts, embeddings)
    db.save_local(DB_FAISS_PATH)
    
    memory.clear()
    
    return "Ingestion Complete"

def ask_question(query):
    if not os.path.exists(DB_FAISS_PATH):
        return {"answer": "Please upload a document first.", "source_page": "N/A"}

    db = FAISS.load_local(DB_FAISS_PATH, embeddings, allow_dangerous_deserialization=True)
    
    llm = ChatGroq(
        groq_api_key=GROQ_API_KEY, 
        model_name="llama-3.1-8b-instant", 
        temperature=0.1
    )

    qa_chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=db.as_retriever(search_kwargs={'k': 3}),
        memory=memory,
        return_source_documents=True
    )

   
    response = qa_chain.invoke({"question": query})
    
  
    answer = response.get('answer', "No answer found.")
    
    source_docs = response.get('source_documents', [])
    if source_docs:
        page_num = source_docs[0].metadata.get('page', 0)
       
        source_page = page_num + 1 if isinstance(page_num, int) else "TXT File"
    else:
        source_page = "Unknown"
    
    return {"answer": answer, "source_page": source_page}