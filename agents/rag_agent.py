from pathlib import Path
from rank_bm25 import BM25Okapi
import re


BASE_DIR = Path(__file__).resolve().parent.parent
FAQ_PATH = BASE_DIR / "data" / "faq.txt"

APPLIANCES = [
    "air conditioner",
    "ac",
    "refrigerator",
    "fridge",
    "washing machine",
    "washer",
    "microwave"
]


def load_faq():
    """Load FAQ and split it into individual sections."""

    if not FAQ_PATH.exists():
        raise FileNotFoundError(f"FAQ file not found: {FAQ_PATH}")

    text = FAQ_PATH.read_text(encoding="utf-8")

    sections = [
        section.strip()
        for section in re.split(r"\n\s*\n", text)
        if section.strip()
    ]

    return sections


def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def find_appliance(text):
    """Identify an appliance mentioned in the question."""

    text = text.lower()

    for appliance in APPLIANCES:
        if appliance in text:
            if appliance == "ac":
                return "air conditioner"
            if appliance == "fridge":
                return "refrigerator"
            if appliance == "washer":
                return "washing machine"
            return appliance

    return None


def rag_agent(question):
    """Retrieve a relevant FAQ answer or hand off to human support."""

    documents = load_faq()

    if not documents:
        return {
            "status": "human_handoff",
            "answer": "No FAQ information is available. Human support is required.",
            "reason": "FAQ database is empty."
        }

    query_tokens = tokenize(question)

    if not query_tokens:
        return {
            "status": "human_handoff",
            "answer": "I could not understand your question. Human support is required.",
            "reason": "Empty or unclear question."
        }

    tokenized_documents = [tokenize(doc) for doc in documents]
    retriever = BM25Okapi(tokenized_documents)

    scores = retriever.get_scores(query_tokens)
    best_index = max(range(len(scores)), key=lambda i: scores[i])

    best_document = documents[best_index]
    best_score = scores[best_index]

    question_appliance = find_appliance(question)
    document_appliance = find_appliance(best_document)

    # Do not return information about a different appliance.
    if question_appliance and question_appliance != document_appliance:
        return {
            "status": "human_handoff",
            "answer": (
                "Sorry, I don't have confirmed information about this. "
                "I will forward your question to human support."
            ),
            "reason": "The requested appliance is not covered by the retrieved FAQ."
        }

    # Reject weak or irrelevant matches.
    if best_score <= 0:
        return {
            "status": "human_handoff",
            "answer": (
                "Sorry, I don't have confirmed information about this. "
                "I will forward your question to human support."
            ),
            "reason": "No relevant FAQ information was found."
        }

    return {
        "status": "answered",
        "answer": best_document,
        "reason": "Answer retrieved from the company FAQ."
    }


if __name__ == "__main__":
    print("\n--- RAG FAQ Agent ---")

    question = input("Customer question: ")

    result = rag_agent(question)

    print("\nResult:")
    print(result)