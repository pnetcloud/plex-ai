"""Local documentation navigation; no network calls or Markdown rendering required."""
from pathlib import Path
import re
import unittest
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]


class DocumentationTests(unittest.TestCase):
    def test_relative_document_and_image_links_exist(self):
        pages = list(ROOT.glob("*.md"))
        for directory in ("docs", "skills", "teams", "plugins", "benchmarks"):
            pages.extend((ROOT / directory).rglob("*.md"))
        for page in pages:
            text = re.sub(r"```.*?```", "", page.read_text(encoding="utf-8"), flags=re.DOTALL)
            for target in re.findall(r"\]\(([^)\s]+)\)", text):
                path = target.split("#", 1)[0]
                if not path or path.startswith("/") or re.match(r"[a-zA-Z][\w+.-]*:", path):
                    continue
                with self.subTest(page=str(page.relative_to(ROOT)), target=target):
                    self.assertTrue((page.parent / unquote(path.strip("<>"))).exists(), target)


    def test_presentation_links_across_languages(self):
        docs = ROOT / "docs"
        site = (docs / "index.html").read_text()
        pages = re.findall(r"^  '?([a-z-]+)'?:\[", site, re.MULTILINE)
        self.assertEqual(len(set(pages)), 12)
        for lang in ("en", "ru", "de", "zh-CN"):
            folder = docs if lang == "en" else docs / "translations" / lang
            for name in pages:
                self.assertTrue((folder / f"{name}.md").is_file(), (lang, name))
            overview = (ROOT if lang == "en" else folder) / "README.md"
            for marker in ("$plex ultra x8 auto", "GPT-6.2 Sol", "GPT-6.3 Astra", "plex-demo.gif"):
                self.assertIn(marker, overview.read_text(), lang)
        for image in re.findall(r'(?:src|href)="(assets/[^"]+)"', site):
            self.assertTrue((docs / image).is_file(), image)


if __name__ == "__main__":
    unittest.main()
