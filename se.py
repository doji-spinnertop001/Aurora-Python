import streamlit as st
import requests
import concurrent.futures

st.title("Aurora")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"], avatar="icon.png"):
        st.markdown(message["content"])

def fetch_ddg(prompt):
    url = "https://api.duckduckgo.com/"
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        response = requests.get(url, params={"q": prompt, "format": "json", "no_html": 1}, headers=headers, timeout=5)
        response.raise_for_status()
        data = response.json()
        if data.get("AbstractText"):
            return f"__Aurora__\n{data['AbstractText']}"
        elif data.get("RelatedTopics"):
            topics = [topic["Text"] for topic in data["RelatedTopics"] if "Text" in topic]
            if topics:
                return f"__Aurora__\n- " + "\n- ".join(topics[:12])
    except Exception as e:
        pass
    return "__Aurora__ No instant summary found for this query."

def fetch_openlibrary(prompt):
    url = "https://openlibrary.org/search.json"
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        response = requests.get(url, params={"q": prompt, "limit": 3}, headers=headers, timeout=5)
        response.raise_for_status()
        data = response.json()
        if data.get("docs"):
            books = []
            for doc in data["docs"]:
                title = doc.get("title", "Unknown Title")
                author = doc.get("author_name", ["Unknown Author"])[0]
                books.append(f"_{title}_ by {author}")
            return "**📚 Open Library (Related Books):**\n- " + "\n- ".join(books)
    except Exception as e:
        pass
    return "**📚 Open Library:** No relevant books found."

# React to user input
if prompt := st.chat_input("Ask something..."):
    # Display user message in chat message container
    st.chat_message("user", avatar="h5.jpg").markdown(prompt)
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Fetch responses concurrently for better performance
    with concurrent.futures.ThreadPoolExecutor() as executor:
        future_ddg = executor.submit(fetch_ddg, prompt)
        future_ol = executor.submit(fetch_openlibrary, prompt)
        
        reply_ddg = future_ddg.result()
        reply_ol = future_ol.result()

    # Merge responses
    reply = f"{reply_ddg}\n\n---\n\n{reply_ol}"

    # Display assistant response in chat message container
    with st.chat_message("assistant",avatar="icon.png"):
        st.markdown(reply)
    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": reply})