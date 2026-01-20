import streamlit as st
from PyPDF2 import PdfReader
import re

# Minimal Streamlit app that avoids heavy external dependencies.
# It extracts text from uploaded PDFs, splits into chunks, and
# performs a simple keyword-based search to find the best matching
# chunk to answer user questions.

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="TechFlow HR Assistant", page_icon="🤖")


def get_pdf_text(pdf_docs):
    text = ""
    for pdf in pdf_docs:
        try:
            pdf_reader = PdfReader(pdf)
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        except Exception:
            # If a file can't be read as PDF, skip it
            continue
    return text


def get_text_chunks(text, chunk_size=2000, overlap=200):
    if not text:
        return []
    chunks = []
    start = 0
    text = text.replace('\r\n', '\n')
    length = len(text)
    while start < length:
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk.strip())
        start = end - overlap
    return chunks


def get_vector_store(text_chunks):
    # For this lightweight version, the "vector store" is just the list of chunks.
    if not text_chunks:
        return None
    return text_chunks


def find_best_chunk(chunks, question):
    if not chunks:
        return None, 0
    # Simple scoring: count occurrences of question keywords in each chunk
    words = re.findall(r"\w+", question.lower())
    if not words:
        return None, 0
    best = None
    best_score = 0
    for chunk in chunks:
        chunk_text = chunk.lower()
        score = sum(chunk_text.count(w) for w in words)
        if score > best_score:
            best_score = score
            best = chunk
    return best, best_score


def user_input(user_question, vector_store):
    try:
        best_chunk, score = find_best_chunk(vector_store, user_question)
        st.write("🤖 **Answer:**")
        if best_chunk and score > 0:
            # Show the most relevant snippet (trimmed)
            snippet = best_chunk
            if len(snippet) > 1000:
                snippet = snippet[:1000] + "..."
            st.write(snippet)
        else:
            st.write("I cannot find that information in the handbook.")
    except Exception as e:
        st.error(f"Error processing query: {e}")

# --- MAIN UI LAYOUT ---
def main():
    st.header("🤖 TechFlow HR Policy Chatbot")

    # Initialize session state for vector store
    if "vector_store" not in st.session_state:
        st.session_state.vector_store = None

    # Sidebar for uploading PDF
    with st.sidebar:
        st.title("📂 Document Source")
        pdf_docs = st.file_uploader("Upload your HR Handbook (PDF)", accept_multiple_files=True)
        if st.button("Submit & Process"):
            if pdf_docs:
                with st.spinner("Processing..."):
                    raw_text = get_pdf_text(pdf_docs)
                    text_chunks = get_text_chunks(raw_text)
                    # Save to session state
                    st.session_state.vector_store = get_vector_store(text_chunks)
                    st.success("Done! AI is ready.")
            else:
                st.warning("Please upload a file first.")

    # Main Chat Area
    user_question = st.text_input("Ask a question about the Leave Policy, Remote Work, etc.")

    if user_question:
        if st.session_state.vector_store:
            user_input(user_question, st.session_state.vector_store)
        else:
            st.warning("⚠️ Please upload and process the PDF in the sidebar first!")

if __name__ == "__main__":
    main()