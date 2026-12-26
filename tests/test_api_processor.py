import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import requests

import api_processor


class FetchProfileTests(unittest.TestCase):
    @patch("api_processor.requests.get")
    def test_fetches_profile_with_timeout_and_returns_expected_fields(self, get):
        response = Mock()
        response.json.return_value = {
            "login": "octocat",
            "followers": 100,
            "public_repos": 8,
            "private_repos": 2,
        }
        get.return_value = response

        result = api_processor.fetch_profile(" octocat ", timeout=3)

        self.assertEqual(result, {"Username": "octocat", "Followers": 100, "Public Repos": 8})
        get.assert_called_once_with(
            "https://api.github.com/users/octocat",
            headers={"Accept": "application/vnd.github+json"},
            timeout=3,
        )
        response.raise_for_status.assert_called_once_with()

    def test_rejects_invalid_username_and_timeout_before_network_call(self):
        with patch("api_processor.requests.get") as get:
            with self.assertRaises(ValueError):
                api_processor.fetch_profile("bad/name")
            with self.assertRaises(ValueError):
                api_processor.fetch_profile("octocat", timeout=0)
        get.assert_not_called()

    def test_rejects_non_finite_timeouts_before_network_call(self):
        with patch("api_processor.requests.get") as get:
            for timeout in (float("nan"), float("inf"), float("-inf")):
                with self.subTest(timeout=timeout), self.assertRaises(ValueError):
                    api_processor.fetch_profile("octocat", timeout=timeout)
        get.assert_not_called()

    @patch("api_processor.requests.get")
    def test_rejects_an_unexpected_api_response(self, get):
        response = Mock()
        response.json.return_value = {"message": "Not Found"}
        get.return_value = response

        with self.assertRaisesRegex(ValueError, "unexpected profile response"):
            api_processor.fetch_profile("missing-user")


class CommandTests(unittest.TestCase):
    @patch("api_processor.requests.get")
    def test_main_writes_json_to_requested_path(self, get):
        response = Mock()
        response.json.return_value = {"login": "octocat", "followers": 100, "public_repos": 8}
        get.return_value = response
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "nested" / "profile.json"

            result = api_processor.main(["octocat", "--output", str(output)])

            self.assertEqual(result, 0)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")), {
                "Username": "octocat", "Followers": 100, "Public Repos": 8
            })

    @patch("api_processor.requests.get", side_effect=requests.Timeout("timed out"))
    def test_main_reports_network_failure_without_writing_output(self, get):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "profile.json"
            result = api_processor.main(["octocat", "--output", str(output)])

        self.assertEqual(result, 1)
        self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
