"""Render the phone-readable HTML as a searchable one-page PDF with Chromium."""
from pathlib import Path
import os, tempfile, subprocess
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'docs'
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.getenv('CHROME') or None)
    page=browser.new_page()
    page.goto((root/'guide/index.html').as_uri())
    page.emulate_media(media='print')
    page.evaluate('document.fonts.ready')
    with tempfile.TemporaryDirectory() as out:
        f=Path(out)/'guide.pdf'
        page.pdf(path=str(f), prefer_css_page_size=True,print_background=True,tagged=True)
        s=subprocess.check_output(['pdftotext',str(f),'-']).decode()
        assert s.count('\f')==1 and 'next change' in s and 'thatsr4d.github.io' in s
        (root/'the-easy-parts.pdf').write_bytes(f.read_bytes())
    browser.close()
