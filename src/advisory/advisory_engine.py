from datetime import datetime


def build_text_advisory(rag_result, weather=None):
    """
    Build the final farmer-facing advisory from the NLP/RAG result.

    Parameters
    ----------
    rag_result : dict
        Result returned by get_farmer_advisory().

    weather : dict, optional
        Weather information returned by the weather API.

    Returns
    -------
    dict
        Final structured advisory response.
    """

    response = {
        "type": "text",
        "query": rag_result.get("query"),
        "intent": rag_result.get("intent"),
        "confidence": rag_result.get("confidence"),
        "advisory": rag_result.get("advisory"),
        "source_question": rag_result.get("source_question"),
        "source_distance": rag_result.get("source_distance"),
        "weather": weather,
        "timestamp": datetime.now().isoformat(
            timespec="seconds"
        )
    }

    return response


def build_disease_advisory(
    disease,
    confidence,
    advisory=None,
    weather=None
):
    """
    Build the final response for a disease-detection result.

    This function is ready for Member 2's disease model.
    """

    if advisory is None:
        advisory = (
            "Disease prediction completed. "
            "Please consult an agricultural expert "
            "for treatment recommendations."
        )

    return {
        "type": "disease",
        "disease": disease,
        "confidence": confidence,
        "advisory": advisory,
        "weather": weather,
        "timestamp": datetime.now().isoformat(
            timespec="seconds"
        )
    }


def build_out_of_scope_response(query):
    """
    Response for queries outside the agricultural scope.
    """

    return {
        "type": "out_of_scope",
        "query": query,
        "intent": "Out of Scope",
        "confidence": 0.0,
        "advisory": (
            "This query does not appear to be within "
            "the agricultural advisory scope."
        ),
        "timestamp": datetime.now().isoformat(
            timespec="seconds"
        )
    }