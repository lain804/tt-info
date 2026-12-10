import json
from contextlib import redirect_stdout
from io import StringIO
from unittest import TestCase
from unittest.mock import Mock, patch

from tiktok_user_info import main


class MainTest(TestCase):
    def test_default_output_omits_removed_keys(self) -> None:
        payload = {
            "userInfo": {
                "user": {
                    "uniqueId": "example",
                    "secUid": "example-sec-uid",
                    "signature": "",
                    "commerceUserInfo": {"commerceUser": False},
                },
                "stats": {"followerCount": 0},
                "statsV2": {"followerCount": "0"},
            },
            "shareMeta": {"title": "Example"},
            "statusCode": 0,
            "statusMsg": "",
            "needFix": False,
        }
        data = json.dumps({"__DEFAULT_SCOPE__": {"webapp.user-detail": payload}})
        html = f'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__">{data}</script>'
        output = StringIO()
        with (
            patch("sys.argv", ["tt", "example"]),
            patch("tiktok_user_info.main.requests.get", return_value=Mock(text=html)),
            redirect_stdout(output),
        ):
            main()

        result = json.loads(output.getvalue())
        self.assertEqual(list(result), ["permalink", "userInfo"])
        self.assertEqual(result, {
            "permalink": "https://www.tiktok.com/@example-sec-uid",
            "userInfo": {
                "user": {"uniqueId": "example", "secUid": "example-sec-uid"},
                "stats": {"followerCount": 0},
            },
        })
