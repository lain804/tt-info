import json
from pathlib import Path
from unittest import TestCase

from tiktok_user_info.user_detail import parse_user_detail


class UserDetailTest(TestCase):
    def test_decodes_partial_response(self) -> None:
        payload = {"userInfo": {"user": {"uniqueId": "example", "nickname": None}}}
        detail = parse_user_detail(payload)

        self.assertIs(type(detail), dict)
        self.assertEqual(detail, {"userInfo": {"user": {"uniqueId": "example"}}})
        self.assertNotIn("shareMeta", detail)
        full_detail = parse_user_detail(payload, omit_none=False)
        self.assertIn("shareMeta", full_detail)
        self.assertIsNone(full_detail.get("shareMeta"))

    def test_decodes_saved_response(self) -> None:
        fixture = Path(__file__).resolve().parents[1] / "script.json"
        response = json.loads(fixture.read_text(encoding="utf-8"))
        payload = response["__DEFAULT_SCOPE__"]["webapp.user-detail"]

        detail = parse_user_detail(payload)

        self.assertEqual(detail, payload)

        payload["statusCode"] = True
        with self.assertRaisesRegex(ValueError, r"user-detail\.statusCode"):
            parse_user_detail(payload)
