# Stock Chat AI

## Features
- 🤖 AI-powered stock market assistant
- 📈 Real-time stock data integration via yfinance
- 💬 Persistent conversation history
- 🔄 LangGraph workflow for structured responses
- 🚀 Fast responses using Groq's model

## Prerequisites
1. Python 3.8 or higher
2. Groq API key (get it from https://console.groq.com/keys)

## Installation Steps

### 1. Create a virtual environment (recommended)
```bash
python -m venv stock_chat_env
On Windows: stock_chat_env\Scripts\activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the application
```bash
streamlit run app.py
```

### 4. Open your browser
The app will automatically open in your default browser at `http://localhost:8501`

## Configuration
1. Enter your Groq API key in the sidebar
2. Start chatting about stocks!

## Example Queries
Try asking questions like:
- "What's the current price of AAPL?"
- "Tell me about Tesla's stock performance"
- "Should I invest in tech stocks right now?"
- "Explain what P/E ratio means"
- "Compare MSFT and GOOGL stocks"

## Technical Architecture

### LangGraph Workflow
The app uses a two-node workflow:
1. **Stock Analyzer**: Extracts stock symbols and fetches real-time data
2. **LLM Responder**: Generates informed responses using stock context

### Key Components
- **Streamlit**: Web UI framework
- **Groq**: Fast LLM API 
- **LangGraph**: Workflow orchestration
- **yfinance**: Real-time stock data
- **LangChain**: LLM integration and prompt management


