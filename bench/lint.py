"""Static checks on a submission before anything runs. Trusted code, outside the sandbox.

    (called by bench/check.py) lint(path) returns {"ok": bool, "errors": [...]} and exits 1 when not ok

The sandbox is the security boundary (no network, no secrets, read-only, only past years mounted).
This lint is about honesty and reviewability: a forecast must come from a method, written as code a
person can read, not from numbers typed in. The data is public, so the scored years are knowable;
these rules make pasting them in hard to hide, and a person reviews every merge on top.
"""
import ast, json, pathlib, sys

ALLOWED_IMPORTS = {"numpy", "scipy", "pandas", "sklearn", "math", "statistics", "itertools", "functools",
                   "collections", "dataclasses", "typing", "warnings", "operator", "bisect", "heapq"}
BANNED_NAMES = {"eval", "exec", "compile", "open", "__import__", "input", "breakpoint", "globals", "locals",
                "vars", "memoryview", "exit", "quit", "help", "getattr", "setattr", "delattr", "hasattr"}
# file and network I/O through the allowed libraries (np.load, pd.read_csv, ...): nothing to read in the
# sandbox anyway, but a submission that tries is not one we want to merge
BANNED_ATTR_PREFIXES = ("read_", "load", "save", "to_csv", "to_pickle", "to_parquet", "tofile", "fromfile",
                        "fromregex", "genfromtxt", "loadtxt", "savetxt", "DataSource", "memmap", "ctypeslib",
                        "frombuffer", "fromstring", "testing", "f2py", "distutils")
MAX_KB, MAX_STR, MAX_LITERAL_SEQ, MAX_NUMBERS, MIN_DOC = 40, 300, 64, 600, 200


def lint(path, entry="forecast"):
    errors = []
    p = pathlib.Path(path)
    raw = p.read_bytes()
    if len(raw) > MAX_KB * 1024:
        errors.append(f"file is {len(raw) // 1024} KB; the limit is {MAX_KB} KB")
    try:
        src = raw.decode("utf-8")
        tree = ast.parse(src, filename=p.name)
    except (UnicodeDecodeError, SyntaxError) as e:
        return {"ok": False, "errors": [f"not valid UTF-8 Python: {e}"]}
    doc = ast.get_docstring(tree) or ""
    if len(doc.strip()) < MIN_DOC:
        errors.append(f"the module docstring must describe the method in at least {MIN_DOC} characters (what it fits, "
                      "how it extrapolates, any references)")
    top = {n.name for n in tree.body if isinstance(n, (ast.FunctionDef,))}
    if entry not in top:
        errors.append("no top-level def " + ("predict(train, target)" if entry == "predict" else "forecast(history, horizon)"))
    doc_nodes = {id(n.body[0].value) for n in ast.walk(tree)
                 if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and n.body
                 and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
    numbers = 0
    for n in ast.walk(tree):
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            if isinstance(n, ast.ImportFrom) and n.level:
                errors.append(f"line {n.lineno}: relative imports are not allowed")
                continue
            mods = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or ""]
            for m in mods:
                if m.split(".")[0] not in ALLOWED_IMPORTS:
                    errors.append(f"line {n.lineno}: import {m} is not allowed (allowed: {', '.join(sorted(ALLOWED_IMPORTS))})")
            for a in n.names:
                if any(a.name.startswith(b) for b in BANNED_ATTR_PREFIXES):
                    errors.append(f"line {n.lineno}: importing {a.name} is not allowed (file or network I/O)")
        elif isinstance(n, ast.Name) and n.id in BANNED_NAMES:
            errors.append(f"line {n.lineno}: {n.id} is not allowed")
        elif isinstance(n, ast.Attribute):
            if n.attr.startswith("__") and n.attr.endswith("__"):
                errors.append(f"line {n.lineno}: dunder attribute .{n.attr} is not allowed")
            elif n.attr.startswith(BANNED_ATTR_PREFIXES):
                errors.append(f"line {n.lineno}: .{n.attr} is not allowed (file or network I/O)")
        elif isinstance(n, (ast.AsyncFunctionDef, ast.Await, ast.Global, ast.Nonlocal)):
            errors.append(f"line {n.lineno}: {type(n).__name__} is not allowed")
        elif isinstance(n, ast.Constant):
            if isinstance(n.value, (str, bytes)) and len(n.value) > MAX_STR and id(n) not in doc_nodes:
                errors.append(f"line {n.lineno}: a {len(n.value)}-character string literal; the limit is {MAX_STR}")
            elif isinstance(n.value, (int, float, complex)) and not isinstance(n.value, bool):
                numbers += 1
        elif isinstance(n, (ast.List, ast.Tuple, ast.Set, ast.Dict)):
            elts = n.values if isinstance(n, ast.Dict) else n.elts
            if sum(isinstance(e, (ast.Constant, ast.UnaryOp)) for e in elts) > MAX_LITERAL_SEQ:
                errors.append(f"line {n.lineno}: a literal with more than {MAX_LITERAL_SEQ} numbers; "
                              "parameters must be estimated from history, not typed in")
    if numbers > MAX_NUMBERS:
        errors.append(f"{numbers} numeric literals in the file; the limit is {MAX_NUMBERS}")
    return {"ok": not errors, "errors": errors[:30]}


if __name__ == "__main__":
    r = lint(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "forecast")
    print(json.dumps(r, indent=2))
    sys.exit(0 if r["ok"] else 1)
