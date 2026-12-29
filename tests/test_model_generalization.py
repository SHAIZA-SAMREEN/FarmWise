import unittest
from unittest.mock import patch

import src.advisory.rag_pipeline as rag_pipeline
import src.nlp.predict_intent as intent_module


class IntentAwareRetrievalTests(unittest.TestCase):
    def setUp(self):
        self.relevant_result = {
            "question": "What causes dark spots on mango leaves?",
            "answer": "Check leaves for signs of grey blight.",
            "similarity": 0.344,
            "distance": 0.656,
        }

    def test_low_relevance_unknown_query_is_out_of_scope(self):
        with (
            patch.object(
                intent_module,
                "predict_intent",
                return_value=("Government Schemes & Finance", 0.471),
            ),
            patch.object(
                rag_pipeline,
                "retrieve_documents",
                return_value=[],
            ),
        ):
            intent, confidence, results = rag_pipeline.intent_aware_retrieve(
                "Can you help me plan a birthday party?"
            )

        self.assertEqual(intent, "Out of Scope")
        self.assertEqual(confidence, 0.471)
        self.assertEqual(results, [])

    def test_relevant_unseen_query_uses_knowledge_base_match(self):
        with (
            patch.object(
                intent_module,
                "predict_intent",
                return_value=("Other / Out-of-Scope", 0.29),
            ),
            patch.object(
                rag_pipeline,
                "retrieve_documents",
                return_value=[self.relevant_result],
            ),
        ):
            intent, _, results = rag_pipeline.intent_aware_retrieve(
                "My mango leaves are turning black."
            )

        self.assertEqual(intent, "Agricultural Query")
        self.assertEqual(results, [self.relevant_result])

    def test_known_intent_is_not_rejected_for_lower_similarity(self):
        weaker_result = {**self.relevant_result, "similarity": 0.34}
        with (
            patch.object(
                intent_module,
                "predict_intent",
                return_value=("Pest Management", 0.48),
            ),
            patch.object(
                rag_pipeline,
                "retrieve_documents",
                return_value=[weaker_result],
            ),
        ):
            intent, _, results = rag_pipeline.intent_aware_retrieve(
                "How do I stop aphids on tomatoes?"
            )

        self.assertEqual(intent, "Pest Management")
        self.assertEqual(results, [weaker_result])

    def test_unseen_word_forms_retrieve_the_relevant_crop_answer(self):
        hits = rag_pipeline.retrieve_documents(
            "How can I stop aphids attacking my tomato plants?",
            top_k=1,
        )

        self.assertTrue(hits)
        self.assertIn("tomato plant", hits[0]["question"].casefold())
        self.assertGreaterEqual(
            hits[0]["similarity"],
            rag_pipeline.MIN_AGRICULTURAL_RETRIEVAL_SIMILARITY,
        )

    def test_unrelated_query_does_not_retrieve_a_false_match(self):
        hits = rag_pipeline.retrieve_documents(
            "Can you help me plan a birthday party?",
            top_k=1,
        )

        self.assertEqual(hits, [])


if __name__ == "__main__":
    unittest.main()
