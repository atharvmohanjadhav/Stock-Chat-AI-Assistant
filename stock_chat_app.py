
import streamlit as st
from typing import List, Dict, Any
import asyncio
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph,START,END
from typing_extensions import TypedDict
import yfinance as yf
import re

class State(TypedDict):
    messages: List[Any]
    stock_data: Dict[str, Any]

class StockChatbot:
    def __init__(self, groq_api_key: str):
        self.llm = ChatGroq(
            groq_api_key=groq_api_key,
            model_name="llama-3.3-70b-versatile",
            temperature=0.1
        )
        self.workflow = self._create_workflow()

    def _create_workflow(self):
        workflow = StateGraph(State)

        workflow.add_node("stock_analyzer", self._analyze_stock_query)
        workflow.add_node("llm_responder", self._generate_llm_response)

        workflow.add_edge(START,"stock_analyzer")
        workflow.add_edge("stock_analyzer", "llm_responder")
        workflow.add_edge("llm_responder", END)

        return workflow.compile()

    def _analyze_stock_query(self, state: State) -> State:
        last_message = state["messages"][-1]

        #this is for stock symbol extraction
        stock_symbols = re.findall(r'\b[A-Z]{1,5}\b', last_message.content)

        stock_data = {}
        for symbol in stock_symbols[:3]:
            try:
                stock = yf.Ticker(symbol)
                info = stock.info
                hist = stock.history(period="1d")

                if not hist.empty:
                    stock_data[symbol] = {
                        "current_price": hist['Close'].iloc[-1],
                        "open_price": hist['Open'].iloc[-1],
                        "high": hist['High'].iloc[-1],
                        "low": hist['Low'].iloc[-1],
                        "volume": hist['Volume'].iloc[-1],
                        "company_name": info.get('longName', symbol)
                    }
            except Exception as e:
                st.error(f"Error fetching data for {symbol}: {str(e)}")

        state["stock_data"] = stock_data
        return state

    def _generate_llm_response(self, state: State) -> State:

        # this is a system prompt for stock data
        stock_context = ""
        if state["stock_data"]:
            stock_context = "\n\nCurrent Stock Data:\n"
            for symbol, data in state["stock_data"].items():
                stock_context += f"""
                {symbol} ({data['company_name']}):
                - Current Price: ${data['current_price']:.2f}
                - Open: ${data['open_price']:.2f}
                - High: ${data['high']:.2f}
                - Low: ${data['low']:.2f}
                - Volume: {data['volume']:,}
                """

        system_prompt = f"""
            You are a knowledgeable and friendly stock market assistant. Your job is to help users understand stocks, market trends, and investment concepts.
            Always give accurate and useful explanations about finance and the stock market. 
            If current market data isn't available, clearly mention that stock prices change constantly and suggest checking real-time sources.
            When the user asks about specific stocks, use the provided current data if available. {stock_context}
            Keep your tone conversational, clear, and educational. 
            If a user asks a question that's not related to stocks or finance, politely guide them back by saying you can only answer stock-related questions.
            After each response, ask a short, relevant follow-up question to keep the conversation going.
            """


        #this is a prompt template
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "{input}")
        ])

        last_human_message = None
        for msg in reversed(state["messages"]):
            if isinstance(msg, HumanMessage):
                last_human_message = msg.content
                break

        if last_human_message:
            # chain for response generation
            chain = prompt | self.llm
            response = chain.invoke({"input": last_human_message})

            # add ai response to msg
            state["messages"].append(AIMessage(content=response.content))

        return state

    async def chat(self, user_input: str, conversation_history: List[Any]) -> str:
        #this is create initial state
        messages = conversation_history + [HumanMessage(content=user_input)]
        initial_state = State(messages=messages, stock_data={})

        # this runs the workflow
        result = await asyncio.to_thread(self.workflow.invoke, initial_state)

        # return the last response
        return result["messages"][-1].content

