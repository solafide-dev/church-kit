"""Finding a key, a password or a sign-in code in a text, wherever it stands: in a log, in JSON, in code.

The forms that keys are known to have are not kept by us: kit/keys.json is made from the rules of gitleaks
(https://github.com/gitleaks/gitleaks, MIT, its notice is in that file), which others keep up. To take in its newest rules:

    curl -fsSL https://raw.githubusercontent.com/gitleaks/gitleaks/master/config/gitleaks.toml -o gitleaks.toml
    uv run python -m kit.keys gitleaks.toml COMMIT

Beside them stands what no list of forms can have: whatever is written behind a name such as `password`. Nothing here
ever hands back what it found, only where and what it looks like.
"""

from __future__ import annotations

import base64
import json
import math
import re
import sys
import tomllib
import warnings
from collections import Counter
from functools import lru_cache
from pathlib import Path

KEPT = Path(__file__).with_name("keys.json")
# A name that says that a secret comes behind it. "keyword" and "author" are none.
NAME = r"[\w.-]{0,60}?(?:passw(?:or)?d|passwort|passcode|pass[ _-]?phrase|pwd|secret|token(?!iz)|key(?!word|board|frame|note|error)|cookie|auth(?!or(?!iz))|credential|session(?!s)|signature|bearer)[\w.-]{0,60}"
NAMED = re.compile(rf"(?i)(?<![\w.-]){NAME}[\"'\]`]*\s*(?:=>|:=|[:=]|\bis\b|\bwas\b)\s*(?:(?:bearer|basic)\s+)?(?:[brf]{{0,2}}(?P<q>[\"'`])(?P<quoted>(?:(?!(?P=q)).)+)(?P=q)|(?P<bare>[^\s\"'`,;(){{}}\[\]<>]++)(?!\s*[(\[]))")
OWN = (
    ("a private key", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY")),
    ("a name with its password", re.compile(r"(?i)(?<![\w-])(?:-u|--user)[ =]?[\"']?[^\s\"':]+:[^\s\"'@]{3,}|//[^\s/:@]+:[^\s/@]+@|(?<![\w/:.-])[\w.-]+:(?!//)[^\s:/@]{4,}@[\w-]+\.[a-z]{2,}")),
    ("a long number in hex", re.compile(r"(?i)(?<![\w-])[0-9a-f]{32,}(?![\w-])")),
    ("a Google sign-in", re.compile(r"(?<![\w/])[14]/(?:/)?0[\w-]{10,}|(?<!\w)GOCSPX-[\w-]{8,}|(?<!\w)ya29\.[\w-]{10,}")),
    ("a sign-in code", re.compile(r"(?i)(?<!exit )(?<!error )(?<!status )(?<!return )(?<!zip )(?<!answer )\b(?:pin|code|otp)\b(?:\s+(?:is|was)\b|\s*[:=])\s*\d{4,8}(?!\d)|\b(?:code|enter|type)\W+(?:is\W+|this\W+)?(?-i:[A-Z0-9]{4}-[A-Z0-9]{4})(?![\w-])|(?-i:(?<![\w-])(?=[A-Z]*\d)(?=\d*[A-Z])[A-Z0-9]{4}-(?=[A-Z]*\d)(?=\d*[A-Z])[A-Z0-9]{4}(?![\w-]))")),
    ("an app password", re.compile(r"(?i)\bpassword\W{1,3}(?:is\W+)?(?-i:[a-z]{4} [a-z]{4} [a-z]{4} [a-z]{4})\b")),
    ("a SendGrid key", re.compile(r"(?<!\w)SG\.[\w.-]{16,}")),
)
COMMIT = re.compile(r"(?i)(?:\b(?:commit|sha|sha1|sha256|revision|tree|blob|digest|checksum|fingerprint|md5|etag|hash)\b|/commit/|@)\W{0,4}$")
# Letters and digits mixed, with nothing that a name in a program has between them: it may be a key, and may be none.
MIXED = re.compile(r"(?<![\w/+.=-])(?=[A-Za-z]*\d)(?=\d*[A-Za-z])(?=(?:[A-Za-z]*\d){3})[A-Za-z0-9]{16,}(?![\w/+=-])")


def _flags_inside(pattern: str) -> str:
    """Go takes `(?i)` in the middle of a pattern, for the rest of its group. Python wants that as a group of its own."""
    pattern = pattern.replace(r"\z", r"\Z")
    while found := re.search(r"(?<!\\)\(\?([a-z]+)\)", pattern[1:]):
        at, end, depth, inside = found.start() + 1, found.end() + 1, 0, False
        stop = len(pattern)
        i = end
        while i < len(pattern):
            c = pattern[i]
            if c == "\\":
                i += 2
                continue
            if inside:
                inside = c != "]"
            elif c == "[":
                inside = True
                if pattern[i + 1:i + 2] == "]" or pattern[i + 1:i + 3] == "^]":
                    i += 1 + (pattern[i + 1] == "^")
            elif c == "(":
                depth += 1
            elif c == ")":
                if not depth:
                    stop = i
                    break
                depth -= 1
            i += 1
        pattern = f"{pattern[:at]}(?{found[1]}:{pattern[end:stop]}){pattern[stop:]}"
    return pattern


def take_in(source: Path, commit: str) -> int:
    """Make kit/keys.json out of gitleaks' own file."""
    given = tomllib.loads(source.read_text(encoding="utf-8"))
    rules, words = [], []
    for rule in given["rules"]:
        if "regex" not in rule:  # it goes by the name of a file alone
            continue
        if rule["id"] == "generic-api-key":  # `named` does this one, with the words a church's text has
            words = next(a["stopwords"] for a in rule["allowlists"] if "stopwords" in a)
            continue
        pattern = _flags_inside(rule["regex"])
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            re.compile(pattern)  # one that cannot be read stops this, and is looked at
        rules.append({"id": rule["id"], "regex": pattern, "keywords": rule.get("keywords", []), **({"entropy": rule["entropy"]} if "entropy" in rule else {}),
                      **({"group": rule["secretGroup"]} if "secretGroup" in rule else {})})
    plain = sorted({w for w in words if re.fullmatch(r"[a-z]{3,}", w)})
    KEPT.write_text(json.dumps({"from": f"https://github.com/gitleaks/gitleaks, config/gitleaks.toml at {commit}", "licence": "MIT License. Copyright (c) 2019 Zachary Rice. " + _MIT, "rules": rules, "words": plain},
                               ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return len(rules)


_MIT = ("Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the \"Software\"), to deal in the Software without restriction, including without "
        "limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following "
        "conditions: The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software. THE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS "
        "OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES "
        "OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.")


@lru_cache(maxsize=1)
def _held() -> dict:
    return json.loads(KEPT.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _rules() -> list[tuple]:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return [(rule["id"], re.compile(rule["regex"]), [k.lower() for k in rule["keywords"]], rule.get("entropy", 0), rule.get("group", 0)) for rule in _held()["rules"]]


def words() -> frozenset[str]:
    """Words of programs, which gitleaks takes for no key."""
    return frozenset(_held()["words"])


def entropy(text: str) -> float:
    return -sum(n / len(text) * math.log2(n / len(text)) for n in Counter(text).values()) if text else 0.0


def _is_plain(value: str, plain) -> bool:
    """Whether a value is made of words and is no secret: "sermon_bounds", "custom.github-sermons". "hunter2" is one."""
    if re.search(r"[A-Za-z]\d|\d[A-Za-z]", value):
        return False
    parts = [p.lower() for p in re.findall(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])|\d+", value)]
    return all(p.isdigit() and len(p) < 4 or p in plain for p in parts)


def find(text: str, own=(), plain=frozenset(), code: bool = False) -> list[tuple[int, int, str]]:
    """Where something like a key is, as (beginning, end, what it is like). `own` are keys that are known by their very
    letters; `plain` are ordinary words. In code, what is behind a name counts only where it is written out in quotes."""
    found: list[tuple[int, int, str]] = []
    low = text.lower()
    for name, pattern, keywords, least, group in _rules():
        if keywords and not any(k in low for k in keywords):
            continue
        for m in pattern.finditer(text):
            value = m[group or (1 if pattern.groups and m[1] else 0)]
            if not least or entropy(value) >= least:
                found.append((m.start(), m.end(), f"what looks like a key ({name})"))
    for what, pattern in OWN:
        for m in pattern.finditer(text):
            if what == "a long number in hex" and len(m[0]) in (32, 40, 64) and COMMIT.search(text[max(0, m.start() - 24):m.start()]):
                continue
            found.append((m.start(), m.end(), f"what looks like {what}"))
    from .check import PRIVATE

    for what, pattern in PRIVATE[:2]:
        found += [(m.start(), m.end(), f"what looks like {what.removeprefix('what looks like ')}") for m in pattern.finditer(text) if not code or m[0][-1] not in "([" and not re.search(r"[:=]\s*[\w.]+\($", text[m.start():m.end() + 1])]
    for m in NAMED.finditer(text):
        value = m["quoted"] or m["bare"] or ""
        header = re.match(r"[\w.]*-[\w.-]*\s*:|(?i:cookie|authorization)\s*:", m[0]) is not None or text[max(0, m.start() - 1):m.start()] in ("?", "&")  # no name in a program has a hyphen
        if code and not m["quoted"] and not header or len(value) < 6 or " " in value or re.search(r"\$\{|\{\w*\}|^\$|^%\w+%$|^https?://[^?@]*$|^\d{4}-\d\d-\d\d|^oauth2?$", value):  # a link has a look of its own
            continue
        if not _is_plain(value.rstrip(".:"), plain):
            found.append((m.start(), m.end(), "what stands behind a name like \"password\" or \"token\""))
    # A key of this machine's, also broken over lines, or as base64.
    tight, at = [], []
    for i, c in enumerate(text):
        if not c.isspace():
            tight.append(c)
            at.append(i)
    joined = "".join(tight)
    for key in own:
        forms = {re.sub(r"\s", "", key)} if len(key) >= 6 else set()
        if len(key) >= 8:
            forms |= {base64.b64encode(key.encode()).decode().rstrip("=")}
        for form in filter(None, forms):
            start = joined.find(form)
            if start >= 0:
                found.append((at[start], at[start + len(form) - 1] + 1, "a key of this machine's"))
        if len(key) < 6 and (m := re.search(rf"(?<!\w){re.escape(key)}(?!\w)", text)):
            found.append((m.start(), m.end(), "a key of this machine's"))
    return sorted(set(found))


if __name__ == "__main__":
    print(f"{take_in(Path(sys.argv[1]), sys.argv[2])} rules are in {KEPT.name}")
