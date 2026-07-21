"""
Escape + lightly syntax-highlight WCComparison.py and inject it into index.html,
replacing the CODE_INJECT_PLACEHOLDER marker inside the <pre id="code-block">.
Re-run any time WCComparison.py or index.html's surrounding markup changes.
"""

import html
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SRC = BASE / "WCComparison.py"
INDEX = BASE / "index.html"

KEYWORDS = r"\b(import|from|as|def|return|if|elif|else|for|in|not|and|or|is|None|True|False|class|raise|with|while|break|continue|pass|lambda|try|except)\b"

TOKEN_RE = re.compile(
    r"(?P<com>#.*$)"
    r"|(?P<triple>\"\"\"[\s\S]*?\"\"\"|'''[\s\S]*?''')"
    r"|(?P<str>f?\"(?:[^\"\\]|\\.)*\"|f?'(?:[^'\\]|\\.)*')"
    r"|(?P<num>\b\d[\d_]*\.?\d*\b)"
    r"|(?P<kw>" + KEYWORDS + r")",
    re.MULTILINE,
)


def highlight(code: str) -> str:
    out = []
    last = 0
    for m in TOKEN_RE.finditer(code):
        out.append(html.escape(code[last:m.start()]))
        text = html.escape(m.group(0))
        if m.lastgroup in ("com",):
            out.append(f'<span class="com">{text}</span>')
        elif m.lastgroup in ("str", "triple"):
            out.append(f'<span class="str">{text}</span>')
        elif m.lastgroup == "num":
            out.append(f'<span class="num">{text}</span>')
        elif m.lastgroup == "kw":
            out.append(f'<span class="kw">{text}</span>')
        else:
            out.append(text)
        last = m.end()
    out.append(html.escape(code[last:]))
    return "".join(out)


def main():
    code = SRC.read_text()
    highlighted = highlight(code)
    index = INDEX.read_text()
    if "CODE_INJECT_PLACEHOLDER" not in index:
        raise SystemExit("Placeholder not found in index.html — was it already injected?")
    index = index.replace("CODE_INJECT_PLACEHOLDER", highlighted, 1)
    INDEX.write_text(index)
    print(f"Injected {len(code)} chars of highlighted source into index.html")


if __name__ == "__main__":
    main()
