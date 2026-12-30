import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from mix import Image, transform


class MixTest(unittest.TestCase):
    def test_reference(self):
        # 5x3 row-major pixel IDs processed using the website's encode mapping.
        image = Image.frombytes("L", (5, 3), bytes(range(15)))
        expected = bytes([2, 9, 8, 6, 1, 7, 14, 3, 11, 10, 12, 13, 4, 0, 5])
        self.assertEqual(transform(image).getchannel("R").tobytes(), expected)

    def test_round_trip(self):
        for w, h in [(1, 1), (1, 17), (14, 1), (31, 47), (64, 64), (81, 12)]:
            pixels = bytes(i % 251 for i in range(4 * w * h))
            image = Image.frombytes("RGBA", (w, h), pixels)
            self.assertEqual(transform(transform(image), True).tobytes(), pixels)


class OutputTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.source = self.root / "input" / "色块.png"
        self.source.parent.mkdir()
        Image.new("RGB", (7, 5), "teal").save(self.source)

    def cli(self, *args):
        script = Path(__file__).resolve().with_name("mix.py")
        return subprocess.run([sys.executable, script, *args], cwd=self.root,
                              text=True, capture_output=True)

    def test_mode_folders_and_path_only(self):
        mixed = self.root / "output" / "混淆" / "色块-mixed.png"
        restored = self.root / "output" / "解混淆" / "色块-mixed-restored.png"
        for mode, source, expected in [("encode", self.source, mixed),
                                       ("decode", mixed, restored)]:
            run = self.cli(mode, source)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(run.stdout, f"{expected}\n")
            with Image.open(expected) as result:
                self.assertEqual(result.format, "PNG")
                result.verify()
        self.assertEqual({p for p in self.root.rglob("*") if p.is_file()},
                         {self.source, mixed, restored})

    def test_default_name_collision(self):
        folder = self.root / "output" / "混淆"
        folder.mkdir(parents=True)
        original = folder / "色块-mixed.png"
        original.write_bytes(b"keep")
        for number in (2, 3):
            expected = folder / f"色块-mixed-{number}.png"
            run = self.cli("encode", self.source)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(run.stdout, f"{expected}\n")
            self.assertTrue(expected.is_file())
        self.assertEqual(original.read_bytes(), b"keep")

    def test_explicit_path_and_no_clobber(self):
        target = self.root / "指定位置.png"
        run = self.cli("encode", self.source, target)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(run.stdout, f"{target}\n")
        self.assertTrue(target.is_file())
        target.write_bytes(b"keep")
        self.assertNotEqual(self.cli("encode", self.source, target).returncode, 0)
        self.assertEqual(target.read_bytes(), b"keep")


if __name__ == "__main__":
    unittest.main()
