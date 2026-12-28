from pathlib import Path
import sys

p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

def rep(old, new, name):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"{name}: expected 1 match, found {n}")
    s = s.replace(old, new, 1)

rep(
    "import numpy as np\nimport pyvista as pv\nimport trimesh\nfrom PIL import Image\n",
    """from PIL import Image

# Delay VTK/PyVista until the user explicitly starts the 3D viewport.
np = None
pv = None
trimesh = None

def _load_3d_backend():
    global np, pv, trimesh
    if np is None:
        import numpy as _numpy
        np = _numpy
    if pv is None:
        import pyvista as _pyvista
        pv = _pyvista
    if trimesh is None:
        import trimesh as _trimesh
        trimesh = _trimesh
""",
    "lazy VTK imports",
)
rep("from PySide6.QtCore import Qt, QThread, Signal, QSettings, QUrl, QTimer\n",
    "from PySide6.QtCore import Qt, QThread, Signal, QSettings, QUrl\n", "remove timer")
rep("APP_VERSION = 'Portable Windows Desktop 1.2'",
    "APP_VERSION = 'Portable Windows Desktop 1.3'", "version")
rep(
    "        self._set_status('Window ready. Initializing the 3D viewport…')\n        # Build the native VTK widget after the window has been shown. This keeps\n        # the desktop UI responsive and visible while the 3D renderer initializes.\n        QTimer.singleShot(350, self._setup_viewport)\n",
    "        self._set_status('Ready. Choose your Rivals installation folder to begin.')\n        self.log('Safe startup: the 3D backend is paused. Click Start 3D viewport when ready.')\n",
    "disable automatic viewport startup",
)
rep(
    "        self.viewport_message = QLabel('Initializing 3D viewport…\\n\\nThe editor panels are ready. The 3D renderer will appear shortly.')\n        self.viewport_message.setAlignment(Qt.AlignCenter)\n        self.viewport_message.setStyleSheet('background:#0b1118;color:#b7c6d8;font-size:12pt;padding:30px;')\n        self.viewport_layout.addWidget(self.viewport_message)\n        splitter.addWidget(self.viewport_host)\n",
    "        self.viewport_message = QLabel('3D viewport is paused during startup.\\n\\nThe editor interface is ready. Start the renderer only when you need the 3D scene.')\n        self.viewport_message.setAlignment(Qt.AlignCenter)\n        self.viewport_message.setWordWrap(True)\n        self.viewport_message.setStyleSheet('background:#0b1118;color:#b7c6d8;font-size:12pt;padding:30px;')\n        self.viewport_layout.addWidget(self.viewport_message)\n        self.btn_start_3d = QPushButton('Start 3D viewport')\n        self.btn_start_3d.setMinimumHeight(42)\n        self.btn_start_3d.setStyleSheet('QPushButton{background:#315578;border:1px solid #73b6f5;border-radius:6px;padding:10px 18px;font-weight:600;}')\n        self.btn_start_3d.clicked.connect(self._setup_viewport)\n        self.viewport_layout.addWidget(self.btn_start_3d)\n        splitter.addWidget(self.viewport_host)\n",
    "visible manual start button",
)
rep(
    "        try:\n            # Import the Qt/VTK bridge lazily, after the main window is visible.\n            from pyvistaqt import QtInteractor\n",
    "        try:\n            # Load native rendering libraries only after an explicit user action.\n            _load_3d_backend()\n            from pyvistaqt import QtInteractor\n",
    "lazy renderer initialization",
)
rep(
    "            if self.viewport_message is not None:\n                self.viewport_message.hide()\n                self.viewport_message.deleteLater()\n                self.viewport_message = None\n",
    "            if self.viewport_message is not None:\n                self.viewport_message.hide()\n            if hasattr(self, 'btn_start_3d'):\n                self.btn_start_3d.hide()\n",
    "hide placeholder on success",
)
rep(
    "            if self.viewport_message is not None:\n                self.viewport_message.setText(\n                    'The 3D viewport could not initialize.\\n\\n'\n                    f'{type(exc).__name__}: {exc}\\n\\n'\n                    'The asset browser and project tools are still available. '\n                    'Check your graphics drivers and the startup log.'\n                )\n            self._set_status('3D viewport unavailable; see the activity log for details.')\n",
    "            if self.viewport_message is not None:\n                self.viewport_message.setText(\n                    'The 3D viewport could not initialize.\\n\\n'\n                    f'{type(exc).__name__}: {exc}\\n\\n'\n                    'The rest of the desktop interface is still available. Check the activity log and graphics drivers, then retry.'\n                )\n            if hasattr(self, 'btn_start_3d'):\n                self.btn_start_3d.setText('Retry 3D viewport')\n                self.btn_start_3d.show()\n            self._set_status('3D viewport unavailable; see the activity log for details.')\n",
    "renderer fallback text",
)
rep(
    "    def log(self, text: str):\n        self.log_box.appendPlainText(str(text))\n\n    def show_folder_help(self):\n",
    "    def log(self, text: str):\n        self.log_box.appendPlainText(str(text))\n\n    def _require_viewport(self, feature: str = 'This operation') -> bool:\n        if self.plotter is not None:\n            return True\n        message = f'{feature} needs the 3D viewport. Click Start 3D viewport in the centre panel first.'\n        self._set_status(message)\n        QMessageBox.information(self, 'Start the 3D viewport', message)\n        return False\n\n    def show_folder_help(self):\n",
    "viewport guard",
)
rep("    def set_tool(self, key: str):\n        self.active_tool = key\n",
    "    def set_tool(self, key: str):\n        if not self._require_viewport('Map editing tools'):\n            return\n        self.active_tool = key\n", "tool guard")
