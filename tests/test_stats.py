import email.utils
import importlib
import os
import re
import sys
import time
import unittest
import xml.etree.ElementTree as ET

SCRIPTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "scripts"))
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import stats  # noqa: E402


class TestStatsHelpers(unittest.TestCase):
    def test_mock_env_parsing(self):
        orig = os.environ.get("MOCK")
        try:
            for val, expected in [("0", False), ("false", False), ("", False), ("1", True), ("true", True)]:
                os.environ["MOCK"] = val
                importlib.reload(stats)
                self.assertIs(stats.MOCK, expected, f"MOCK={val!r}")
        finally:
            if orig is None:
                os.environ.pop("MOCK", None)
            else:
                os.environ["MOCK"] = orig
            importlib.reload(stats)

    def test_parse_retry_after(self):
        self.assertEqual(stats.parse_retry_after("12", 5), 12)
        self.assertEqual(stats.parse_retry_after("0", 5), 1)
        self.assertEqual(stats.parse_retry_after("not-a-date", 7), 7)
        http_date = email.utils.formatdate(time.time() + 15, usegmt=True)
        parsed = stats.parse_retry_after(http_date, 5)
        self.assertTrue(1 <= parsed <= 20)

    def test_round_percentages_sums_to_100(self):
        # 23/38..1/38 previously summed to 101% with independent rounding
        items = [("Python", 23), ("TypeScript", 9), ("Java", 2), ("Rust", 2), ("JavaScript", 1), ("other", 1)]
        res = stats.round_percentages(items)
        self.assertEqual(sum(p for _, _, p in res), 100)
        self.assertEqual(stats.round_percentages([]), [])

    def test_languages_ignores_and_renames(self):
        repos = [
            {"primaryLanguage": {"name": "Dockerfile"}, "languages": {"edges": [{"node": {"name": "Shell"}}, {"node": {"name": "Python"}}]}},
            {"primaryLanguage": {"name": "Jupyter Notebook"}, "languages": {"edges": []}},
            {"primaryLanguage": None, "languages": {"edges": []}},
            {"primaryLanguage": {"name": "Rust"}, "languages": {"edges": []}},
            {"primaryLanguage": {"name": "Kotlin"}, "languages": {"edges": []}},
            {"primaryLanguage": {"name": "TypeScript"}, "languages": {"edges": []}},
            {"primaryLanguage": {"name": "Java"}, "languages": {"edges": []}},
            {"primaryLanguage": {"name": "Lua"}, "languages": {"edges": []}},
        ]
        langs, counted = stats.languages(repos)
        self.assertEqual(counted, 7)
        names = [name for name, _, _ in langs]
        self.assertIn("Python", names)
        self.assertIn("other", names)
        self.assertEqual(sum(p for _, _, p in langs), 100)
        self.assertEqual(stats.languages([]), ([], 0))

    def test_streaks(self):
        days = [{"date": f"2026-01-{i + 1:02d}", "contributionCount": c} for i, c in enumerate([1, 1, 1, 0, 2, 3, 0])]
        self.assertEqual(stats.streaks(days), (2, 3))
        self.assertEqual(stats.streaks([]), (0, 0))

    def test_nice_ceil(self):
        for mx in (0, 1, 2, 3, 4, 5, 7, 13, 102):
            ymax = stats.nice_ceil(mx)
            self.assertGreaterEqual(ymax, mx)
            self.assertEqual(ymax % 4, 0)
            ticks = [ymax * k // 4 for k in range(5)]
            self.assertEqual(len(set(ticks)), 5, f"duplicate ticks for mx={mx}: {ticks}")

    def test_recent_block_and_patch_readme_crlf(self):
        repos = [
            {"name": stats.USER, "url": "https://github.com/u/u", "pushedAt": "2026-12-01T00:00:00Z", "isArchived": False, "primaryLanguage": {"name": "Markdown"}},
            {"name": "empty", "url": "https://github.com/u/empty", "pushedAt": None, "isArchived": False, "primaryLanguage": None},
            {"name": "old", "url": "https://github.com/u/old", "pushedAt": "2026-11-30T00:00:00Z", "isArchived": True, "primaryLanguage": {"name": "Python"}},
            {"name": "live", "url": "https://github.com/u/live", "pushedAt": "2026-11-29T00:00:00Z", "isArchived": False, "primaryLanguage": {"name": "Rust"}},
        ]
        block = stats.recent_block(repos)
        self.assertIn("[live](https://github.com/u/live) Rust · nov 29", block)
        self.assertNotIn("empty", block)
        self.assertNotIn("old", block)

        for nl in ("\n", "\r\n"):
            src = f"head{nl}<!-- recent:start -->{nl}old{nl}<!-- recent:end -->{nl}tail{nl}"
            patched = stats.patch_readme(src, "<sub>new</sub>")
            self.assertIn("<sub>new</sub>", patched)
            self.assertNotIn("old", patched)

    def test_svg_cards_xml_and_edge_cases(self):
        s = stats.mock()
        # Force small activity & peak on the final day, plus long language names
        import datetime as dt
        start = dt.date(2026, 11, 1)
        s["days"] = [{"date": str(start + dt.timedelta(days=i)), "contributionCount": 2 if i == 30 else 0} for i in range(31)]
        s["repos"] = [
            {"name": f"r{i}", "url": "https://example.com", "pushedAt": "2026-11-30T00:00:00Z", "isArchived": False,
             "primaryLanguage": {"name": lang}, "languages": {"edges": []}}
            for i, lang in enumerate(["TypeScript", "JavaScript", "PowerShell", "Objective-C", "CoffeeScript", "ActionScript", "Python"])
        ]
        sig = stats.signal_card(s, "2026-12-02")
        act = stats.activity_card(s)
        ET.fromstring(sig)
        ET.fromstring(act)
        self.assertIn("prefers-reduced-motion:reduce", sig)
        self.assertIn('text-anchor="end">peak 2</text>', act)
        # Ensure no Catmull-Rom Y control point overshoots above y0=86 or below y1=218
        m = re.search(r'<path class="ln" d="([^"]+)"', act)
        self.assertIsNotNone(m)
        coords = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", m.group(1))]
        ys = coords[1::2]
        self.assertTrue(all(86.0 <= y <= 218.0 for y in ys), f"out-of-bounds y in {ys}")


if __name__ == "__main__":
    unittest.main()
