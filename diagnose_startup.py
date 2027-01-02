import ast
import sys
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')

path = Path(sys.argv[1])
source = path.read_text(encoding="utf-8")
tree = ast.parse(source, filename=str(path))
lines = source.splitlines()

print("=== TOP-LEVEL IMPORTS ===")
for line in lines[:114]:
    if line.startswith(("import ", "from ")):
        print(line)

print("=== SOURCE METADATA ===")
for line in lines:
    if line.startswith("APP_VERSION"):
        print(line)
        break

def show_node(node, label):
    print(f"\\n=== {label} (lines {node.lineno}-{getattr(node, 'end_lineno', node.lineno)}) ===")
    print("\\n".join(lines[node.lineno-1:getattr(node, "end_lineno", node.lineno)]))

for node in tree.body:
    if isinstance(node, ast.ClassDef):
        print("CLASS:", node.name, "line", node.lineno)
        if node.name.lower() in {"worldbuilder", "mainwindow"}:
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name in {
                    "__init__", "_build_ui", "_build_menus", "_setup_viewport", "log", "closeEvent"
                }:
                    show_node(item, f"{node.name}.{item.name}")
    elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in {"main", "run_app"}:
        show_node(node, node.name)

print("\\n=== CENTRAL-WINDOW / SHOW / LAYOUT CALLS ===")
needles = (
    "setCentralWidget", "QMainWindow", "QApplication(", ".show()", "setLayout(",
    "QSplitter(", "QVBoxLayout(", "QHBoxLayout(", "QTimer.singleShot",
    "QtInteractor(", "QWidget(", "setStyleSheet"
)
for i, line in enumerate(lines, 1):
    if any(n in line for n in needles):
        print(f"{i}: {line.strip()}")

print("\\n=== AST / SYNTAX CHECK ===")
compile(source, str(path), "exec")
print("PASS: compile()")
print("PASS: AST parse")
