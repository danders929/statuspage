import unittest

import status


class StatusTests(unittest.TestCase):
    def test_bad_address_is_down(self):
        _, up, _ = status.check("http://127.0.0.1:1")
        self.assertFalse(up)

    def test_page_shows_up_and_down(self):
        page = status.render_page([("http://a", True, 0.1), ("http://b", False, 5)])
        self.assertIn("UP - http://a", page)
        self.assertIn("DOWN - http://b", page)

    def test_metrics_format(self):
        text = status.render_metrics([("http://a", True, 0.1)])
        self.assertIn('target_up{url="http://a"} 1', text)


if __name__ == "__main__":
    unittest.main()
