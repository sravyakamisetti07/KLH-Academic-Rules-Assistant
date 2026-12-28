# KLH Academic Rules Assistant

An AI-powered academic regulations assistant that helps KLH students quickly understand academic rules and regulations through natural-language questions.

## About the Project

Understanding university academic regulations can be difficult because important information is spread across lengthy documents. Students may find it time-consuming to search for rules related to attendance, examinations, grading, CGPA, course promotion, and graduation requirements.

The **KLH Academic Rules Assistant** solves this problem by allowing students to ask questions in simple language and receive relevant answers based on the official KLH academic regulations document.

## Features

- **Natural Language Queries:** Ask academic-related questions in everyday language.
- **AI-Powered Answers:** Uses Google Gemini to generate understandable responses.
- **Retrieval-Augmented Generation (RAG):** Retrieves relevant information from the academic regulations before generating answers.
- **Document-Based Responses:** Uses the official KLH academic regulations PDF as its knowledge source.
- **Page References:** Provides page references to help students locate the original information.
- **Interactive Interface:** Simple chat-based interface for asking questions and viewing answers.

## Technologies Used

| Component | Technology |
|---|---|
| Frontend | React.js, Vite |
| Backend | Python, FastAPI |
| AI Model | Google Gemini |
| Embeddings | Gemini Embedding API |
| Vector Database | ChromaDB |
| PDF Processing | PyMuPDF |
| Environment Management | Python dotenv |

## How It Works

1. **Document Processing:** The academic regulations PDF is extracted using PyMuPDF.
2. **Text Chunking:** Extracted text is divided into smaller, overlapping chunks while retaining page information.
3. **Embedding Generation:** Gemini generates vector embeddings for the document chunks.
4. **Vector Storage:** The embeddings and corresponding text are stored in ChromaDB.
5. **Question Processing:** When a student asks a question, the system generates a query embedding.
6. **Context Retrieval:** ChromaDB retrieves the most relevant document sections.
7. **Answer Generation:** Gemini uses the retrieved context to generate an answer with relevant page references.

## Project Structure

```text
KLH-Academic-Rules-Assistant/
│
├── backend/
│   ├── main.py
│   ├── ingest.py
│   ├── rag.py
│   ├── requirements.txt
│   ├── KLH_Document.pdf
│   └── .env.example
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── ...
│
├── .gitignore
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3.10 or later
- Node.js and npm
- Google Gemini API key

### 1. Clone the Repository

```bash
git clone https://github.com/sravyakamisetti07/KLH-Academic-Rules-Assistant.git
cd KLH-Academic-Rules-Assistant
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create and activate a virtual environment:

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file inside the `backend` directory.

Add the following configuration:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_supported_gemini_model
RAG_TOP_K=12
RAG_MAX_DISTANCE=1.5
```

Replace the placeholder with your own Gemini API key and the model configured by the project.

**Important:** Never upload your actual `.env` file or API key to GitHub.

### 4. Process the Academic Regulations Document

From the `backend` directory, run:

```bash
python ingest.py
```

This extracts the PDF content, generates embeddings, and stores them in ChromaDB.

### 5. Start the Backend Server

```bash
uvicorn main:app --reload
```

Backend API:

```text
http://localhost:8000
```

FastAPI documentation:

```text
http://localhost:8000/docs
```

### 6. Start the Frontend

Open another terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Open the local URL displayed in the terminal, usually:

```text
http://localhost:5173
```

## Example Questions

Students can ask questions such as:

- What is the minimum attendance percentage required?
- What are the CGPA requirements for graduation?
- What are the rules for changing branches?
- What happens if a student fails a subject?
- What are the eligibility criteria for betterment examinations?
- What are the requirements for First Class with Distinction?

## Future Enhancements

- Expand the knowledge base to support additional academic regulations and documents.
- Add student-specific academic information for personalized responses.
- Introduce multilingual support for English, Telugu, and Hindi.
- Improve retrieval accuracy and answer evaluation.
- Add conversation history and downloadable answers.
- Deploy the application for easy access by students.

## Project Objective

To make academic regulations more accessible, understandable, and easier to navigate by providing students with an AI-powered conversational interface.

---
