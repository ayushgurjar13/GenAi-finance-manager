# AI Finance Manager

A multi-agent, context-aware personal finance analysis system using CrewAI, Google ADK, and Streamlit. This project demonstrates advanced agentic workflows, A2A protocol, tool integration, and structured output for financial insights.

---

## 🚀 Features

- **Sequential Multi-Agent Workflow:** Categorizer, Budgeter, and Advisor agents share context and build on each other's outputs.
- **A2A Protocol:** CrewAI agents can delegate tasks to Google ADK agents via HTTP endpoints for advanced validation and synthesis.
- **Tool Integration:** Uses custom and MCP-compliant tools (e.g., financial calculator, category analyzer, RAG tool).
- **Structured Output:** All results are validated and formatted using Pydantic models (JSON, Markdown, tables).
- **Task Monitoring & Logging:** Callback system tracks all agent actions, intermediate outputs, and errors for transparency.
- **Streamlit UI:** Interactive dashboard for uploading transactions, viewing analysis, and chatting with the AI assistant.

---

## 📦 Project Structure

```
├── app.py                      # Streamlit UI
├── README.md                   # Project documentation
├── requirements.txt            # Python dependencies
├── finance_report.md           # Generated analysis report
├── data/
│   └── transactions.csv        # Example transaction data
├── src/
│   ├── crew.py                 # CrewAI orchestration
│   ├── models.py               # Pydantic models
│   ├── logging_config.py       # Logging setup
│   ├── callback_storage.py     # Persistent callback event storage
│   ├── callbacks.py            # Callback functions
│   ├── agents/
│   │   ├── categorizer_agent.py
│   │   ├── budgeter_agent.py
│   │   ├── advisor_agent.py
│   │   └── adk_coordinator_agent.py
│   ├── tasks/
│   │   ├── categorization_task.py
│   │   ├── budgeting_task.py
│   │   └── advice_task.py
│   ├── tools/
│   │   ├── rag_tool.py
│   │   └── reflection_tool.py
│   └── a2a_server/
│       └── google_adk_a2a_server.py
├── chroma_db/                  # RAG vector database
├── callbacks/                  # Callback event logs
│   └── csv/
└── sessions/                   # Chat session logs
```

---

## 🛠️ Setup & Installation

1. **Clone the repository:**
   ```sh
   git clone https://github.com/ayushgurjar13/ai-finance-manager.git
   cd ai-finance-manager
   ```
2. **Create and activate a virtual environment:**
   ```sh
   python -m venv venv
   .\venv\Scripts\activate
   ```
3. **Install dependencies:**
   ```sh
   pip install -r requirements.txt
   ```
4. **Set up environment variables:**
   - Create a `.env` file and add your Google API key:
     ```env
     GOOGLE_API_KEY=your_google_api_key_here
     ```
5. **Run the Streamlit app:**
   ```sh
   streamlit run app.py
   ```

---

## 💡 Usage

- **Upload your transactions CSV** in the Streamlit UI.
- **View analysis results**: Categorization, budget plan, and actionable advice.
- **Chat with the AI assistant** for personalized financial tips.
- **Monitor agent actions and A2A protocol events** in the callbacks folder.

---

## 🧠 Technologies Used

- [CrewAI](https://github.com/joaomdmoura/crewAI) - Multi-agent orchestration
- [Google ADK](https://developers.google.com/adk) - Agent-to-agent protocol and validation
- [Streamlit](https://streamlit.io/) - Interactive UI
- [Pydantic](https://pydantic-docs.helpmanual.io/) - Data validation and structured output
- [ChromaDB](https://www.trychroma.com/) - RAG vector database

---

## 📑 Minimum Requirements Criteria (Implemented)

1. **Context Sharing:** Agents share intermediate outputs (sequential workflow).
2. **Tool Integration:** At least two external tools (MCP, RAG, reflection).
3. **Structured Output:** All results use Pydantic models (JSON, Markdown, tables).
4. **Task Monitoring & Logging:** Callback functions track all agent actions and errors.
5. **Agent-to-Agent Communication:** A2A protocol between CrewAI and Google ADK agents.
6. **CrewAI/ADK Framework:** Majority of logic uses CrewAI and Google ADK.

---

## 📄 License

This project is licensed under the MIT License.

---

## 🙋‍♂️ Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you would like to change.

---

## 📧 Contact

For questions or support, please contact [ayushgurjar1234@gmail.com](mailto:ayushgurjar1234@gmail.com)
