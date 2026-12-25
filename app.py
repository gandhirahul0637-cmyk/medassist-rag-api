import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000/query"

st.set_page_config(page_title="MedAssist Healthcare RAG", page_icon="🏥")
st.title("🏥 MedAssist Healthcare Assistant")
st.caption("Ask questions about internal clinical operations and medical billing SOPs.")

# Sidebar: Role selector to test RBAC live
with st.sidebar:
    st.header("🔐 Staff Authentication (RBAC)")
    user_role = st.selectbox(
        "Select your staff role:",
        ["claims_processor", "clinical_ops", "admin", "intern"]
    )
    st.info(
        "**Authorized roles:** `claims_processor`, `clinical_ops`, `admin`\n\n"
        "Select **`intern`** to test RBAC blocking (`403 Forbidden`)."
    )
    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous chat messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input box
if prompt := st.chat_input("Ask a billing or clinical SOP question..."):
    # 1. Show user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. Call your FastAPI Backend
    with st.chat_message("assistant"):
        with st.spinner("Searching approved SOPs..."):
            try:
                response = requests.post(
                    API_URL,
                    headers={"x-user-role": user_role},
                    json={"question": prompt},
                    timeout=30
                )

                if response.status_code == 200:
                    data = response.json()
                    answer = data["answer"]
                    sources = data.get("sources", [])

                    # Format answer with citations
                    full_reply = answer
                    if sources:
                        source_list = "\n".join(f"- `{s}`" for s in sources)
                        full_reply += f"\n\n**Sources:**\n{source_list}"

                    st.markdown(full_reply)
                    st.session_state.messages.append({"role": "assistant", "content": full_reply})

                elif response.status_code == 403:
                    error_msg = f"🚫 **Access Denied (403):** Role `{user_role}` is not authorized to query SOPs."
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})

                else:
                    st.error(f"API Error ({response.status_code}): {response.text}")

            except requests.exceptions.ConnectionError:
                st.error("⚠️ Could not connect to FastAPI. Make sure `uvicorn src.main:app --reload` is running in another terminal.")