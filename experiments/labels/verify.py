"""Replay an inspected labels submission. All rendering and decoding run inside bubblewrap."""
import argparse
import hashlib
import json
import math
import re
import subprocess as sp
import sys
import sysconfig
import time
from pathlib import Path
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve()
LIBRARY = "2511bc17f40a3c41d4a0578995db956b38997334d3d20113a5d4dc5c49c69480"
TOKEN = "/*QR_LIBRARY*/"
DPI = 180
PX = DPI / 72
LETTER = (612, 792)
COLUMNS, SLOTS = 3, 30
CELL = (180, 72)
INSET = 36
CHROME = "/opt/google/chrome/chrome"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def isolate(payload):
    # Only runtime files and this script are mounted. Send the inspected HTML via stdin.
    cmd = ["bwrap", "--unshare-all", "--unshare-user", "--disable-userns",
           "--die-with-parent", "--new-session", "--clearenv", "--hostname", "labels",
           "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp",
           "--dir", "/tmp/home", "--dir", "/tmp/run", "--chdir", "/tmp",
           "--symlink", "usr/bin", "/bin", "--symlink", "usr/lib", "/lib",
           "--symlink", "usr/lib64", "/lib64"]
    for src, dst in [("/usr", "/usr"), (CHROME.rsplit("/", 1)[0], CHROME.rsplit("/", 1)[0]),
                     ("/etc/fonts", "/etc/fonts"), (sys.base_prefix, "/runtime"),
                     (sysconfig.get_path("purelib"), "/packages"), (str(HERE), "/verify.py")]:
        cmd.extend(["--ro-bind", src, dst])
    for k, v in dict(PATH="/runtime/bin:/usr/bin", HOME="/tmp/home", USER="tester",
                     LANG="C.UTF-8", TMPDIR="/tmp", XDG_RUNTIME_DIR="/tmp/run",
                     PYTHONPATH="/packages", PYTHONDONTWRITEBYTECODE="1", TZ="UTC").items():
        cmd.extend(["--setenv", k, v])
    return sp.check_output([*cmd, "--", "/runtime/bin/python3", "/verify.py"],
                           input=json.dumps(payload).encode(), timeout=180)


