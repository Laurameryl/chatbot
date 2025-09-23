import nltk
import streamlit as st
import os
import streamlit as st
import nltk
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import nltk

# Make sure both punkt and punkt_tab are available
nltk.download("punkt")
nltk.download("punkt_tab")


# Configure NLTK for Streamlit Cloud
@st.cache_resource
def setup_nltk():
    # Create a writable directory for NLTK data
    nltk_dir = '/tmp/nltk_data'
    os.makedirs(nltk_dir, exist_ok=True)
    nltk.data.path.append(nltk_dir)
    
    # Download required NLTK resources
    resources = ['punkt']
    
    for resource in resources:
        try:
            if resource == 'punkt':
                nltk.data.find('tokenizers/punkt')
            st.write(f"✓ {resource} found")
        except LookupError:
            st.write(f"📥 Downloading {resource}...")
            nltk.download(resource, download_dir=nltk_dir, quiet=True)
            st.write(f"✓ {resource} downloaded")

# Initialize NLTK
setup_nltk()

# Now safely import and use NLTK
from nltk.tokenize import sent_tokenize

# Your existing preprocessing function
def preprocess(text):
    sentences = sent_tokenize(text)
    return sentences


# Download punkt tokenizer if not available
import nltk
nltk.download('punkt', quiet=True)
from nltk.tokenize import sent_tokenize

# -----------------------------
# Preprocess the text
# -----------------------------
def preprocess(text):
    text = text.lower()
    text = re.sub(r'\s+', ' ', text)  # remove extra spaces/newlines
    return text

# Load the book (must be saved as sherlock.txt in the same folder)
with open("sherlock.txt", "r", encoding="utf-8") as f:
    raw_text = f.read()

processed_text = preprocess(raw_text)
sentences = nltk.sent_tokenize(processed_text)

# -----------------------------
# Chunk sentences into groups for context
# -----------------------------
def chunk_text(sentences, chunk_size=5):
    chunks = []
    for i in range(0, len(sentences), chunk_size):
        chunk = " ".join(sentences[i:i+chunk_size])
        chunks.append(chunk)
    return chunks

chunks = chunk_text(sentences)

# -----------------------------
# Find relevant text
# -----------------------------
def get_most_relevant_chunks(query):
    vectorizer = TfidfVectorizer(stop_words="english")
    vectors = vectorizer.fit_transform([query] + chunks)
    cosine_similarities = cosine_similarity(vectors[0:1], vectors[1:])

    # Get top 2 relevant chunks
    top_indices = cosine_similarities.argsort()[0][-2:][::-1]
    results = [chunks[i] for i in top_indices]
    return results

# -----------------------------
# Simple summarizer
# -----------------------------
def summarize_text(text, max_sentences=2):
    """Extract top sentences based on order (simple heuristic)."""
    sents = nltk.sent_tokenize(text)
    summary = " ".join(sents[:max_sentences])
    return summary

# -----------------------------
# Chatbot function
# -----------------------------
def chatbot(query):
    query_lower = query.lower()

    # 🎯 Direct answers for common questions
    if "who are you" in query_lower or "who is sherlock" in query_lower:
        return "I am Sherlock Holmes, a consulting detective of Baker Street. I specialize in observation, deduction, and solving the mysteries others cannot."
    if "who is watson" in query_lower or "tell me about watson" in query_lower:
        return "Dr. John H. Watson is my trusted friend, companion, and biographer. He is a man of medical training, courage, and loyalty."
    if "where do you live" in query_lower or "baker street" in query_lower:
        return "I reside at 221B Baker Street, London, where clients often come seeking my help."
    if "what do you do" in query_lower or "your job" in query_lower:
        return "I am a consulting detective. When the police or private individuals are at a loss, they turn to me for assistance."
    if "who is moriarty" in query_lower:
        return "Professor James Moriarty is my greatest adversary — a man of brilliant intellect turned to crime. He is the Napoleon of crime."
    if "who wrote your stories" in query_lower or "author" in query_lower:
        return "My adventures were recorded by my faithful companion, Dr. Watson, and published by Sir Arthur Conan Doyle."

    # 🧩 Otherwise: fallback to book-based retrieval
    relevant_chunks = get_most_relevant_chunks(query)
    combined_text = " ".join(relevant_chunks)
    summary = summarize_text(combined_text, max_sentences=2)

    return f"I am Sherlock Holmes, your consulting detective. {summary.capitalize()}"

# -----------------------------
# Streamlit app
# -----------------------------
def main():
    st.title("🕵️ Sherlock Holmes Chatbot")
    st.write("You are now conversing with Sherlock Holmes himself. Ask me anything about my adventures!")

    user_input = st.text_input("Your question:")
    ask_button = st.button("🔎 Ask Sherlock")

    if ask_button and user_input.strip():
        answer = chatbot(user_input)
        st.markdown("**Sherlock says:**")
        st.success(answer)

if __name__ == "__main__":
    main()






