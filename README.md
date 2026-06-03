# AdShield AI

AdShield AI is a working AI compliance audit prototype that demonstrates how unstructured policy documents and video content can be converted into an automated review workflow using RAG, LangGraph, GPT, exception handling, human review routing, and a knowledge graph layer.

## Features

- Upload and ingest unstructured PDF compliance documents
- Extract text from FTC influencer disclosure rules and YouTube ad specification PDFs
- Build a searchable local knowledge base
- Audit campaign details or YouTube video links
- Retrieve policy evidence using semantic search
- Run a LangGraph multi-agent workflow
- Use GPT-4.1-mini for compliance reasoning
- Detect exceptions and route risky cases to human review
- Update a simple company knowledge graph
- FastAPI backend with Swagger documentation
- React frontend dashboard

## Architecture

```text
Policy PDFs / YouTube URL
        ↓
Text + Metadata Extraction
        ↓
Knowledge Base Retrieval
        ↓
LangGraph Orchestrator
        ↓
Compliance Audit Agent
        ↓
Exception Handler
        ↓
Human Review Router
        ↓
Knowledge Graph Update

## Tech Stack

Python
FastAPI
LangGraph
LangChain
OpenAI GPT-4.1-mini
PyMuPDF
scikit-learn TF-IDF retrieval
yt-dlp
youtube-transcript-api
React
Vite


## Run Backend

cd backend
python -m venv venv
source venv/Scripts/activate
pip install -r requirements.txt
python run.py

open: http://127.0.0.1:8000/docs

## Run Frontend
cd frontend
npm install
npm run dev

OPEN: 
http://localhost:5173

