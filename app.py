import streamlit as st
import google.generativeai as genai
import requests

# 🔑 Replace with your valid Gemini API key
genai.configure(api_key="AIzaSyCFH5qML2h-1qc4IyhhXbTUa-mkKY3k240")  # your real Gemini key

def fetch_wikipedia_summary(query, lang='en'):
    headers = {
        "User-Agent": "GeminiWikiAgent/1.0 (https://example.com)"
    }

    # Step 1: Try Wikipedia summary API
    url = f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{query.replace(' ', '_')}"
    resp = requests.get(url, headers=headers)

    if resp.status_code == 200:
        data = resp.json()
        if "extract" in data and data["extract"]:
            title = data.get("title", query)
            return f"📖 From Wikipedia page: {title}\n\n{data['extract']}"

    # Step 2: Fallback — use search API if direct summary fails
    search_url = f"https://{lang}.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "format": "json"
    }
    resp = requests.get(search_url, params=params, headers=headers)
    try:
        data = resp.json()
        if "query" in data and data["query"]["search"]:
            title = data["query"]["search"][0]["title"]
            return fetch_wikipedia_summary(title, lang)
    except Exception:
        pass

    return "❌ No relevant Wikipedia content found."

def ask_gemini(question):
    wiki_info = fetch_wikipedia_summary(question)

    prompt = f"""
    🧠 You are a factual and up-to-date assistant.
    Question: {question}
    Wikipedia Info:
    {wiki_info}

    If Wikipedia info is missing, use your own knowledge to give the most likely correct answer (as of now).
    Give a clear and briefly explain about the answer and add some points about that answer.
    """

    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)
    return response.text

# ===================== Streamlit UI =====================
st.title("🤖 Agent")

question = st.text_input("❓ Ask your question here:")

if st.button("🚀 Get Answer"):
    if question.strip() == "":
        st.warning("⚠️ Please enter a question first!")
    else:
        with st.spinner("✨ Generating answer..."):
            answer = ask_gemini(question)
        st.subheader("🎯 Answer:")
        st.write(answer)
