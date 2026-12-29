import base64
import json
import os
import unittest
from unittest.mock import patch

from src.advisory import gemini_advisor
from src.api import main as api_main


class GeminiAdvisorTests(unittest.TestCase):
    def setUp(self):
        self.response_data = {
            "output_text": json.dumps(
                {
                    "plant_identification": "Hibiscus",
                    "condition": "Uncertain from this photo",
                    "visual_signs": ["Dark leaf spots"],
                    "treatment_steps": ["Remove fallen infected leaves."],
                    "chemical_guidance": (
                        "No pesticide recommendation until the cause is confirmed."
                    ),
                    "precautions": [
                        "Avoid applying pesticides without local expert guidance."
                    ],
                    "confidence": "Low",
                    "when_to_seek_help": (
                        "Contact a local extension officer if the spots spread."
                    ),
                    "limitations": "A photo cannot confirm the cause.",
                }
            )
        }

    def test_leaf_image_is_sent_to_gemini_and_structured_result_returned(self):
        response = unittest.mock.Mock(ok=True)
        response.json.return_value = self.response_data

        with (
            patch.dict(
                os.environ,
                {"GEMINI_API_KEY": "test-key"},
                clear=True,
            ),
            patch.object(
                gemini_advisor.requests,
                "post",
                return_value=response,
            ) as post,
        ):
            result = gemini_advisor.generate_leaf_analysis(
                b"example image bytes",
                "image/jpeg",
                "The plant is in my garden.",
            )

        request = post.call_args.kwargs["json"]
        image_part = request["input"][1]
        self.assertEqual(image_part["type"], "image")
        self.assertEqual(image_part["mime_type"], "image/jpeg")
        self.assertEqual(
            image_part["data"],
            base64.b64encode(b"example image bytes").decode("ascii"),
        )
        self.assertEqual(result["plant_identification"], "Hibiscus")
        self.assertEqual(result["confidence"], "Low")
        self.assertIn("No pesticide recommendation", result["chemical_guidance"])
        self.assertIn(
            "advise not to spray until the cause is confirmed",
            request["input"][0]["text"],
        )
        self.assertEqual(
            post.call_args.kwargs["headers"],
            {"x-goog-api-key": "test-key"},
        )
        self.assertEqual(
            post.call_args.args[0],
            "https://generativelanguage.googleapis.com/v1beta/interactions",
        )
        self.assertEqual(request["model"], "gemini-3.8-flash")
        self.assertEqual(request["response_format"]["mime_type"], "application/json")
        self.assertFalse(request["store"])

    def test_text_response_is_generated_without_dataset_lookup(self):
        response = unittest.mock.Mock(ok=True)
        response.json.return_value = {
            "output_text": json.dumps(
                {
                    "intent": "Planting",
                    "summary": "Plant after frost risk passes.",
                    "recommendations": ["Use well-drained soil."],
                    "precautions": [],
                    "follow_up_questions": [],
                    "limitations": "",
                }
            )
        }

        with (
            patch.dict(
                os.environ,
                {"GEMINI_API_KEY": "test-key"},
                clear=True,
            ),
            patch.object(
                gemini_advisor.requests,
                "post",
                return_value=response,
            ) as post,
        ):
            result = gemini_advisor.generate_text_advisory(
                "When should I plant hibiscus?"
            )

        prompt = post.call_args.kwargs["json"]["input"][0]["text"]
        self.assertIn("When should I plant hibiscus?", prompt)
        self.assertIn("do not look up, cite, or imitate", prompt)
        self.assertIn("Plant after frost risk passes.", result["summary"])
        self.assertTrue(
            post.call_args.args[0].endswith("/v1beta/interactions")
        )
        self.assertEqual(
            post.call_args.kwargs["json"]["response_format"]["schema"]["type"],
            "object",
        )

    def test_text_advisory_uses_fallback_model_on_primary_overload(self):
        overloaded = unittest.mock.Mock(ok=False, status_code=503)
        response = unittest.mock.Mock(ok=True, status_code=200)
        response.json.return_value = {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {
                                "text": json.dumps(
                                    {
                                        "intent": "Planting",
                                        "summary": "Plant in well-drained soil.",
                                        "recommendations": [],
                                        "precautions": [],
                                        "follow_up_questions": [],
                                        "limitations": "",
                                    }
                                )
                            }
                        ]
                    }
                }
            ]
        }

        with (
            patch.dict(
                os.environ,
                {"GEMINI_API_KEY": "test-key"},
                clear=True,
            ),
            patch.object(
                gemini_advisor.requests,
                "post",
                side_effect=[overloaded, response],
            ) as post,
        ):
            result = gemini_advisor.generate_text_advisory(
                "How do I plant hibiscus?"
            )

        self.assertEqual(result["summary"], "Plant in well-drained soil.")
        self.assertEqual(post.call_count, 2)
        self.assertEqual(
            post.call_args_list[1].kwargs["json"]["model"],
            "gemini-3.5-flash-lite",
        )

    def test_persistent_gemini_overload_returns_fallback_guidance(self):
        overloaded = unittest.mock.Mock(
            ok=False,
            status_code=503,
            text="Service unavailable",
        )
        with (
            patch.dict(
                os.environ,
                {"GEMINI_API_KEY": "test-key"},
                clear=True,
            ),
            patch.object(
                gemini_advisor.requests,
                "post",
                side_effect=[overloaded, overloaded],
            ) as post,
        ):
            with self.assertRaisesRegex(
                RuntimeError,
                "temporarily unavailable on the primary and fallback models",
            ):
                gemini_advisor.generate_text_advisory(
                    "How do I plant hibiscus?"
                )

        self.assertEqual(post.call_count, 2)

    def test_rate_limited_primary_uses_fallback_model(self):
        rate_limited = unittest.mock.Mock(ok=False, status_code=429)
        response = unittest.mock.Mock(ok=True, status_code=200)
        response.json.return_value = {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {
                                "text": json.dumps(
                                    {
                                        "intent": "Planting",
                                        "summary": "Plant in warm weather.",
                                        "recommendations": [],
                                        "precautions": [],
                                        "follow_up_questions": [],
                                        "limitations": "",
                                    }
                                )
                            }
                        ]
                    }
                }
            ]
        }
        with (
            patch.dict(
                os.environ,
                {"GEMINI_API_KEY": "test-key"},
                clear=True,
            ),
            patch.object(
                gemini_advisor.requests,
                "post",
                side_effect=[rate_limited, response],
            ) as post,
        ):
            result = gemini_advisor.generate_text_advisory(
                "How do I plant hibiscus?"
            )

        self.assertEqual(result["summary"], "Plant in warm weather.")
        self.assertEqual(post.call_count, 2)
        self.assertEqual(
            post.call_args_list[1].kwargs["json"]["model"],
            "gemini-3.5-flash-lite",
        )

    def test_primary_timeout_uses_fallback_model(self):
        response = unittest.mock.Mock(ok=True, status_code=200)
        response.json.return_value = {
            "output_text": json.dumps(
                {
                    "intent": "Crop care",
                    "summary": "Inspect both sides of the leaves.",
                    "recommendations": [],
                    "precautions": [],
                    "follow_up_questions": [],
                    "limitations": "",
                }
            )
        }

        with (
            patch.dict(
                os.environ,
                {"GEMINI_API_KEY": "test-key"},
                clear=True,
            ),
            patch.object(
                gemini_advisor.requests,
                "post",
                side_effect=[gemini_advisor.requests.Timeout("slow"), response],
            ) as post,
        ):
            result = gemini_advisor.generate_text_advisory(
                "How can I check for pests?"
            )

        self.assertEqual(result["summary"], "Inspect both sides of the leaves.")
        self.assertEqual(post.call_count, 2)
        self.assertEqual(
            post.call_args_list[1].kwargs["json"]["model"],
            "gemini-3.5-flash-lite",
        )

    def test_connection_failure_gives_network_troubleshooting(self):
        with (
            patch.dict(
                os.environ,
                {"GEMINI_API_KEY": "test-key"},
                clear=True,
            ),
            patch.object(
                gemini_advisor.requests,
                "post",
                side_effect=gemini_advisor.requests.ConnectionError("offline"),
            ) as post,
        ):
            with self.assertRaisesRegex(
                RuntimeError,
                "internet access, VPN, firewall, or proxy settings",
            ):
                gemini_advisor.generate_text_advisory(
                    "How do I plant hibiscus?"
                )

        post.assert_called_once()

    def test_missing_api_key_fails_explicitly(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "GEMINI_API_KEY"):
                gemini_advisor.generate_text_advisory("How do I plant hibiscus?")

    def test_empty_image_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "image is empty"):
            gemini_advisor.generate_leaf_analysis(b"", "image/jpeg")

    def test_api_advisory_returns_generated_guidance(self):
        generated = {
            "intent": "Crop care",
            "summary": "Check the soil before watering.",
            "recommendations": ["Water when the topsoil is dry."],
            "precautions": [],
            "follow_up_questions": [],
            "limitations": "",
        }

        with (
            patch(
                "src.advisory.gemini_advisor.generate_text_advisory",
                return_value=generated,
            ),
            patch.object(api_main, "save_advisory") as save_advisory,
        ):
            result = api_main.advisory(
                api_main.AdvisoryRequest(
                    query="How often should I water my hibiscus?"
                )
            )

        self.assertEqual(result["summary"], generated["summary"])
        self.assertIsNone(result["source_question"])
        self.assertIn("Water when the topsoil is dry.", result["advisory"])
        save_advisory.assert_called_once()


if __name__ == "__main__":
    unittest.main()
