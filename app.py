import streamlit as st
from core.graph import build_graph

st.set_page_config(
    page_title="DevOps Incident Copilot", 
    page_icon="🛠️", 
    layout="centered"
)

@st.cache_resource
def get_backend():
    return build_graph()

app_backend = get_backend()

if "messages" not in st.session_state:
    st.session_state.messages = []


# UI LAYOUT
st.title("DevOps Incident Copilot")
st.markdown(
    "Welcome to the Automated Incident Resolution Engine. Paste an error traceback, "
    "describe a bug, or ask about the target system architecture. The Copilot will analyze "
    "the codebase and historical incident logs to diagnose the issue."
)
st.divider()

# Render existing chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# EXECUTION LOOP
if prompt := st.chat_input("Paste your error log or ask a system question..."):
    
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("assistant"):
        with st.spinner("Diagnosing incident and cross-referencing logs..."):
            try:
                inputs = {"question": prompt}
                result = app_backend.invoke(inputs)
                generation = result["generation"]
                st.markdown(generation)
                
                st.session_state.messages.append({"role": "assistant", "content": generation})
                
            except Exception as e:
                error_msg = f"An error occurred during diagnosis: {str(e)}"
                st.error(error_msg)