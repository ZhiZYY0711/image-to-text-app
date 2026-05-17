import asyncio
import unittest


class StartupTests(unittest.TestCase):
    def test_app_imports(self):
        import main

        self.assertEqual(main.app.title, "Image to Text API")

    def test_qwen_base_url_normalizes_trailing_slash(self):
        import main

        self.assertEqual(
            main.normalize_qwen_base_url("https://dashscope.aliyuncs.com/compatible-mode/v1/"),
            "https://dashscope.aliyuncs.com/compatible-mode/v1",
        )

    def test_qwen_model_uses_qwen_env_name(self):
        import main

        self.assertEqual(
            main.get_qwen_model({"QWEN_MODEL": "qwen3-vl-plus"}),
            "qwen3-vl-plus",
        )

    def test_build_qwen_payload_uses_image_data_uri(self):
        import main

        payload = main.build_qwen_payload(
            image_base64="iVBORw0KGgo=",
            mime_type="image/png",
        )

        self.assertEqual(payload["model"], "qwen3-vl-plus")
        self.assertEqual(
            payload["messages"][0]["content"][1]["image_url"]["url"],
            "data:image/png;base64,iVBORw0KGgo=",
        )
        self.assertIn("中文", payload["messages"][0]["content"][0]["text"])

    def test_build_qwen_payload_can_enable_streaming(self):
        import main

        payload = main.build_qwen_payload(
            image_base64="iVBORw0KGgo=",
            mime_type="image/png",
            stream=True,
        )

        self.assertTrue(payload["stream"])
        self.assertEqual(payload["stream_options"], {"include_usage": True})

    def test_extract_qwen_response_text(self):
        import main

        response_json = {
            "choices": [
                {
                    "message": {
                        "content": "识别结果",
                    }
                }
            ]
        }

        self.assertEqual(main.extract_qwen_response_text(response_json), "识别结果")

    def test_extract_qwen_stream_delta(self):
        import main

        line = 'data: {"choices":[{"delta":{"content":"片段"}}]}'

        self.assertEqual(main.extract_qwen_stream_delta(line), "片段")


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self.payload


class FakeAsyncClient:
    def __init__(self, *args, **kwargs):
        self.requests = []

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, traceback):
        return None

    async def post(self, url, headers, json):
        self.requests.append((url, headers, json))
        return FakeResponse(
            {
                "choices": [
                    {
                        "message": {
                            "content": "图片里有文字",
                        }
                    }
                ]
            }
        )


class AnalyzeImageTests(unittest.TestCase):
    def test_analyze_image_calls_qwen_vision(self):
        import main

        original_client = main.QWEN_HTTP_CLIENT
        original_api_key = main.DASHSCOPE_API_KEY
        main.QWEN_HTTP_CLIENT = FakeAsyncClient
        main.DASHSCOPE_API_KEY = "test-key"
        self.addCleanup(setattr, main, "QWEN_HTTP_CLIENT", original_client)
        self.addCleanup(setattr, main, "DASHSCOPE_API_KEY", original_api_key)

        response = asyncio.run(main.analyze_image(
            main.AnalyzeRequest(
                image="iVBORw0KGgo=",
                mime_type="image/png",
            )
        ))

        self.assertTrue(response.success)
        self.assertEqual(response.description, "图片里有文字")


if __name__ == "__main__":
    unittest.main()
