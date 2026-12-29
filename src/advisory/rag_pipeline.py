from pathlib import Path
import csv
import re
import hashlib

import numpy as np
import faiss
from sklearn.feature_extraction.text import (
    ENGLISH_STOP_WORDS,
    TfidfVectorizer,
)
from sklearn.metrics.pairwise import cosine_similarity

from src.advisory.indexing import create_faiss_index


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = PROJECT_ROOT / "data" / "processed" / "agriculture_qa_clean.csv"
INDEX_PATH = PROJECT_ROOT / "data" / "processed" / "faiss_index.bin"


# ============================================================
# LIGHTWEIGHT EMBEDDING MODEL
# Avoids sentence-transformers / sklearn.metrics
# ============================================================

class LightweightEmbeddingModel:

    def __init__(self, dimension=384):
        self.dimension = dimension

    def get_embedding_dimension(self):
        return self.dimension

    def encode(
        self,
        texts,
        batch_size=32,
        show_progress_bar=False,
        convert_to_numpy=True
    ):
        vectors = []

        for text in texts:
            vector = np.zeros(self.dimension, dtype=np.float32)

            words = re.findall(
                r"[a-zA-Z0-9]+",
                str(text).lower()
            )

            for word in words:
                digest = hashlib.md5(
                    word.encode("utf-8")
                ).hexdigest()

                index = int(digest, 16) % self.dimension
                vector[index] += 1.0

            norm = np.linalg.norm(vector)

            if norm > 0:
                vector /= norm

            vectors.append(vector)

        return np.array(vectors, dtype=np.float32)


# ============================================================
# TEXT QUALITY
# ============================================================

def is_corrupted_text(text):

    if not isinstance(text, str):
        return True

    suspicious_patterns = [
        "Ã Â¤",
        "Ã Â¥",
        "Ã¢",
        "Ã‚",
        "Ãƒ",
        "Ã¯Â¿",
        "ï¿½",
        "Â¤",
        "Â",
    ]

    suspicious_count = sum(
        text.count(pattern)
        for pattern in suspicious_patterns
    )

    if "ï¿½" in text:
        return True

    return suspicious_count >= 2


def clean_text(text):

    if not isinstance(text, str):
        return ""

    text = text.strip()

    if is_corrupted_text(text):
        return ""

    return text


# ============================================================
# LOAD KNOWLEDGE BASE
# ============================================================

if not DATA_PATH.exists():
    raise FileNotFoundError(
        f"Knowledge base not found:\n{DATA_PATH}"
    )


rag_rows = []
seen_questions = set()

with open(
    DATA_PATH,
    "r",
    encoding="utf-8-sig",
    newline=""
) as f:

    reader = csv.DictReader(f)

    for row in reader:

        question = row.get("question")
        answer = row.get("answer")

        if question is None or answer is None:
            continue

        question = str(question).strip()
        answer = str(answer).strip()

        if not question or not answer:
            continue

        if question in seen_questions:
            continue

        seen_questions.add(question)

        rag_rows.append({
            "question": question,
            "answer": answer
        })


print(
    f"Knowledge base loaded: {len(rag_rows)} records"
)


# ============================================================
# EMBEDDING MODEL
# ============================================================

print("Loading lightweight embedding model...")

embedding_model = LightweightEmbeddingModel(
    dimension=384
)


# ============================================================
# LOAD / BUILD FAISS INDEX
# ============================================================

if INDEX_PATH.exists():

    index = faiss.read_index(
        str(INDEX_PATH)
    )

    expected_dimension = (
        embedding_model.get_embedding_dimension()
    )

    if (
        index.ntotal != len(rag_rows)
        or index.d != expected_dimension
    ):

        print("Rebuilding FAISS index...")

        index = create_faiss_index(
            [row["question"] for row in rag_rows],
            embedding_model,
            INDEX_PATH
        )

else:

    print("FAISS index not found. Building index...")

    index = create_faiss_index(
        [row["question"] for row in rag_rows],
        embedding_model,
        INDEX_PATH
    )


print(
    f"FAISS index loaded: {index.ntotal} vectors"
)


# ============================================================
# RETRIEVAL
# ============================================================

def normalize_query_text(text):
    words = re.findall(r"[a-z0-9]+", str(text).lower())
    normalized_words = []

    for word in words:
        if len(word) > 5 and word.endswith("ing"):
            word = word[:-3]
            if word == "stor":
                word = "store"
        elif len(word) > 4 and word.endswith("ies"):
            word = word[:-3] + "y"
        elif len(word) > 5 and word.endswith("ves"):
            word = word[:-3] + "f"
        elif len(word) > 6 and word.endswith("oes"):
            word = word[:-2]
        elif len(word) > 4 and word.endswith("ed"):
            word = word[:-2]
        elif len(word) > 4 and word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]
        normalized_words.append(word)

    return " ".join(normalized_words)


