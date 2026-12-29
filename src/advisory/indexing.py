from pathlib import Path
from typing import Any, Sequence

import faiss


def create_faiss_index(
    questions: Sequence[str],
    embedding_model: Any,
    index_path: Path
) -> Any:
    if not questions:
        raise ValueError(
            "Cannot build a FAISS index from an empty knowledge base."
        )

    embeddings = embedding_model.encode(
        list(questions),
        batch_size=32,
        show_progress_bar=True,
        convert_to_numpy=True
    ).astype("float32")

    if embeddings.ndim != 2 or embeddings.shape[0] != len(questions):
        raise ValueError(
            "The embedding model returned an invalid number or shape "
            "of vectors for the knowledge base."
        )

    index = faiss.IndexFlatL2(embeddings.shape[1])
    index.add(embeddings)

    index_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    faiss.write_index(
        index,
        str(index_path)
    )

    return index
