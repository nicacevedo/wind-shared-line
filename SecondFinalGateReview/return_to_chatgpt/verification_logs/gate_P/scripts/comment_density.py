"""Per-file: code lines, module docstring, defs/classes with docstrings, '#' comment lines (excl. noqa-only)."""
import ast, io, sys, tokenize
for path in sys.argv[1:]:
    src = open(path).read()
    tree = ast.parse(src)
    defs = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
    withdoc = sum(1 for n in defs if ast.get_docstring(n))
    mod = ast.get_docstring(tree)
    comments = [t.string for t in tokenize.generate_tokens(io.StringIO(src).readline) if t.type == tokenize.COMMENT]
    real = [c for c in comments if not c.lstrip('# ').startswith('noqa')]
    lines = len(src.splitlines())
    print(f"{path.split('Wargame_Prototype/')[-1]:70s} lines={lines:4d} module_doc={'yes(' + str(len(mod.splitlines())) + ' lines)' if mod else 'no':14s} defs={len(defs):3d} defs_with_doc={withdoc:3d} comment_lines={len(real):3d}")
