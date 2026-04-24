import streamlit as st
import requests
from typing import List, Dict
from utils.file_parser import parse_uploaded_file

st.set_page_config(
    page_title="Financial Chatbot",
    page_icon="💰",
    layout="wide"
)

API_BASE_URL = "http://localhost:8000"

SUPPORTED_TYPES = ["csv", "xlsx", "xls", "txt", "pdf", "docx"]


def send_message(message: str, chat_history: List[Dict] = None) -> str:
    try:
        response = requests.post(
            f"{API_BASE_URL}/chat",
            json={"message": message, "chat_history": chat_history or []}
        )
        if response.status_code == 200:
            return response.json()["response"]
        return f"Error: {response.status_code} - {response.text}"
    except requests.exceptions.ConnectionError:
        return "Error: Could not connect to chatbot API. Make sure the API server is running."
    except Exception as e:
        return f"Error: {str(e)}"


def render_response(response: str):
    """Render bot response — HTML for charts, markdown for text."""
    if "CHART_HTML:" in response:
        html_content = response.replace("CHART_HTML:", "", 1)
        st.components.v1.html(html_content, height=600)
        return html_content, True
    elif "<div" in response or "<!DOCTYPE" in response:
        st.components.v1.html(response, height=600)
        return response, True
    else:
        st.markdown(response)
        return response, False


def handle_message(prompt: str, file_context: str = None):
    """Send message (with optional file context) and display response."""
    # Build the full message shown in chat
    display_text = prompt
    if file_context:
        display_text = f"📎 *File attached*\n\n{prompt}"

    st.session_state.messages.append({"role": "user", "content": display_text})

    with st.chat_message("user"):
        st.markdown(display_text)

    # Build the message sent to the API (includes file content)
    api_message = prompt
    if file_context:
        api_message = (
            f"{prompt}\n\n"
            f"--- Attached File Content ---\n{file_context}\n--- End of File ---"
        )

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = send_message(api_message, st.session_state.messages[:-1])

        content, is_html = render_response(response)
        st.session_state.messages.append(
            {"role": "assistant", "content": content, "is_html": is_html}
        )


def main():
    st.title("💰 Financial Chatbot")
    st.markdown("Ask me about your finances, upload files for analysis, or request visualizations.")

    # Session state init
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "pending_query" not in st.session_state:
        st.session_state.pending_query = None
    if "uploaded_file_context" not in st.session_state:
        st.session_state.uploaded_file_context = None
    if "uploaded_file_name" not in st.session_state:
        st.session_state.uploaded_file_name = None

    # Render existing chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            if message.get("is_html"):
                st.components.v1.html(message["content"], height=600)
            else:
                st.markdown(message["content"])

    # File upload — parse immediately on upload, store content in session state
    uploaded_file = st.file_uploader(
        "📎 Attach a file to include in your next message (CSV, Excel, PDF, DOCX, TXT)",
        type=SUPPORTED_TYPES,
        key="file_uploader"
    )

    if uploaded_file is not None:
        # Only re-parse if it's a different file
        if uploaded_file.name != st.session_state.uploaded_file_name:
            try:
                with st.spinner(f"Parsing {uploaded_file.name}..."):
                    content = parse_uploaded_file(uploaded_file)
                st.session_state.uploaded_file_context = content
                st.session_state.uploaded_file_name = uploaded_file.name
                st.success(f"✅ **{uploaded_file.name}** attached — ask your question below.")
            except Exception as e:
                st.error(f"Failed to parse file: {e}")
                st.session_state.uploaded_file_context = None
                st.session_state.uploaded_file_name = None
        else:
            # Same file still selected — just show confirmation
            st.success(f"✅ **{uploaded_file.name}** attached — ask your question below.")
    else:
        # Uploader was cleared by user
        if st.session_state.uploaded_file_name:
            st.session_state.uploaded_file_context = None
            st.session_state.uploaded_file_name = None

    # Process pending query from sidebar buttons
    if st.session_state.pending_query:
        query = st.session_state.pending_query
        st.session_state.pending_query = None
        handle_message(query, st.session_state.uploaded_file_context)

    # Chat input
    if prompt := st.chat_input("Ask me about your finances..."):
        file_ctx = st.session_state.uploaded_file_context
        # Clear file after sending so it's not re-attached on next message
        st.session_state.uploaded_file_context = None
        st.session_state.uploaded_file_name = None
        handle_message(prompt, file_ctx)

    # Sidebar
    with st.sidebar:
        st.header("💡 Example Queries")

        example_queries = [
            "Show me my spending by category",
            "Show me my spending trend over time",
            "Which merchants did I spend the most on?",
            "Break down my spending by payment method",
            "What are the compliance requirements for investment advice?",
            "What is the fiduciary standard for financial advisors?",
        ]

        for query in example_queries:
            if st.button(query, key=f"ex_{hash(query)}", use_container_width=True):
                st.session_state.pending_query = query
                st.rerun()

        st.markdown("---")
        st.markdown("### 📎 File Upload")
        st.markdown(
            "Attach a file above the chat input to include its contents in your question.\n\n"
            "**Supported formats:**\n"
            "- CSV / Excel — transaction data\n"
            "- PDF / DOCX — reports, statements\n"
            "- TXT — notes, raw data"
        )

        st.markdown("---")
        st.markdown("### 🔧 Features")
        st.markdown(
            "- **PostgreSQL**: Query your transaction data\n"
            "- **RAG Compliance**: Regulatory information\n"
            "- **Visualizations**: Interactive Plotly charts\n"
            "- **Gemini AI**: Powered by Gemini 2.5 Flash"
        )

        if st.button("🗑️ Clear Chat History", use_container_width=True):
            st.session_state.messages = []
            st.session_state.pending_query = None
            st.session_state.uploaded_file_context = None
            st.session_state.uploaded_file_name = None
            st.rerun()


if __name__ == "__main__":
    main()
