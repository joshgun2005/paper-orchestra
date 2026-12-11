import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from frontend.archive_utils import SKILL_PATH, write_latex_source_zip


class WriteLatexSourceZipTests(unittest.TestCase):
    def setUp(self):
        self.temp_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_directory.name)
        self.source_directory = self.root / "latex_writeup"
        (self.source_directory / "figures").mkdir(parents=True)
        (self.source_directory / "template.tex").write_text(
            "template", encoding="utf-8"
        )
        (self.source_directory / "figures" / "plot.png").write_bytes(b"figure")

    def tearDown(self):
        self.temp_directory.cleanup()

    def test_streamlit_archive_contains_skill_at_root(self):
        output = io.BytesIO()

        write_latex_source_zip(self.source_directory, output)

        with zipfile.ZipFile(io.BytesIO(output.getvalue())) as archive:
            self.assertIn("SKILL.md", archive.namelist())
            self.assertIn("template.tex", archive.namelist())
            self.assertIn("figures/plot.png", archive.namelist())
            self.assertEqual(archive.read("SKILL.md"), SKILL_PATH.read_bytes())

    def test_email_archive_uses_final_tex_and_honors_exclusions(self):
        final_tex = self.root / "final_refined_paper.tex"
        final_tex.write_text("final manuscript", encoding="utf-8")
        output_path = self.root / "latex_source.zip"

        write_latex_source_zip(
            self.source_directory,
            output_path,
            final_tex_path=final_tex,
            excluded_paths=("template.tex",),
        )

        with zipfile.ZipFile(output_path) as archive:
            names = archive.namelist()
            self.assertIn("SKILL.md", names)
            self.assertIn("main.tex", names)
            self.assertNotIn("template.tex", names)
            self.assertEqual(archive.read("main.tex"), b"final manuscript")
            self.assertEqual(archive.read("SKILL.md"), SKILL_PATH.read_bytes())


if __name__ == "__main__":
    unittest.main()
