import io
import os
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

import generate_ksiazka as gk


class FakeResponse:
    def __init__(self, status_code, content):
        self.status_code = status_code
        self.content = content


class FakeSession:
    def __init__(self, responses):
        self.responses = responses

    def get(self, url, timeout=60, params=None):
        return self.responses.get(url, FakeResponse(404, b""))


def make_png_bytes(color=(255, 0, 0, 255)):
    img = Image.new("RGBA", (8, 8), color)
    buff = io.BytesIO()
    img.save(buff, format="PNG")
    return buff.getvalue()


class ImageDownloadTests(unittest.TestCase):
    def test_download_image_as_jpg_converts_png_to_jpg(self):
        src_url = "https://upload.wikimedia.org/wikipedia/commons/test.png"
        sess = FakeSession({src_url: FakeResponse(200, make_png_bytes())})

        with tempfile.TemporaryDirectory() as td:
            out_path = os.path.join(td, "out.jpg")
            ok = gk.download_image_as_jpg(src_url, out_path, sess)
            self.assertTrue(ok)
            self.assertTrue(os.path.exists(out_path))
            with Image.open(out_path) as img:
                self.assertEqual(img.format, "JPEG")

    def test_fetch_wikipedia_image_as_jpg_uses_fallback_candidate(self):
        summary = {
            "thumbnail": {"source": "https://upload.wikimedia.org/wikipedia/commons/bad.svg"},
            "originalimage": {"source": "https://upload.wikimedia.org/wikipedia/commons/good.png"},
        }
        responses = {
            "https://upload.wikimedia.org/wikipedia/commons/bad.svg": FakeResponse(200, b"not-an-image"),
            "https://upload.wikimedia.org/wikipedia/commons/good.png": FakeResponse(200, make_png_bytes((0, 255, 0, 255))),
        }
        sess = FakeSession(responses)

        with patch.object(gk, "wiki_page_image", return_value=None):
            with tempfile.TemporaryDirectory() as td:
                out_path = os.path.join(td, "out.jpg")
                ok = gk.fetch_wikipedia_image_as_jpg(summary, "Any_title", out_path, sess)
                self.assertTrue(ok)
                with Image.open(out_path) as img:
                    self.assertEqual(img.format, "JPEG")


if __name__ == "__main__":
    unittest.main()