rep(
    "    def import_world_package_dialog(self):\n        start = self.export_root or str(Path.home())\n",
    "    def import_world_package_dialog(self):\n        if not self._require_viewport('World package import'):\n            return\n        start = self.export_root or str(Path.home())\n",
    "world package guard",
)
rep(
    "    def import_heightmap_dialog(self):\n        path, _ = QFileDialog.getOpenFileName(\n",
    "    def import_heightmap_dialog(self):\n        if not self._require_viewport('Terrain import'):\n            return\n        path, _ = QFileDialog.getOpenFileName(\n",
    "heightmap dialog guard",
)
rep(
    "    def import_model_dialog(self):\n        path, _ = QFileDialog.getOpenFileName(\n",
    "    def import_model_dialog(self):\n        if not self._require_viewport('Model import'):\n            return\n        path, _ = QFileDialog.getOpenFileName(\n",
    "model dialog guard",
)
rep(
    "    def import_model(self, path: str, position=(0, 0, 0), saved: dict | None = None):\n        try:\n",
    "    def import_model(self, path: str, position=(0, 0, 0), saved: dict | None = None):\n        if not self._require_viewport('Model import'):\n            return\n        try:\n            _load_3d_backend()\n",
    "model import guard",
)
rep(
    "    def import_heightmap(self, path: str, height_scale: float = 60.0, width: float = 500.0):\n        try:\n",
    "    def import_heightmap(self, path: str, height_scale: float = 60.0, width: float = 500.0):\n        if not self._require_viewport('Terrain import'):\n            return\n        _load_3d_backend()\n        try:\n",
    "heightmap import guard",
)
rep("    def show_top_view(self):\n        self.plotter.view_xy()\n",
    "    def show_top_view(self):\n        if not self._require_viewport('Top view'):\n            return\n        self.plotter.view_xy()\n", "top view guard")
rep("    def show_3d_view(self):\n        self.plotter.view_isometric()\n",
    "    def show_3d_view(self):\n        if not self._require_viewport('3D view'):\n            return\n        self.plotter.view_isometric()\n", "3D view guard")
rep(
    "    def open_project(self):\n        path, _ = QFileDialog.getOpenFileName(self, 'Open world-builder project', str(Path.home()), 'Rivals World Builder (*.rwb.json *.json)')\n",
    "    def open_project(self):\n        if not self._require_viewport('Opening a scene project'):\n            return\n        path, _ = QFileDialog.getOpenFileName(self, 'Open world-builder project', str(Path.home()), 'Rivals World Builder (*.rwb.json *.json)')\n",
    "open project guard",
)
rep(
    "    def apply_selected_texture(self):\n        item = self.get_selected_item()\n",
    "    def apply_selected_texture(self):\n        if not self._require_viewport('Applying a texture'):\n            return\n        item = self.get_selected_item()\n",
    "texture guard",
)
compile(s, str(p), "exec")
required = ["Portable Windows Desktop 1.3", "Start 3D viewport", "def _require_viewport", "def _load_3d_backend"]
if any(x not in s for x in required) or "QTimer.singleShot" in s:
    raise SystemExit("v1.3 source validation failed")
p.write_text(s, encoding="utf-8")
print("v1.3 safe-startup patch applied; Python syntax and patch markers verified.")
