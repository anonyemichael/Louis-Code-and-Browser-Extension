import unittest
from unittest.mock import patch

import louis


class FreeFirstRoutingTests(unittest.TestCase):
    def test_key_cleanup_removes_optional_bearer_prefix(self):
        self.assertEqual(louis.KeyRing._clean_key("  Bearer test-token  "), "test-token")
        self.assertEqual(louis.KeyRing._clean_key('"test-token"'), "test-token")

    def test_all_automatic_fallback_models_are_free(self):
        for role, models in louis.OPENROUTER_FALLBACK_CHAINS.items():
            with self.subTest(role=role):
                self.assertTrue(models)
                self.assertTrue(all(
                    model.endswith(":free") or model == "openrouter/free"
                    for model in models
                ))

    def test_automatic_openrouter_route_is_tried_first(self):
        with patch.object(louis._openrouter_keys, "keys", ["test-token"]), \
             patch.object(louis, "_send_openrouter", return_value="free response") as send_or, \
             patch.object(louis, "_send_ollama") as send_ollama, \
             patch.object(
                 louis, "_try_with_key_rotation",
                 side_effect=lambda send_fn, key_ring, provider_name, **kwargs:
                     send_fn(api_key="test-token"),
             ):
            answer, provider = louis.send_chat(
                [{"role": "user", "content": "hello"}],
                "openrouter/free",
                "https://openrouter.ai/api/v1",
                role="general",
            )

        self.assertEqual(answer, "free response")
        self.assertIn("OpenRouter Free", provider)
        send_or.assert_called_once()
        send_ollama.assert_not_called()

    def test_manual_openrouter_model_is_not_replaced_by_agent_chain(self):
        with patch.object(louis._openrouter_keys, "keys", ["test-token"]), \
             patch.object(louis, "_send_openrouter", return_value="manual response") as send_or, \
             patch.object(
                 louis, "_try_with_key_rotation",
                 side_effect=lambda send_fn, key_ring, provider_name, **kwargs:
                     send_fn(api_key="test-token"),
             ):
            answer, provider = louis.send_chat(
                [{"role": "user", "content": "hello"}],
                "google/gemma-4-31b-it:free",
                "https://openrouter.ai/api/v1",
                role="general",
            )
        self.assertEqual(answer, "manual response")
        self.assertEqual(send_or.call_args.args[1], "google/gemma-4-31b-it:free")
        self.assertIn("google/gemma-4-31b-it:free", provider)

    def test_failed_free_route_falls_back_to_ollama_endpoint_and_model(self):
        def invoke(send_fn, key_ring, provider_name, **kwargs):
            return send_fn(api_key="test-token")

        with patch.object(louis._openrouter_keys, "keys", ["or-token"]), \
             patch.object(louis._ollama_keys, "keys", ["ollama-token"]), \
             patch.object(louis, "_send_openrouter", side_effect=louis.ProviderError(503, "unavailable")), \
             patch.object(louis, "_send_ollama", return_value="ollama response") as send_ollama, \
             patch.object(louis, "_try_with_key_rotation", side_effect=invoke):
            answer, provider = louis.send_chat(
                [{"role": "user", "content": "hello"}],
                "openrouter/free",
                "https://openrouter.ai/api/v1",
                role="general",
            )
        self.assertEqual(answer, "ollama response")
        self.assertEqual(provider, "qwen3-coder:480b-cloud")
        args = send_ollama.call_args.args
        self.assertEqual(args[1], "qwen3-coder:480b-cloud")
        self.assertEqual(args[2], "https://ollama.com")

    def test_openrouter_request_always_builds_bearer_header(self):
        with patch.object(louis, "post_json", return_value={
            "choices": [{"message": {"content": "ok"}}]
        }) as post:
            answer = louis._send_openrouter(
                [{"role": "user", "content": "hello"}],
                "openrouter/free",
                "Bearer test-token",
                0.2,
            )

        self.assertEqual(answer, "ok")
        headers = post.call_args.args[1]
        self.assertEqual(headers["Authorization"], "Bearer test-token")


if __name__ == "__main__":
    unittest.main()
