from pathlib import Path
import sys

if len(sys.argv) != 2:
    raise SystemExit('Usage: patch_desktop_v12.py path/to/desktop_app.py')
path = Path(sys.argv[1])
s = path.read_text(encoding='utf-8')

def replace_once(old: str, new: str, label: str) -> None:
    global s
    count = s.count(old)
    if count != 1:
        raise SystemExit(f'Patch failed for {label}: expected one match, found {count}')
    s = s.replace(old, new, 1)

replace_once(
    'from PySide6.QtCore import Qt, QThread, Signal, QSettings, QUrl\n',
    'from PySide6.QtCore import Qt, QThread, Signal, QSettings, QUrl, QTimer\n',
    'QTimer import',
)
replace_once('\nfrom pyvistaqt import QtInteractor\n', '\n', 'lazy QtInteractor import')
replace_once("APP_VERSION = 'Portable Windows Desktop 1.1'", "APP_VERSION = 'Portable Windows Desktop 1.2'", 'version')
replace_once(
    "        self._building_inspector = False\n        self._build_ui()\n        self._build_menus()\n        self._setup_viewport()\n        self._load_paths_into_ui()\n        self._set_status('Ready. Choose your Rivals installation folder to begin.')\n",
    "        self._building_inspector = False\n        self.plotter = None\n        self.viewport_layout = None\n        self.viewport_message = None\n        self._build_ui()\n        self._build_menus()\n        self._load_paths_into_ui()\n        self._set_status('Window ready. Initializing the 3D viewport…')\n        # Initialize VTK only after the main window is shown, so the rest of the\n        # desktop interface appears immediately and remains usable if VTK fails.\n        QTimer.singleShot(350, self._setup_viewport)\n",
    'deferred viewport startup',
)
replace_once(
    "        # Viewport\n        self.viewport_host = QWidget()\n        viewport_layout = QVBoxLayout(self.viewport_host)\n        viewport_layout.setContentsMargins(0, 0, 0, 0)\n        self.plotter = QtInteractor(self.viewport_host)\n        viewport_layout.addWidget(self.plotter)\n        splitter.addWidget(self.viewport_host)\n",
    "        # Viewport placeholder; the native VTK widget is created after show().\n        self.viewport_host = QWidget()\n        self.viewport_host.setMinimumSize(420, 320)\n        self.viewport_layout = QVBoxLayout(self.viewport_host)\n        self.viewport_layout.setContentsMargins(0, 0, 0, 0)\n        self.viewport_message = QLabel('Initializing 3D viewport…\\n\\nThe editor panels are ready. The 3D renderer will appear shortly.')\n        self.viewport_message.setAlignment(Qt.AlignCenter)\n        self.viewport_message.setStyleSheet('background:#0b1118;color:#b7c6d8;font-size:12pt;padding:30px;')\n        self.viewport_layout.addWidget(self.viewport_message)\n        splitter.addWidget(self.viewport_host)\n",
    'viewport placeholder',
)
replace_once(
    "        splitter.addWidget(right)\n\n        # Output log panel at bottom\n",
    "        splitter.addWidget(right)\n        splitter.setChildrenCollapsible(False)\n        splitter.setSizes([300, 900, 320])\n\n        # Output log panel at bottom\n",
    'splitter sizing',
)
old_viewport = """    def _setup_viewport(self):
        self.plotter.set_background('#0b1118')
        self.plotter.add_mesh(
            pv.Plane(center=(0, 0, -0.05), direction=(0, 0, 1), i_size=500, j_size=500),
            color='#172330', opacity=1.0, show_edges=False, name='ground', pickable=True,
        )
        self.plotter.add_axes(line_width=2)
        try:
            self.plotter.show_grid(color='#3a4c60', xlabel='X', ylabel='Y', zlabel='Z', font_size=9)
        except Exception:
            pass
        self.plotter.view_isometric()
        self.plotter.camera.zoom(1.15)
        self.plotter.render()
"""
new_viewport = """    def _setup_viewport(self):
        if self.plotter is not None:
            return
        try:
            # Import the Qt/VTK bridge lazily, after the main window is visible.
            from pyvistaqt import QtInteractor
            self.plotter = QtInteractor(self.viewport_host)
            self.viewport_layout.addWidget(self.plotter)
            if self.viewport_message is not None:
                self.viewport_message.hide()
                self.viewport_message.deleteLater()
                self.viewport_message = None
            self.plotter.setMinimumSize(420, 320)
            self.plotter.set_background('#0b1118')
            self.plotter.add_mesh(
                pv.Plane(center=(0, 0, -0.05), direction=(0, 0, 1), i_size=500, j_size=500),
                color='#172330', opacity=1.0, show_edges=False, name='ground', pickable=True,
            )
            self.plotter.add_axes(line_width=2)
            try:
                self.plotter.show_grid(color='#3a4c60', xlabel='X', ylabel='Y', zlabel='Z', font_size=9)
            except Exception:
                pass
            self.plotter.view_isometric()
            self.plotter.camera.zoom(1.15)
            self.plotter.render()
            self._set_status('Ready. Choose your Rivals installation folder to begin.')
        except Exception as exc:
            # Keep the rest of the application usable if OpenGL/VTK cannot start.
            self.log(f'3D viewport initialization failed: {type(exc).__name__}: {exc}')
            if self.plotter is not None:
                try:
                    self.viewport_layout.removeWidget(self.plotter)
                    self.plotter.deleteLater()
                except Exception:
                    pass
                self.plotter = None
            if self.viewport_message is not None:
                self.viewport_message.setText(
                    'The 3D viewport could not initialize.\\n\\n'
                    f'{type(exc).__name__}: {exc}\\n\\n'
                    'The asset browser and project tools are still available. '
                    'Check your graphics drivers and the startup log.'
                )
            self._set_status('3D viewport unavailable; see the activity log for details.')
"""
replace_once(old_viewport, new_viewport, 'defensive lazy viewport initialization')
replace_once(
    "        try:\n            self.plotter.close()\n        except Exception:\n            pass\n        super().closeEvent(event)\n",
    "        if self.plotter is not None:\n            try:\n                self.plotter.close()\n            except Exception:\n                pass\n        super().closeEvent(event)\n",
    'safe closeEvent',
)
path.write_text(s, encoding='utf-8')
compile(s, str(path), 'exec')
if "Portable Windows Desktop 1.2" not in s or 'QTimer.singleShot(350, self._setup_viewport)' not in s:
    raise SystemExit('Post-patch verification failed')
print(f'Patched {path} to v1.2 ({len(s)} characters); Python syntax OK.')