question_texts = [
    normalize_query_text(row["question"])
    for row in rag_rows
]

if question_texts:
    tfidf_vectorizer = TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        strip_accents="unicode",
        stop_words=list(
            ENGLISH_STOP_WORDS.union({"help", "plan", "tell"})
        )
    )
    tfidf_matrix = tfidf_vectorizer.fit_transform(
        question_texts
    )
else:
    tfidf_vectorizer = None
    tfidf_matrix = None


def retrieve_documents(query, top_k=20):

    if top_k <= 0:
        raise ValueError(
            "top_k must be greater than zero."
        )

    if not query or not str(query).strip():
        return []

    normalized_query = normalize_query_text(query)

    if not normalized_query or tfidf_matrix is None:
        return []

    query_vector = tfidf_vectorizer.transform(
        [normalized_query]
    )

    similarities = cosine_similarity(
        query_vector,
        tfidf_matrix
    ).ravel()

    ranked_indices = similarities.argsort()[::-1]
    results = []

    for rank_idx in ranked_indices[:top_k]:
        similarity = float(similarities[int(rank_idx)])

        if similarity <= 0:
            continue

        row = rag_rows[int(rank_idx)].copy()
        row["distance"] = float(1.0 - similarity)
        row["similarity"] = similarity
        results.append(row)

    return results


# ============================================================
# INTENT-AWARE RETRIEVAL
# ============================================================

MIN_AGRICULTURAL_RETRIEVAL_SIMILARITY = 0.33


def intent_aware_retrieve(
    query,
    top_k=10,
    candidate_k=30
):
    from src.nlp.predict_intent import predict_intent

    intent, confidence = predict_intent(query)

    candidates = retrieve_documents(
        query,
        top_k=candidate_k
    )

    candidates = candidates[:top_k]

    best_similarity = max(
        (
            float(candidate.get("similarity", 0.0))
            for candidate in candidates
        ),
        default=0.0,
    )

    if best_similarity < MIN_AGRICULTURAL_RETRIEVAL_SIMILARITY:
        return "Out of Scope", confidence, []

    if intent == "Other / Out-of-Scope":
        intent = "Agricultural Query"

    return (
        intent,
        confidence,
        candidates
    )


# ============================================================
# FARMER ADVISORY
# ============================================================

def get_farmer_advisory(
    query,
    top_k=10
):

    if not query or not str(query).strip():

        return {
            "query": query,
            "intent": "Invalid Query",
            "confidence": 0.0,
            "advisory": (
                "Please enter a valid agricultural query."
            ),
            "source_question": None,
            "source_distance": None
        }

    query = str(query).strip()

    intent, confidence, results = (
        intent_aware_retrieve(
            query,
            top_k=top_k,
            candidate_k=30
        )
    )

    selected_source = None

    for row in results:

        answer = clean_text(
            row.get("answer")
        )

        question = clean_text(
            row.get("question")
        )

        if not answer:
            continue

        if not question:
            question = "Agricultural knowledge source"

        selected_source = {
            "answer": answer,
            "question": question,
            "distance": float(row["distance"])
        }

        break

    if selected_source is None:

        if intent == "Out of Scope":
            advisory = (
                "This query appears to be outside the agricultural "
                "topics supported by this system."
            )
        else:
            advisory = (
                "No readable agricultural information "
                "was found. Please try rephrasing "
                "your question."
            )

        return {
            "query": query,
            "intent": intent,
            "confidence": confidence,
            "advisory": advisory,
            "source_question": None,
            "source_distance": None
        }

    return {
        "query": query,
        "intent": intent,
        "confidence": confidence,
        "advisory": selected_source["answer"],
        "source_question": selected_source["question"],
        "source_distance": selected_source["distance"]
    }


# ============================================================
# DISEASE ADVISORY
# ============================================================

def get_disease_advisory(
    disease_name,
    top_k=5
):

    if not disease_name or not str(disease_name).strip():

        return {
            "advisory": (
                "No disease information was identified."
            ),
            "source_question": None,
            "source_distance": None
        }

    disease_name = str(
        disease_name
    ).strip()

    query = (
        f"What are the symptoms and management "
        f"of {disease_name}?"
    )

    results = retrieve_documents(
        query,
        top_k=top_k
    )

    for row in results:

        answer = clean_text(
            row.get("answer")
        )

        question = clean_text(
            row.get("question")
        )

        if not answer:
            continue

        if not question:
            question = "Agricultural knowledge source"

        return {
            "advisory": answer,
            "source_question": question,
            "source_distance": float(
                row["distance"]
            )
        }

    return {
        "advisory": (
            "No relevant agricultural advisory "
            "was found for this disease."
        ),
        "source_question": None,
        "source_distance": None
    }