"""Compare the tables and code blocks of README.md and docs/ with the source.

It reads the files as text and as syntax trees. It imports no package and it
does not run the code blocks.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8")
         for p in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]}
errors = []
compared = []


def check(ok, message):
    if not ok:
        errors.append(message)


def parse(path):
    return ast.parse((ROOT / path).read_text(encoding="utf-8"))


source = parse("ovos_chromadb_embeddings/__init__.py")
cls = next(n for n in source.body if isinstance(n, ast.ClassDef) and n.name == "ChromaEmbeddingsDB")
methods = {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)}


def params(func):
    """[(name, has_default, default)] without self."""
    args = func.args.args[1:]
    defaults = [None] * (len(args) - len(func.args.defaults)) + func.args.defaults
    return [(a.arg, d is not None, ast.literal_eval(d) if d is not None else None)
            for a, d in zip(args, defaults)]


def config_keys():
    keys = {}
    for node in ast.walk(methods["__init__"]):
        if isinstance(node, ast.Call) and ast.unparse(node.func) == "self.config.get":
            keys[node.args[0].value] = ast.literal_eval(node.args[1])
        elif isinstance(node, ast.Subscript) and ast.unparse(node.value) == "self.config":
            keys.setdefault(node.slice.value, None)
    return keys


KEYS = config_keys()
PUBLIC = {name: params(f) for name, f in methods.items() if not name.startswith("_")}

with open(ROOT / "pyproject.toml", "rb") as handle:
    groups = tomllib.load(handle)["project"]["entry-points"]
entry_points = [(group, name, target) for group, items in groups.items() for name, target in items.items()]
ENTRY_NAME = entry_points[0][1]


def tables(text):
    """Yield (header, rows) for each markdown table."""
    block = []
    for line in [*text.splitlines(), ""]:
        if line.startswith("|"):
            block.append([c.strip() for c in line.strip("|").split("|")])
        elif block:
            yield block[0], block[2:]
            block = []


def shown(default):
    if default is None:
        return "none"
    return f'`"{default}"`' if isinstance(default, str) else f"`{default}`"


def signature(name):
    parts = [f"{n}={d!r}" if has else n for n, has, d in PUBLIC[name]]
    return f"`{name}({', '.join(parts)})`"


found = {"keys": set(), "methods": set(), "entry": set()}
for page, text in PAGES.items():
    for header, rows in tables(text):
        if header[:2] == ["Key", "Default"]:
            found["keys"].add(page)
            doc = {r[0].strip("`"): r[1] for r in rows}
            check(doc == {k: shown(v) for k, v in KEYS.items()}, f"{page}: config table {doc} != source {KEYS}")
            compared.append(f"{page}: {len(doc)} config keys and defaults")
        elif header[0] == "Method":
            found["methods"].add(page)
            doc = sorted(r[0] for r in rows)
            want = sorted(signature(n) for n in PUBLIC)
            check(doc == want, f"{page}: method table differs: {sorted(set(doc) ^ set(want))}")
            compared.append(f"{page}: {len(doc)} method signatures")
        elif header[0] == "Entry point group":
            found["entry"].add(page)
            doc = [tuple(c.strip("`") for c in r) for r in rows]
            check(doc == entry_points, f"{page}: entry points {doc} != pyproject {entry_points}")
            compared.append(f"{page}: {len(doc)} entry point")

check({"README.md", "docs/configuration.md"} <= found["keys"], "a config key table is missing")
check("docs/usage.md" in found["methods"], "the method table is missing")
check("README.md" in found["entry"], "the entry point table is missing")


def bind(page, call, name):
    want = PUBLIC[name]
    names = [n for n, _, _ in want]
    given = set(names[:len(call.args)]) | {k.arg for k in call.keywords}
    check(len(call.args) <= len(names), f"{page}: too many arguments for {name}")
    check(given <= set(names), f"{page}: unknown argument for {name}: {given - set(names)}")
    missing = {n for n, has, _ in want if not has} - given
    check(not missing, f"{page}: {name} misses {missing}")


blocks = calls = 0
for page, text in PAGES.items():
    for code in re.findall(r"^```python\n(.*?)^```", text, re.S | re.M):
        blocks += 1
        for node in ast.walk(ast.parse(code)):
            if not isinstance(node, ast.Call):
                continue
            func = ast.unparse(node.func)
            if func.startswith("db."):
                name = func[3:]
                check(name in PUBLIC, f"{page}: no public method {name}")
                if name in PUBLIC:
                    bind(page, node, name)
                    calls += 1
            elif func in ("ChromaEmbeddingsDB", "store_class"):
                for kw in node.keywords:
                    check(kw.arg == "config", f"{page}: unknown constructor argument {kw.arg}")
                    if isinstance(kw.value, ast.Dict):
                        used = {k.value for k in kw.value.keys}
                        check(used <= set(KEYS), f"{page}: unknown config key {used - set(KEYS)}")
            elif func == "load_embeddings_db_plugin":
                check(node.args[0].value == ENTRY_NAME, f"{page}: wrong entry point name")
    for code in re.findall(r"^```json\n(.*?)^```", text, re.S | re.M):
        blocks += 1
        for value in json.loads(code).values():
            if isinstance(value, dict):
                check(value.get("embeddings_db_plugin") == ENTRY_NAME, f"{page}: wrong entry point name in JSON")
                used = set(value.get("embeddings_db_config", {}))
                check(used <= set(KEYS), f"{page}: unknown config key in JSON {used - set(KEYS)}")
compared.append(f"{blocks} code blocks parsed, {calls} method calls bound to signatures (not run)")

configuration = PAGES["docs/configuration.md"]
metric = next(n.value.value for n in ast.walk(methods["_get_or_create_collection"])
              if isinstance(n, ast.Assign) and "hnsw:space" in ast.unparse(n.targets[0]))
check(f"uses `{metric}` when" in configuration, f"configuration.md: default metric is not `{metric}`")
check(f"default collection with `{metric}`" in configuration, f"configuration.md: default collection is not `{metric}`")
compared.append(f"default distance metric {metric}")


def vectors(tree):
    return [(n.args[0].value, ast.literal_eval(n.args[1].args[0]))
            for n in ast.walk(tree)
            if isinstance(n, ast.Call) and ast.unparse(n.func) == "db.add_embeddings"]


quickstart = parse("examples/quickstart.py")
expected = next(n.test.comparators[0].value for n in ast.walk(quickstart)
                if isinstance(n, ast.Assert) and ast.unparse(n.test.left) == "results[0][0]")
example = re.search(r"^## Example\n.*?^```python\n(.*?)^```", PAGES["README.md"], re.S | re.M).group(1)
check(vectors(ast.parse(example)) == vectors(quickstart), "README example vectors differ from examples/quickstart.py")
check(f"print(results[0][0])  # {expected}\n" in example, f"README example must show # {expected}")
compared.append(f"README example against examples/quickstart.py ({len(vectors(quickstart))} vectors, {expected})")

listed = set(re.findall(r"^\| \[[^\]]+\]\(([a-z_-]+\.md)\)", PAGES["docs/index.md"], re.M))
pages = {p.removeprefix("docs/") for p in PAGES if p.startswith("docs/")} - {"index.md"}
check(listed == pages, f"docs/index.md lists {listed}, docs/ holds {pages}")
compared.append(f"docs/index.md: {len(listed)} pages")

for line in compared:
    print("compared", line)
for line in errors:
    print("DIFFERENT", line)
print(f"pages: {len(PAGES)}, differences: {len(errors)}")
sys.exit(1 if errors else 0)
