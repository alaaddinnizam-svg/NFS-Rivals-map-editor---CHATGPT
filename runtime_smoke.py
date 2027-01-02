import os
import sys
import importlib.util
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QPushButton, QLabel, QSplitter, QTabWidget

source_path = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(source_path.parent))
spec = importlib.util.spec_from_file_location("rivals_desktop_app_smoke", source_path)
if spec is None or spec.loader is None:
    raise RuntimeError("Unable to load desktop_app.py")
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)

app = QApplication.instance() or QApplication(["NFS Rivals World Builder smoke test"])
window = module.WorldBuilder()
window.show()
app.processEvents()

checks = []
def check(name, condition, detail=""):
    if not condition:
        raise AssertionError(f"FAIL {name}: {detail}")
    checks.append(name)
    print(f"PASS {len(checks)}: {name}" + (f" — {detail}" if detail else ""))

check("Main window is visible", window.isVisible(), f"visible={window.isVisible()}")
central = window.centralWidget()
check("Central widget is installed", central is not None)
check("Central widget has a layout", central.layout() is not None)
check("Menu bar contains menus", len(window.menuBar().actions()) >= 3, f"menus={len(window.menuBar().actions())}")
check("Toolbar is visible and populated", window.toolbar.isVisible() and len(window.toolbar.actions()) >= 8,
      f"visible={window.toolbar.isVisible()}, actions={len(window.toolbar.actions())}")
check("Three-panel splitter exists", len(window.findChildren(QSplitter)) >= 1)
check("Asset browser and inspector tabs exist", window.tabs.count() >= 3, f"tabs={window.tabs.count()}")
check("3D startup placeholder is visible", window.viewport_message.isVisible() and window.btn_start_3d.isVisible())
check("Buttons and labels were created", len(window.findChildren(QPushButton)) >= 10 and len(window.findChildren(QLabel)) >= 8,
      f"buttons={len(window.findChildren(QPushButton))}, labels={len(window.findChildren(QLabel))}")
check("Activity log and status bar exist", window.log_box.isVisible() and window.statusBar().isVisible())

shot = Path("qt_startup_smoke.png")
pixmap = window.grab()
check("Window produced a non-null Qt frame", not pixmap.isNull())
check("Window frame saved", pixmap.save(str(shot)), str(shot))

try:
    from PIL import Image
    im = Image.open(shot).convert("RGB")
    colors = im.getcolors(maxcolors=1_000_000)
    unique = len(colors) if colors else 1_000_000
    total = im.width * im.height
    near_black = sum(1 for p in im.getdata() if max(p) < 8)
    ratio = near_black / max(total, 1)
    check("Rendered frame contains multiple UI colors", unique > 40, f"unique_colors={unique}")
    check("Rendered frame is not an all-black client area", ratio < 0.95, f"near_black_pixel_ratio={ratio:.3f}")
except ImportError:
    print("NOTE: Pillow unavailable; widget visibility checks still completed.")

print(f"ALL {len(checks)} QT STARTUP CHECKS PASSED")
window.close()
app.processEvents()
