"""docs/under-the-hood says what is so: what is printed there is what comes out, and what is named there is in the code (tests/hood)."""

import ast
import os
import re
from concurrent.futures import ThreadPoolExecutor

import pytest

from tests.hood import run as hood

PAGES = sorted(hood.PAGES.rglob("*.md"))
NAMES = [page.relative_to(hood.PAGES).as_posix() for page in PAGES]
CODE = re.compile(r"^(?:```|~~~).*?^(?:```|~~~)[ \t]*$", re.S | re.M)
ENDS = {"py", "toml", "json", "md", "yaml", "yml", "png", "cmd", "txt", "sh", "typ", "lock"}


@pytest.fixture(scope="module")
def outcomes(request):
    """Every page that is asked for, run a few at a time."""
    wanted = {item.callspec.params["name"] for item in request.session.items if getattr(item, "callspec", None) and item.function is test_what_a_page_says_comes_out_does}

    def one(name):
        try:
            return hood.differs(hood.PAGES / name)
        except Exception as wrong:
            return f"{type(wrong).__name__}: {wrong}"

    with ThreadPoolExecutor(4) as pool:
        return dict(zip(sorted(wanted), pool.map(one, sorted(wanted))))


@pytest.mark.skipif(os.name == "nt", reason="the pages show sh")
@pytest.mark.parametrize("name", NAMES)
def test_what_a_page_says_comes_out_does(name, outcomes):
    assert not outcomes[name], f"{name}. To put in what comes out: uv run python -m tests.hood --write docs/under-the-hood/{name}\n{outcomes[name]}"


def _in_the_code() -> dict[str, set[str]]:
    """What each file of kit/ has at its top, and what its classes have."""
    out = {}
    for file in (hood.REPO / "kit").glob("*.py"):
        names = set()

        def take(body, front=""):
            for node in body:
                if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)):
                    names.add(front + node.name)
                    if isinstance(node, ast.ClassDef):
                        take(node.body, f"{front}{node.name}.")
                elif isinstance(node, (ast.Assign, ast.AnnAssign)):
                    for target in node.targets if isinstance(node, ast.Assign) else [node.target]:
                        names.update(front + n.id for n in ast.walk(target) if isinstance(n, ast.Name))
                elif isinstance(node, (ast.If, ast.Try)):
                    take(node.body, front)

        take(ast.parse(file.read_text(encoding="utf-8")).body)
        out[file.stem] = names
    return out


def test_every_file_and_function_a_page_names_is_there():
    code, wrong = _in_the_code(), []
    for page, name in zip(PAGES, NAMES):
        for span in re.findall(r"`([^`\n]+)`", CODE.sub("", page.read_text(encoding="utf-8"))):
            if re.fullmatch(r"(?:kit|tools|providers|contracts|checks|docs|tests|\.github|flows/examples)/[a-z0-9_./-]*", span):
                if not (hood.REPO / span).exists():
                    wrong.append(f"{name}: {span} is not there")
            elif (found := re.fullmatch(r"([a-z_0-9]+)\.([A-Za-z_][\w.]*)(?:\(\))?", span)) and found[1] in code and found[2] not in ENDS | {"ID", "NAME", "PLACE"} and found[2] not in code[found[1]]:
                wrong.append(f"{name}: kit/{found[1]}.py has no {found[2]}")
    assert wrong == []


def test_every_page_says_who_makes_sure_of_what():
    head = "| What the code makes sure of | What the kit only asks of the agent | What nobody checks |"
    assert [name for page, name in zip(PAGES, NAMES) if head not in page.read_text(encoding="utf-8")] == []


def test_every_page_is_in_the_list():
    assert hood.INDEX.read_text(encoding="utf-8") == hood.index(), "run `uv run python -m tests.hood --index`"


def test_every_command_and_provider_has_its_page():
    from kit.cli import commands
    from kit import providers

    known = next(a for a in commands()._actions if a.dest == "command").choices
    lacking = [f"commands/{c}.md" for c in known if f"commands/{c}.md" not in NAMES] + [f"providers/{p}.md" for p in providers.every() if f"providers/{p}.md" not in NAMES]
    assert lacking == []
