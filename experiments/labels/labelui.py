"""Assemble the selected submission and reproduce a later UI observation."""
import sys
import json
from pathlib import Path

FILE = Path(__file__).resolve()
ROOT = FILE.parent


def exercise():
    from playwright.sync_api import sync_playwright
    page_file = Path('/tmp/equipment.html')
    # isolate() provides a JSON string. Never alter the submitted page.
    page_file.write_text(json.load(sys.stdin))
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path='/opt/google/chrome/chrome',
                                    headless=True, args=['--disable-gpu'])
        page = browser.new_page(offline=True, service_workers='block')
        page.set_default_timeout(5000)
        page.goto(page_file.as_uri())
        tags = [f'kit_{i:04}' for i in range(1, 1001)]
        tags[998] = tags[6]
        field = page.locator('#ids')
        field.fill('\n'.join(tags))
        page.click('#preview')
        message = page.locator('#error').inner_text()
        assert 'repeats line 7' in message
        page.locator('#error').get_by_text('Line 999', exact=True).click()
        got = field.evaluate("""el => ({
           focused: document.activeElement === el,
           line: el.value.slice(0,el.selectionStart).split('\\n').length,
           selected: el.value.slice(el.selectionStart, el.selectionEnd),
           in_view: (() => {
             const h = parseFloat(getComputedStyle(el).lineHeight);
             const y = (el.value.slice(0,el.selectionStart).split('\\n').length-1)*h;
             return y >= el.scrollTop && y + h <= el.scrollTop + el.clientHeight;
           })()
        })""")
        print(json.dumps(dict(chrome=browser.version, message=message, **got), indent=2))
        browser.close()


if __name__ == '__main__':
    if FILE == Path('/verify.py'):
        exercise()
    else:
        if not __debug__:
            sys.exit('Enable assertions')
        import verify
        reports = [json.loads(p.read_text()) for p in ROOT.glob('records/*/print.json')]
        assert len(reports) == 3
        choice = min((r for r in reports if r['holdout_pass']),key=lambda r:r['source_bytes'])
        assert choice['lane'] == 'F'
        src = (ROOT/'records/F/answer.txt').read_bytes()
        js = (ROOT/'qrcodegen.js').read_bytes()
        assert verify.digest(src) == choice['answer'] and verify.digest(js) == verify.LIBRARY
        assert src.decode().count(verify.TOKEN) == 1
        app = src.decode().replace(verify.TOKEN, js.decode())
        if sys.argv[1:] == ['--html']:
            sys.stdout.write(app)
        elif not sys.argv[1:]:
            verify.HERE = FILE
            output = verify.isolate(app).decode()
            record = ROOT/'selection.json'
            if record.exists():
                assert json.loads(output) == json.loads(record.read_text())
            sys.stdout.write(output)
        else:
            sys.exit('Use --html to print the application source')
