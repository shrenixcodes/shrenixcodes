import os
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from types import SimpleNamespace

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ANIM_DIR = os.path.join(ROOT, "scripts", "animations")
if ANIM_DIR not in sys.path:
    sys.path.insert(0, ANIM_DIR)

try:
    import numpy as np  # noqa: F401
    from PIL import Image  # noqa: F401
    HAS_ANIM_DEPS = True
except ImportError:
    HAS_ANIM_DEPS = False


class TestCommittedAssets(unittest.TestCase):
    def test_committed_svgs_valid_and_accessible(self):
        for rel in ("assets/signal.svg", "assets/activity.svg", "assets/cat.svg", "assets/animations/ascii-hero.svg"):
            path = os.path.join(ROOT, rel)
            with open(path, encoding="utf-8") as fh:
                content = fh.read()
            root = ET.fromstring(content)
            self.assertEqual(root.attrib.get("role"), "img", rel)
            self.assertTrue(root.attrib.get("aria-label"), rel)
            self.assertIn("prefers-reduced-motion", content, rel)


@unittest.skipUnless(HAS_ANIM_DEPS, "requires numpy and Pillow")
class TestAnimationScripts(unittest.TestCase):
    def test_atlas_text_cells_bounds(self):
        from asciikit import Atlas
        atlas = Atlas(size=11)
        idx = np.zeros((4, 10), int)
        atlas.text_cells(idx, -1, 0, "abc")
        atlas.text_cells(idx, 99, 0, "abc")
        self.assertEqual(int(idx.sum()), 0)
        atlas.text_cells(idx, 1, 8, "cx☺z")
        self.assertEqual(int(idx[1, 8]), atlas.index("c")[0])
        self.assertEqual(int(idx[1, 9]), atlas.index("x")[0])
        atlas.text_cells(idx, 2, 0, "☺")
        self.assertEqual(int(idx[2, 0]), 0)

    def test_secondary_layout_and_state_machine(self):
        import generate_ascii_secondary as sec
        from asciikit import Atlas
        fine = Atlas(size=9, glyphs=sec.GLYPHS)
        for W, H in [(480, 190), (720, 230), (900, 230)]:
            mx0, my0, mcols, mrows, px0, py0, pcols, prows = sec.compute_layout(W, H, fine)
            self.assertLess(mx0 + mcols * fine.cw, px0)
            self.assertLess(px0 + pcols * fine.cw, W)
            self.assertLess(py0 + prows * fine.ch, H)

        raw = sec.mar_signal(240)
        trace, state, events = sec.run_state_machine(raw, 6.0)
        self.assertEqual(len(trace), 240)
        self.assertEqual(bool(state[0]), bool(state[-1]))
        self.assertGreaterEqual(len(events), 2)

    def test_hero_svg_respects_font_sizes_and_fps(self):
        import generate_ascii_hero as hero
        args = SimpleNamespace(
            width=720, height=320, font_size=13, sculpture_font_size=10,
            fps=12, seconds=0.5, still=0, png=False, gif=False,
        )
        _, _, _, records, layout = hero.build(args)
        with tempfile.TemporaryDirectory() as td:
            out_svg = os.path.join(td, "hero.svg")
            hero.write_svg(out_svg, records, layout, args.fps)
            with open(out_svg, encoding="utf-8") as fh:
                svg = fh.read()
            ET.fromstring(svg)
            self.assertIn(".s text{font-size:10px}", svg)
            self.assertIn(".t{font-size:13px}", svg)
            self.assertIn("animation-delay:0.0833s", svg)
            self.assertIn(".f0{visibility:visible}", svg)


if __name__ == "__main__":
    unittest.main()
