# Local AI Data Analyst 📊🤖

A powerful, entirely local-first AI data analyst application. Upload your CSV datasets and chat naturally to generate insights, clean data, compute statistics, and create interactive visualizations, all powered by local LLMs (Llama 3 8B) running via Ollama. 

Your data never leaves your machine.

## ✨ Features

- **Conversational Interface:** Chat with your dataset naturally using a sleek, modern UI.
- **Agentic Reasoning (ReAct):** The AI "thinks" before it acts, explaining its reasoning before writing data queries.
- **Interactive Visualizations:** Ask for charts (bar, line, scatter) and the AI will generate responsive, interactive Plotly charts directly in the chat.
- **Data Manipulation Tools:** The AI has access to a suite of Pandas tools to:
  - Extract schema and missing value metadata.
  - Compute descriptive statistics.
  - Group, aggregate, and filter rows.
  - Clean and drop missing values.
- **100% Local Privacy:** Uses FastAPI, React, and Ollama to ensure your data is entirely processed on your own hardware.

## 🛠️ Technology Stack

**Frontend:**
- React + Vite
- TailwindCSS for styling
- Lucide React (Icons)
- Plotly (via CDN) for high-performance chart rendering

**Backend:**
- Python 3 + FastAPI
- Pandas for data manipulation engine
- Uvicorn (ASGI server)

**AI / Orchestration:**
- Ollama (running `llama3:8b`)
- Custom Agent Orchestrator with ReAct (Reason + Act) tool-calling loops

---

## 🚀 Getting Started

### Prerequisites

1. **Python 3.9+** installed.
2. **Node.js 18+** installed.
3. **Ollama** installed and running on your machine.
   - Run `ollama pull llama3:8b` to download the required model.

### 1. Setup the Backend (FastAPI)

Open a terminal and navigate to the backend directory:

```bash
cd backend
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn main:app --reload
```
The backend API will run on `http://localhost:8000`.

### 2. Setup the Frontend (React)

Open a second terminal and navigate to the frontend directory:

```bash
cd frontend

# Install dependencies
npm install

# Start the Vite development server
npm run dev
```
The frontend UI will run on `http://localhost:5173` (or the port Vite specifies).

---

## 💡 Usage Guide

1. Open the frontend URL in your browser.
2. Use the sidebar to upload a CSV file.
3. Wait a moment for the dataset to be ingested and its schema analyzed.
4. Start chatting! Try queries like:
   - *"What are the columns and missing values in this dataset?"*
   - *"Give me the descriptive statistics for the Cost column."*
   - *"Clean the dataset by dropping missing values."*
   - *"Generate a bar chart showing Date on the X axis and Cost on the Y axis."*
   - *"Filter the data where Name is 'Aravind' and generate a line chart."*
5. Click the **"Model Thinking & Tools"** dropdown above the AI's responses to peek into its ReAct reasoning loop and see exactly what tools and Pandas queries it is executing behind the scenes.

## 🏗️ Architecture Notes

Since open-weight models like Llama 3 8B don't have perfect native JSON "Function Calling" capabilities like OpenAI's API, this project uses a **Custom Orchestration Loop**. 

The LLM is prompted via Few-Shot ReAct Prompting to output raw JSON blocks. The FastAPI backend intercepts these blocks, executes the corresponding Python Pandas logic, injects the result back into the prompt context, and allows the LLM to summarize the final result for the user.
