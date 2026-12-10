#!/usr/bin/env python3
"""Fetch a page, keep a plain-text copy in cache/, and show the lines that match.

  python3 build/fetch.py URL                      first 60 lines of the page text
  python3 build/fetch.py URL --grep "33,810"      lines containing the pattern (regex, case-insensitive)
  python3 build/fetch.py URL --grep X --ctx 2     with 2 lines of context
  python3 build/fetch.py URL --refresh            fetch again even if cached

The text printed here is exactly what build/check_entries.py checks quotes against,
so copy quotes from this output, never from memory.
"""
import hashlib, html, os, re, subprocess, sys, time
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "cache")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"


class _Text(HTMLParser):
    SKIP = {"script", "style", "noscript", "svg", "head"}
    BLOCK = {"p", "div", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "br", "table", "section", "dt", "dd", "details", "summary", "ul", "ol"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip, self.row = [], 0, 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        elif tag == "tr":
            self.row += 1
            self.out.append("\n")
        elif tag in self.BLOCK:
            self.out.append(" " if self.row else "\n")
        elif tag in ("td", "th"):
            self.out.append(" | ")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip:
            self.skip -= 1
        elif tag == "tr":
            self.row = max(0, self.row - 1)
            self.out.append("\n")
        elif tag == "table":
            self.row = 0
            self.out.append("\n")
        elif tag in self.BLOCK:
            self.out.append(" " if self.row else "\n")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(re.sub(r"\s+", " ", data) if self.row else data)


def normalize(s):
    s = html.unescape(s)
    for a, b in ((" ", " "), (" ", " "), (" ", " "), ("’", "'"), ("‘", "'"),
                 ("“", '"'), ("”", '"'), ("–", "-"), ("—", "-"), ("‑", "-"), ("­", "")):
        s = s.replace(a, b)
    return s


def loose(s):
    """Form used for matching: lower case, all whitespace runs collapsed."""
    return re.sub(r"\s+", " ", normalize(s)).strip().lower()


def cache_path(url):
    return os.path.join(CACHE, hashlib.sha1(url.encode()).hexdigest()[:16] + ".txt")


# Pages the script could not download again and matched against the saved copy instead.
# A few sites (Ontario's statute site, the legislature's site) refuse plain downloads, so their
# text was saved through a browser fetch. check_entries.py reports every such page by address.
NOT_REFETCHED = []


def get(url, refresh=False):
    """Return the page as plain text (cached). Raises RuntimeError if it cannot be fetched."""
    os.makedirs(CACHE, exist_ok=True)
    p = cache_path(url)
    if os.path.exists(p) and not refresh:
        return open(p, encoding="utf-8").read()
    raw = os.path.join(CACHE, f"_raw_{os.getpid()}.bin")
    meta = ""
    for attempt in range(3):
        r = subprocess.run(["curl", "-sL", "--max-time", "40", "-A", UA, "-o", raw, "-w", "%{http_code} %{content_type}", url],
                           capture_output=True, text=True)
        meta = r.stdout.strip()
        if meta.startswith("2") or meta.startswith("404") or meta.startswith("410"):
            break
        time.sleep(3 * (attempt + 1))
    if not meta.startswith("2"):
        if os.path.exists(raw):
            os.remove(raw)
        if os.path.exists(p):
            if url not in NOT_REFETCHED: NOT_REFETCHED.append(url)
            return open(p, encoding="utf-8").read()
        raise RuntimeError(f"fetch failed for {url}: {meta or r.stderr.strip()}")
    data = open(raw, "rb").read()
    if "pdf" in meta.lower() or data[:5] == b"%PDF-":
        t = subprocess.run(["pdftotext", "-layout", raw, "-"], capture_output=True)
        if t.returncode != 0:
            raise RuntimeError(f"could not read PDF {url}")
        text = t.stdout.decode("utf-8", "replace")
    else:
        parser = _Text()
        parser.feed(data.decode("utf-8", "replace"))
        text = "".join(parser.out)
    text = normalize(text)
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in text.splitlines()]
    text = "\n".join(ln for ln in lines if ln)
    os.remove(raw)
    if len(text) < 200:
        if os.path.exists(p):
            if url not in NOT_REFETCHED: NOT_REFETCHED.append(url)
            return open(p, encoding="utf-8").read()
        raise RuntimeError(f"page has no readable text (it may need a browser): {url}")
    tmp = p + f".{os.getpid()}"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, p)
    return text


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    url = a[0]
    pat = a[a.index("--grep") + 1] if "--grep" in a else None
    ctx = int(a[a.index("--ctx") + 1]) if "--ctx" in a else 0
    try:
        text = get(url, refresh="--refresh" in a)
    except RuntimeError as e:
        sys.exit(str(e))
    lines = text.splitlines()
    if not pat:
        print("\n".join(lines[:60]))
        print(f"\n[{len(lines)} lines in all; use --grep to search]")
    else:
        rx = re.compile(pat, re.I)
        hit = False
        for i, ln in enumerate(lines):
            if rx.search(ln):
                hit = True
                for j in range(max(0, i - ctx), min(len(lines), i + ctx + 1)):
                    print(("> " if j == i else "  ") + lines[j][:600])
                print("--")
        if not hit:
            print(f"no match for {pat!r} in {len(lines)} lines")
