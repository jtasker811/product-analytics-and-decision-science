import io
import json
import unittest
from unittest.mock import patch
import finora_hypotheses as analyst


class AnalystTests(unittest.TestCase):
    @patch.object(analyst, '_remaining', 1)
    @patch.object(analyst, 'urlopen')
    def test_generation(self, post):
        def reply(value):
            return io.BytesIO(json.dumps({"status":"completed","output":[
                {"content":[{"type":"output_text","text":value}]}]}).encode())
        post.return_value = reply("Partner onboarding may have changed.")
        args = ('test', 'Partner 18.18%', analyst.QUESTIONS[0])
        self.assertIn("Partner", analyst.generate(*args))
        payload = json.loads(post.call_args.args[0].data)
        self.assertFalse(payload['store'])
        self.assertIn(args[1], payload['input'])
        with self.assertRaises(ValueError):
            analyst.generate(*args)
        post.assert_called_once()
        analyst._remaining = 1
        post.return_value = reply("It rose to 99%.")
        with self.assertRaises(ValueError):
            analyst.generate(*args)

    @patch.object(analyst, 'urlopen')
    def test_no_request(self, post):
        for key, question in [('', analyst.QUESTIONS[0]), ('test','arbitrary input')]:
            with self.assertRaises(ValueError):
                analyst.generate(key, '{}', question)
        post.assert_not_called()

    @patch.object(analyst, '_remaining', 1)
    @patch.object(analyst, 'urlopen')
    def test_private_error_is_never_displayed(self, post):
        post.side_effect = analyst.HTTPError("url", 401, "secret", {}, io.BytesIO(b"secret"))
        with self.assertRaises(analyst.AnalysisError) as caught:
            analyst.generate("test", "{}", analyst.QUESTIONS[0])
        self.assertEqual(str(caught.exception), "API authentication failed. (HTTP 401)")
