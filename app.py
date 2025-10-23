import streamlit as st
import requests
from bs4 import BeautifulSoup
from transformers import pipeline

# --- Scraping Function ---
def scrape_text(url: str) -> str:
    """Fetches and extracts text content from a given URL."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, "html.parser")
        
        # Extract text from <p> tags
        paragraphs = soup.find_all('p')
        text_content = ' '.join([p.get_text() for p in paragraphs])
        
        # Cleanup spaces
        text_content = ' '.join(text_content.split())
        
        return text_content
    except requests.RequestException as e:
        return f"❌ Error: Failed to retrieve URL. {e}"

# --- Summarization Function ---
@st.cache_resource  # cache model loading for speed
def load_summarizer():
    return pipeline("summarization", model="facebook/bart-large-cnn")

def summarize_text(text: str, summarizer) -> str:
    """Summarizes the provided text using a pre-trained model."""
    if not text:
        return "No text to summarize."
    
    try:
        max_chunk_length = 1024
        text_chunks = [text[i:i + max_chunk_length] for i in range(0, len(text), max_chunk_length)]
        
        summary = summarizer(text_chunks, max_length=150, min_length=40, do_sample=False)
        return ' '.join([s['summary_text'] for s in summary])
    except Exception as e:
        return f"❌ Error during summarization: {e}"


# --- Streamlit App ---
st.set_page_config(page_title="URL Summarizer", page_icon="📰", layout="wide")

st.title("📰 Web Article Summarizer")
st.markdown("Paste a **URL** below, and this app will scrape the text and generate a summary using a Hugging Face model.")

# Input URL
url_input = st.text_input("Enter the article URL:")

if st.button("Summarize"):
    if url_input.strip():
        with st.spinner("🔎 Scraping the website..."):
            article_text = scrape_text(url_input)
        
        if article_text and not article_text.startswith("❌"):
            st.success("✅ Scraping successful!")
            st.subheader("Extracted Article Text")
            st.write(article_text[:1500] + "..." if len(article_text) > 1500 else article_text)

            summarizer = load_summarizer()
            with st.spinner("🤖 Summarizing... (first run may take time)"):
                summary = summarize_text(article_text, summarizer)
            
            st.subheader("📌 Summary")
            st.write(summary)
        else:
            st.error(article_text)
    else:
        st.warning("⚠️ Please enter a valid URL.")
