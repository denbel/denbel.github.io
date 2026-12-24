"""Publish content-named styles and scripts for the site's static HTML pages."""
from hashlib import sha256
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def main():
    pages = {p: p.read_text(encoding="utf-8") for p in ROOT.glob("*.html")}
    for path in ("css/main.css", "site.js"):
        src = ROOT / path
        content = src.read_bytes()
        digest = sha256(content).hexdigest()[:12]
        dest = src.with_name(f"{src.stem}.{digest}{src.suffix}")
        url = dest.relative_to(ROOT).as_posix()
        pattern = re.escape(path[:-len(src.suffix)]) + r"(?:\.[0-9a-f]{12})?" + re.escape(src.suffix)
        attribute = "href" if src.suffix == ".css" else "src"
        for page, markup in pages.items():
            replaced, count = re.subn(f'{attribute}="{pattern}"', f'{attribute}="{url}"', markup)
            if count != 1:
                raise ValueError(f"Expected one reference to {path} in {page.name}")
            pages[page] = replaced
        if dest.exists() and dest.read_bytes() != content:
            raise ValueError(f"Refusing to overwrite an existing release at {url}")
        if not dest.exists():
            dest.write_bytes(content)
        print(url)
    for page, markup in pages.items():
        if page.read_text(encoding="utf-8") != markup:
            page.write_text(markup, encoding="utf-8")


if __name__ == "__main__":
    main()
