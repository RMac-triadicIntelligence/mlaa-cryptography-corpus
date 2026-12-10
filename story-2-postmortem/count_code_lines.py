import sys, io, tokenize, ast
def code_lines(path):
    src = open(path, encoding="utf-8").read()
    doc = set()
    tree = ast.parse(src)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and node.body and isinstance(node.body[0], ast.Expr) and isinstance(getattr(node.body[0], "value", None), ast.Constant) and isinstance(node.body[0].value.value, str):
            doc.update(range(node.body[0].lineno, node.body[0].end_lineno + 1))
    n = 0
    for i, line in enumerate(src.split("\n"), 1):
        s = line.strip()
        if s and not s.startswith("#") and i not in doc:
            n += 1
    return n
for p in sys.argv[1:]:
    print(f"{code_lines(p):5d} code lines  {sum(1 for _ in open(p)):5d} total  {p}")
