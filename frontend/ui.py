import streamlit as st
import requests


BACKEND_URL = "http://127.0.0.1:5000"

st.set_page_config(page_title="PDF/TXT Chatbot", layout="wide")
st.title("<> Document Chatbot (RAG Agent)")

with st.sidebar:
    st.header("Upload Documents")
    
    uploaded_files = st.file_uploader(
        "Choose PDF or TXT files", 
        type=["pdf", "txt"], 
        accept_multiple_files=True
    )
    
    if st.button("Process Documents"):
        if uploaded_files:
            with st.spinner("Analyzing Documents..."):
                try:
                    
                    files_payload = [
                        ("files", (f.name, f.getvalue(), f.type)) for f in uploaded_files
                    ]
                    
                    response = requests.post(f"{BACKEND_URL}/ingest", files=files_payload)
                    
                    if response.status_code == 200:
                        st.success("Documents processed successfully!")
                    else:
                        st.error(f"Upload failed: {response.text}")
                except Exception as e:
                    st.error(f"Connection error: {e}")
        else:
            st.warning("Please upload at least one file.")


if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask a question about your documents..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            response = requests.post(f"{BACKEND_URL}/query", json={"query": prompt})
            
            if response.status_code == 200:
                data = response.json()
                answer = data.get("answer", "No answer found.")
                page = data.get("source_page", "Unknown")
                
               
                full_response = f"{answer}\n\n*(Source: Page {page})*"
                st.markdown(full_response)
                st.session_state.messages.append({"role": "assistant", "content": full_response})
            else:
                st.error("Backend error.")
        except Exception as e:
            st.error(f"Error connecting to backend: {e}")