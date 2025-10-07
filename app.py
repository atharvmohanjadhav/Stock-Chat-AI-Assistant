import streamlit as st
from stock_chat_app import StockChatbot
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
import asyncio

def main():
    st.set_page_config(
        page_title="Stock Chat AI Assistant",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    st.title("Stock AI")
    st.markdown("Ask to Stock AI about stocks, market trends, and investments!")

    with st.sidebar:
        st.header("API KEY")
        groq_api_key = st.text_input(
            "Enter your Groq API Key",
            type="password",
        )

        if st.button("Clear Chat History"):
            st.session_state.messages = []
            st.rerun()

    # check if api key is entered by user or not
    if not groq_api_key:
        st.warning("Please enter your Groq API key in the sidebar to continue.")
        return

    # here i have initialize chatbot
    if "chatbot" not in st.session_state:
        st.session_state.chatbot = StockChatbot(groq_api_key)

    # here i have initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []

    #this for display chat history
    chat_container = st.container()
    with chat_container:
        for i, message in enumerate(st.session_state.messages):
            if isinstance(message, HumanMessage):
                with st.chat_message("user"):
                    st.write(message.content)
            elif isinstance(message, AIMessage):
                with st.chat_message("assistant"):
                    st.write(message.content)

    # user input for chat
    if prompt := st.chat_input("Ask me about stocks..."):
        with st.chat_message("user"):
            st.write(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    response = asyncio.run(
                        st.session_state.chatbot.chat(prompt, st.session_state.messages)
                    )
                    st.write(response)

                    # add msg in session states
                    st.session_state.messages.append(HumanMessage(content=prompt))
                    st.session_state.messages.append(AIMessage(content=response))

                except Exception as e:
                    st.error("Please check your API key and try again.")

if __name__ == "__main__":
    main()
