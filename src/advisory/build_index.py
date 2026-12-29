from pathlib import Path

import pandas as pd

from sentence_transformers import SentenceTransformer

from src.advisory.indexing import create_faiss_index


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "agriculture_qa_clean.csv"
INDEX_PATH = PROJECT_ROOT / "data" / "processed" / "faiss_index.bin"


def build_index():
    print("Loading agricultural knowledge base...")

    rag_df = pd.read_csv(
        DATA_PATH,
        encoding="utf-8-sig"
    )

    rag_df = rag_df.dropna(
        subset=["question", "answer"]
    ).copy()

    rag_df["question"] = rag_df["question"].astype(str)
    rag_df["answer"] = rag_df["answer"].astype(str)

    rag_df = rag_df.drop_duplicates(
        subset=["question"]
    ).reset_index(drop=True)

    print("Questions:", len(rag_df))

    print("Loading embedding model...")

    embedding_model = SentenceTransformer(
        "all-MiniLM-L6-v2"
    )

    print("Generating embeddings and saving the FAISS index...")

    index = create_faiss_index(
        rag_df["question"].tolist(),
        embedding_model,
        INDEX_PATH
    )

    print("\nFAISS index saved successfully.")
    print("Path:", INDEX_PATH)
    print("Vectors:", index.ntotal)
    print("Dimension:", index.d)


if __name__ == "__main__":
    build_index()