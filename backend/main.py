
import os
import re

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google import genai

from rag import retrieve_context

# Load environment variables
load_dotenv()

# Gemini configuration
API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing in .env")

client = genai.Client(api_key=API_KEY)

# FastAPI application
app = FastAPI(
    title="KLH Academic Rules Assistant",
    description="AI-powered assistant for KLH Y25 B.Tech academic regulations"
)

# CORS configuration
ALLOWED_ORIGINS = ["http://localhost:5173"]

FRONTEND_URL = os.getenv("FRONTEND_URL")

if FRONTEND_URL:
    ALLOWED_ORIGINS.append(FRONTEND_URL.rstrip("/"))

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request model
class QuestionRequest(BaseModel):
    question: str


# Citation cleaning
def clean_citations(answer, retrieved_pages):

    retrieved_pages = {
        int(page) for page in retrieved_pages
    }

    cited_pages = set()

    citation_pattern = (
        r"\[\s*Pages?\s+"
        r"(\d+(?:\s*,\s*(?:Pages?\s+)?\d+)*)\s*\]"
    )

    def replace_citation(match):

        numbers = re.findall(r"\d+", match.group(1))

        valid_pages = sorted({
            int(number)
            for number in numbers
            if int(number) in retrieved_pages
        })

        cited_pages.update(valid_pages)

        if not valid_pages:
            return ""

        return " ".join(
            f"[Page {page}]"
            for page in valid_pages
        )

    cleaned_answer = re.sub(
        citation_pattern,
        replace_citation,
        answer,
        flags=re.IGNORECASE
    )

    return cleaned_answer.strip(), sorted(cited_pages)


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "KLH Academic Rules Assistant is running!"
    }


# Health endpoint
@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


# Ask endpoint
@app.post("/ask")
def ask_question(request: QuestionRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:

        # Step 1: Retrieve relevant regulations
        retrieved = retrieve_context(
            question,
            top_k=8
        )

        # Handle missing context
        if not retrieved:
            return {
                "question": question,
                "answer": (
                    "I could not find sufficiently relevant "
                    "information about this question in the "
                    "provided KLH Y25 B.Tech regulations. "
                    "Please try asking in a different way."
                ),
                "source_pages": []
            }

        # Step 2: Prepare context with page references
        context = "\n\n".join(
            f"PDF Page {item['page']}:\n{item['text']}"
            for item in retrieved
        )

        retrieved_pages = {
            int(item["page"])
            for item in retrieved
        }

        # Step 3: Grounded answer prompt
        prompt = f"""
You are the KLH Academic Rules Assistant.

Your task is to answer student questions using ONLY
the official KLH Y25 B.Tech regulations provided below.

STRICT RULES:

1. Use only the information in the provided context.
2. Never invent eligibility conditions, rules, dates,
   percentages, or exceptions.
3. Answer the exact question asked.
4. Explain the relevant rule in simple, student-friendly
   language.
5. Include important conditions and exceptions when relevant.
6. Cite every factual regulation using the exact format
   [Page N], where N is a page number shown in the context.
7. Always use individual citations.
8. Never cite a page that is not included in the context.
9. Do not list every retrieved page as a source.
10. If the context does not contain enough information,
    clearly say that the information was not found.
11. For unrelated questions, explain that the regulations
    do not contain that information.
12. Distinguish between normal eligibility and exceptional
    relaxation.
13. Do not confuse attendance requirements with
    attendance-based marks.

IMPORTANT ATTENDANCE GUIDANCE:

If the question concerns attendance:
- State the normal minimum attendance requirement.
- Explain condonation only when relevant.
- Distinguish attendance slightly below 75% from
  the normal 85% requirement.
- Do not claim that students below 75% automatically
  receive condonation.
- Mention detention if supported by the context.

FORMATTING:

- Use proper Markdown.
- Use **bold** for important percentages and conditions.
- Use bullet points for multiple conditions.
- Keep the answer concise and clear.
- Do not output escaped Markdown characters.

KLH REGULATIONS CONTEXT:

{context}

STUDENT QUESTION:

{question}

ANSWER:
"""

        # Step 4: Generate answer using Gemini
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt
        )

        if not response.text:
            raise ValueError(
                "Gemini returned an empty response."
            )

        # Step 5: Validate citations
        answer, source_pages = clean_citations(
            response.text,
            retrieved_pages
        )

        return {
            "question": question,
            "answer": answer,
            "source_pages": source_pages
        }

    except Exception as e:

        print(
            "Error while answering question:",
            str(e)
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to process your question. Please try again."
        )
