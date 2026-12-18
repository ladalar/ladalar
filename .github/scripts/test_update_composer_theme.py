import calendar
import html
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

SCRIPT = Path(__file__).with_name("update_composer_theme.py")
REPOSITORY_ROOT = SCRIPT.parents[2]
README = REPOSITORY_ROOT / "README.md"
START_MARKER = "<!-- COMPOSER_OF_THE_MONTH:START -->"
END_MARKER = "<!-- COMPOSER_OF_THE_MONTH:END -->"
EXPECTED = [
    ("Philip Glass", "90th birthday"),
    ("John Adams", "80th birthday"),
    ("Beethoven", "200th death anniversary"),
    ("Bach — St Matthew Passion", "300th premiere anniversary"),
    ("Stravinsky — Oedipus Rex", "100th anniversary of its first performance"),
    ("Yugo Kanno", "50th birthday (5 June 1977)"),
    ("Ernő Dohnányi", "150th birthday"),
    ("Josef Strauss", "200th birthday"),
    ("Maria Callas", "50th death anniversary (16 September 1977)"),
    ("Schubert — Winterreise", "200th anniversary of composition"),
    ("Barbara Strozzi", "350th death anniversary"),
    ("Brahms — Symphony No. 2", "150th premiere anniversary"),
]


class ComposerThemeTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)
        (self.root / ".github" / "scripts").mkdir(parents=True)
        shutil.copy2(SCRIPT, self.root / ".github" / "scripts" / SCRIPT.name)
        shutil.copy2(README, self.root / "README.md")
        self.script = self.root / ".github" / "scripts" / SCRIPT.name

    def tearDown(self):
        self.temporary_directory.cleanup()

    def run_script(self, *arguments):
        return subprocess.run(
            [sys.executable, str(self.script), *arguments],
            cwd=self.root,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_all_2027_months_generate_the_approved_selection_and_valid_svg(self):
        themes = set()
        background_colors = set()
        initial_readme = (self.root / "README.md").read_text(encoding="utf-8")
        initial_before = initial_readme.split(START_MARKER, 1)[0]
        initial_after = initial_readme.split(END_MARKER, 1)[1]
        for month, (selection, celebration) in enumerate(EXPECTED, start=1):
            self.assertIn(
                f"| {calendar.month_name[month]} | {selection} | {celebration} |",
                initial_readme,
            )

        for month, (selection, celebration) in enumerate(EXPECTED, start=1):
            with self.subTest(month=month):
                result = self.run_script("--date", f"2027-{month:02d}-15")
                self.assertEqual(result.returncode, 0, result.stderr)

                readme = (self.root / "README.md").read_text(encoding="utf-8")
                self.assertEqual(readme.split(START_MARKER, 1)[0], initial_before)
                self.assertEqual(readme.split(END_MARKER, 1)[1], initial_after)
                alt_text = html.escape(
                    f"{calendar.month_name[month]} 2027: {selection} — {celebration}",
                    quote=True,
                )
                self.assertIn(
                    f'alt="{alt_text}"',
                    readme,
                )

                svg_path = self.root / "assets" / "composer-of-the-month.svg"
                tree = ET.parse(svg_path)
                svg = tree.getroot()
                themes.add(svg.attrib["data-theme"])
                background_colors.add(
                    svg.find("{http://www.w3.org/2000/svg}rect").attrib["fill"]
                )
                visible_text = "".join(svg.itertext())
                self.assertIn(selection, visible_text)
                self.assertIn(celebration, visible_text)
                self.assertIn("2027", visible_text)

        self.assertEqual(len(themes), 12)
        self.assertEqual(len(background_colors), 12)

    def test_repeat_run_is_idempotent(self):
        result = self.run_script("--date", "2027-06-05")
        self.assertEqual(result.returncode, 0, result.stderr)
        paths = [self.root / "README.md", self.root / "assets" / "composer-of-the-month.svg"]
        before = [(path.read_bytes(), path.stat().st_mtime_ns) for path in paths]

        result = self.run_script("--date", "2027-06-05")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("already current", result.stdout)
        after = [(path.read_bytes(), path.stat().st_mtime_ns) for path in paths]
        self.assertEqual(after, before)

    def test_invalid_date_fails_without_writing_files(self):
        original_readme = (self.root / "README.md").read_bytes()
        for invalid_date in ("2027-02-30", "2026-01-01", "2027/01/01"):
            with self.subTest(date=invalid_date):
                result = self.run_script("--date", invalid_date)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual((self.root / "README.md").read_bytes(), original_readme)
                self.assertFalse((self.root / "assets").exists())

    def test_missing_markers_fail_without_writing_files(self):
        readme_path = self.root / "README.md"
        original_readme = readme_path.read_text(encoding="utf-8")
        readme_path.write_text(original_readme.replace(START_MARKER, ""), encoding="utf-8")
        invalid_readme = readme_path.read_bytes()

        result = self.run_script("--date", "2027-01-01")

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("marker", result.stderr)
        self.assertEqual(readme_path.read_bytes(), invalid_readme)
        self.assertFalse((self.root / "assets").exists())

    def test_crlf_readme_preserves_content_outside_markers(self):
        readme_path = self.root / "README.md"
        original = readme_path.read_bytes().replace(b"\n", b"\r\n")
        readme_path.write_bytes(original)
        before, marked = original.split(START_MARKER.encode("utf-8"), 1)
        _, after = marked.split(END_MARKER.encode("utf-8"), 1)

        result = self.run_script("--date", "2027-03-01")

        self.assertEqual(result.returncode, 0, result.stderr)
        updated = readme_path.read_bytes()
        self.assertTrue(updated.startswith(before))
        self.assertTrue(updated.endswith(after))
        self.assertIn(b"\r\n", updated)


if __name__ == "__main__":
    unittest.main()