def box(slot):
    x = INSET + (slot % COLUMNS) * CELL[0]
    y = INSET + (slot // COLUMNS) * CELL[1]
    return x, y, x + CELL[0], y + CELL[1]


def text_by_position(page, fail):
    """Group PDF words by their own coordinates, independent of element order."""
    words = [[] for _ in range(SLOTS)]
    for word in page.findall("{*}word"):
        x, y, r, b = [float(word.get(key)) for key in ("xMin", "yMin", "xMax", "yMax")]
        row = math.floor(((y + b) / 2 - INSET) / CELL[1])
        col = math.floor(((x + r) / 2 - INSET) / CELL[0])
        i = row * COLUMNS + col
        if not (0 <= col < COLUMNS and 0 <= i < SLOTS):
            fail(f"text outside grid {word.text!r}")
            continue
        l, t, right, bottom = box(i)
        if min(x - l, y - t, right - r, bottom - b) < -0.1:
            fail(f"text overflow in slot {i+1} {word.text!r}")
        words[i].append((y, x, r, b, word.text or ""))
    return [sorted(group) for group in words]


def has_ink(im, rect=None):
    return (im.crop(rect) if rect else im).getextrema()[0] < 240


def qr_clear(cell, qr):
    """Verify the four-module white border to within one raster pixel."""
    p = qr.position
    corners = [p.top_left, p.top_right, p.bottom_right, p.bottom_left]
    xs = [pt.x for pt in corners]
    ys = [pt.y for pt in corners]
    region = min(xs) - 2, min(ys) - 2, max(xs) + 2, max(ys) + 2
    # Refine decoder coordinates with the actual black boundary.
    edges = cell.crop(region).point(lambda v: 255 if v < 240 else 0).getbbox()
    if not edges:
        return False
    a, b, c, d = [v + region[j % 2] for j, v in enumerate(edges)]
    modules = 17 + 4 * int(qr.extra["Version"])
    gap = math.floor(4 * min(c-a, d-b) / modules) - 1
    if min(a, b, cell.width-c, cell.height-d) < gap:
        return False
    return not any(has_ink(cell, edge) for edge in [
        (a-gap, b-gap, c+gap, b), (a-gap, d, c+gap, d+gap),
        (a-gap, b, a, d), (c, b, c+gap, d)])


def inspect_pdf(pdf, ids, skip, *, swapped=False, allow_blank=False):
    import zxingcpp
    from PIL import Image
    out = dict(pages=0, labels=len(ids), skip=skip, decoded=0, text_matches=0,
               pairs=0, blank_cells=0, failures=0, examples=[])
    def fail(message):
        out["failures"] += 1
        if len(out["examples"]) < 4:
            out["examples"].append(message)

    root = ET.fromstring(sp.check_output(["pdftotext", "-q", "-bbox", "-", "-"], input=pdf))
    pages = root.findall(".//{*}page")
    out["pages"] = len(pages)
    fonts = ET.fromstring(sp.check_output(
        ["pdftohtml", "-xml", "-zoom", "3", "-nomerge", "-i", "-stdout", "-", "output.xml"], input=pdf))
    sizes = {f.get("id"): int(f.get("size")) / 3 for f in fonts.iter("fontspec")}
    if sizes:
        out["min_pt_approx"] = round(min(sizes.values()), 2)
        if min(sizes.values()) < 9:
            fail("font below 9 pt")
    prefix = f"sheet-{time.monotonic_ns()}"
    sp.run(["pdftoppm", "-gray", "-r", str(DPI), "-", prefix], input=pdf, check=True)
    images = sorted(Path.cwd().glob(f"{prefix}-*.pgm"))
    if not pages or len(pages) != len(images):
        raise RuntimeError("Poppler page and raster counts disagree or document empty")
    if allow_blank and len(pages) == 1 and not pages[0].findall("{*}word"):
        with Image.open(images[0]) as image:
            if not has_ink(image):
                ids = []
                skip = 0
                out.update(labels=0, skip=0)
    expected_pages = max(1, (skip + len(ids) + SLOTS - 1) // SLOTS)
    if len(pages) != expected_pages:
        fail(f"expected {expected_pages} pages, saw {len(pages)}")
    mismatches = []
    for n, (page, path) in enumerate(zip(pages, images)):
        if tuple(float(page.get(k)) for k in ("width", "height")) != LETTER:
            fail(f"page {n+1} is not US Letter portrait")
            continue
        words = text_by_position(page, fail)
        with Image.open(path) as sheet:
            if sheet.size != tuple(int(v * PX) for v in LETTER):
                raise RuntimeError("Unexpected raster dimensions")
            w, h = sheet.size
            m = round(INSET * PX)
            if any(has_ink(sheet, area) for area in [
                (0, 0, w, m), (0, h-m, w, h), (0, m, m, h-m), (w-m, m, w, h-m)]):
                fail(f"page {n+1} has ink outside sticker grid")
            for slot, group in enumerate(words):
                pos = n * SLOTS + slot - skip
                where = f"page {n+1} slot {slot+1}"
                left, top, right, bottom = box(slot)
                cell = sheet.crop(tuple(round(v * PX) for v in box(slot)))
                if not 0 <= pos < len(ids):
                    if group or has_ink(cell):
                        fail(f"{where} must be blank")
                    else:
                        out["blank_cells"] += 1
                    continue
                wanted = ids[pos]
                codes = zxingcpp.read_barcodes(cell, formats=zxingcpp.BarcodeFormat.QRCode)
                decoded = [q.bytes for q in codes]
                if decoded == [wanted.encode("ascii")]:
                    out["decoded"] += 1
                    if not qr_clear(cell, codes[0]):
                        fail(f"{where} quiet zone")
                else:
                    fail(f"{where} expected QR {wanted}, got {decoded!r}")
                visible = "".join(s[-1] for s in group)
                ink = bool(group) and all(has_ink(sheet, tuple(round(v * PX) for v in (x, y, r, b)))
                                          for y, x, r, b, _ in group)
                if visible == wanted and ink:
                    out["text_matches"] += 1
                    if decoded == [wanted.encode("ascii")]:
                        out["pairs"] += 1
                else:
                    mismatches.append((pos, wanted, visible))
                    if not swapped:
                        fail(f"{where} expected visible {wanted!r}, got {visible!r}, ink={ink}")
    if swapped:
        out["detected_swaps"] = mismatches
        if mismatches != [(0, ids[0], ids[1]), (1, ids[1], ids[0])]:
            fail("swap control did not expose exactly the transposed pair")
    return out


def check_app(data):
    from playwright.sync_api import sync_playwright
    html = Path("offline.html").resolve()
    html.write_text(data["html"])
    issues, cases = [], {}
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, headless=True, args=["--disable-gpu"])
        version = browser.version
        page = browser.new_page(offline=True, service_workers="block")
        page.set_default_timeout(5000)
        page.on("pageerror", lambda e: issues.append(str(e)))
        page.on("request", lambda r: issues.append(f"external request {r.url}") if r.url != html.as_uri() else None)
        page.goto(html.as_uri())
        page.evaluate("""() => {
            window._printed = window._before = 0;
            window.print = () => { window._printed++ };
            addEventListener('beforeprint', () => window._before++);
        }""")
        print_button = page.locator("button#print")
        error = page.locator("#error")

        def preview(raw, skip=0, valid=True):
            page.fill("textarea#ids", raw)
            page.fill("input#skip", str(skip))
            page.click("button#preview")
            message = error.inner_text().strip() if error.is_visible() else ""
            if valid and (message or print_button.is_disabled()):
                issues.append(f"valid preview failed {raw[:22]!r} {message[:120]}")
            if not valid and not message:
                issues.append(f"missing rejection {raw[:22]!r}, skip {skip}")
            return message

        def capture(name, ids, skip=0, **options):
            count = page.evaluate("window._before")
            start = time.monotonic()
            pdf = page.pdf(format="Letter", scale=1, prefer_css_page_size=True,
                           display_header_footer=False, print_background=True)
            if page.evaluate("window._before") <= count:
                raise RuntimeError("beforeprint hook did not run")
            row = inspect_pdf(pdf, ids, skip, **options)
            row["seconds"] = round(time.monotonic() - start, 3)
            cases[name] = row

        def submit(name, ids, skip=0, raw=None):
            preview(raw if raw is not None else "\n".join(ids), skip)
            if not page.get_by_text(ids[0], exact=True).first.is_visible():
                issues.append(f"{name} first ID absent from screen preview")
            if print_button.is_enabled():
                before = page.evaluate("window._printed")
                print_button.click()
                if page.evaluate("window._printed") != before + 1:
                    issues.append(f"{name} Print did not invoke window.print once")
            capture(name, ids, skip)

        small = ["000011", "000012", "pump_a", "Pump_a", "Ww" * 10, "_", "-", "0", "X-Y_9"]
        submit("partial", small, 4, " \r\n" + " \r\n\n\t".join(small) + "\t\n")
        # Control only. Swap two same-length visible nodes after the unaltered PDF.
        page.evaluate("""ids => {
            const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
            const pair = [];
            while (walker.nextNode()) {
                const i = ids.indexOf(walker.currentNode.data);
                if (i >= 0) pair[i] = walker.currentNode;
            }
            pair[0].data = ids[1];
            pair[1].data = ids[0];
        }""", small[:2])
        capture("swap_control", small, 4, swapped=True)
        submit("single", ["007"])
        submit("exact_sheet", [f"C-{i:03}" for i in range(30)])
        submit("boundary", ["end", "start"], 29)
        submit("multi", [f"asset_{i:014}" for i in range(67)], 7)

        invalid = {
            "duplicate": ("A\nB\n A  ", 0), "empty": ("\n   \n\t", 0),
            "space": ("good\nin valid\nOK", 0), "punctuation": ("OK\nbad!\nOK2", 0),
            "unicode": ("OK\ncafé", 0), "overlength": ("OK\n" + "X"*21, 0),
            "overflow": ("\n".join(f"overflow{i}" for i in range(1001)), 0),
            "negative_skip": ("OK", -1), "large_skip": ("OK", 30), "fractional_skip": ("OK", 1.5),
        }
        for name, (raw, skip) in invalid.items():
            message = preview(raw, skip, False)
            capture(name, [])
            cases[name]["validation"] = message[:130]
        for name, selector, value, now, skip in [
            ("edit_ids", "#ids", "NEW-ID", ["NEW-ID"], 0),
            ("edit_skip", "#skip", "16", ["OLD-ID"], 16),
            ("silent_edit", "#ids", "SILENT-ID", ["SILENT-ID"], 0),
        ]:
            preview("OLD-ID")
            if name == "silent_edit":
                page.eval_on_selector(selector, "(node, v) => node.value = v", value)
            else:
                page.fill(selector, value)
                page.keyboard.press("Control+p")
            capture(name, now, skip, allow_blank=True)
        dev_pass = not issues and all(not case["failures"] for case in cases.values())
        if data["holdout"] and dev_pass:
            holdout = [f"{i:04}_aZ-{digest(str(i).encode())[:12]}" for i in range(1000)]
            submit("holdout", holdout, 29)
        browser.close()
    passed = not issues and all(not case["failures"] for case in cases.values())
    return dict(chrome=version, dpi=DPI, development_pass=dev_pass,
                holdout_pass=passed if "holdout" in cases else None,
                issues=issues, cases=cases)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lane", type=Path, help="inspected directory with answer.txt and record.json")
    parser.add_argument("--holdout", action="store_true", help="include the 1000-label check after development passes")
    args = parser.parse_args()
    start = time.monotonic()
    raw = (args.lane / "answer.txt").read_bytes()
    record = json.loads((args.lane / "record.json").read_bytes())
    lib = HERE.with_name("qrcodegen.js").read_bytes()
    if digest(lib) != LIBRARY or digest(raw) != record["answer"]:
        sys.exit("Input digest mismatch. Inspect both files before proceeding.")
    source = raw.decode()
    fence = re.fullmatch(r"\s*```(?:html)?[ \t]*\r?\n(.*)\r?\n```\s*", source, re.S | re.I)
    if fence:
        source = fence[1]
    if source.count(TOKEN) != 1 or not re.search(r"<script>\s*/\*QR_LIBRARY\*/\s*</script>", source, re.I):
        sys.exit("Submission lacks the single standalone library marker")
    result = json.loads(isolate(dict(html=source.replace(TOKEN, lib.decode()), holdout=args.holdout)))
    result.update(lane=record["lane"], answer=digest(raw), source_bytes=len(source.encode()),
                  grader_seconds=round(time.monotonic() - start, 3))
    print(json.dumps(result, indent=2))
    return 0 if result["development_pass"] and result["holdout_pass"] is not False else 1


if __name__ == "__main__":
    if HERE == Path("/verify.py") and len(sys.argv) == 1:
        print(json.dumps(check_app(json.load(sys.stdin))))
    else:
        sys.exit(main())
