"""
CaptionForge for Resolve / Motion Resolve - Main Window (PyQt6)
The master desktop companion panel for DaVinci Resolve Studio.
Integrates Workspace, Titles, Auto tabs, floating Convert drawer,
and collapsible mini-playback bar.
"""

import platform
import sys
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTabBar, QStackedWidget, QMenu, QMessageBox
)
from PyQt6.QtCore import Qt, QPoint, QThread
from PyQt6.QtGui import QAction, QFont, QIcon

import config
from core.resolve_api import ResolveBridge
from core.text_plus_builder import TextPlusBuilder
from core.animation_engine import AnimationEngine
from ui_qt.resolve_worker import ResolveDiagnosticsWorker, detect_resolve_port_conflict, detect_resolve_process_running
from ui_qt.theme import (
    GLOBAL_QSS, COLOR_BG, COLOR_CARD, COLOR_BORDER, COLOR_BORDER_LIGHT,
    COLOR_ORANGE, COLOR_ORANGE_HOVER, COLOR_TEXT, COLOR_MUTED,
    STYLE_PILL_ACTIVE, STYLE_PILL_INACTIVE, STYLE_ORANGE_OUTLINE
)
from ui_qt.tabs.workspace_tab import WorkspaceTab
from ui_qt.tabs.templates_tab import TemplatesTab
from ui_qt.tabs.titles_tab import TitlesTab
from ui_qt.tabs.auto_tab import AutoTab


class MainWindow(QMainWindow):
    """Master Application Window for CaptionForge / Motion Resolve."""

    def __init__(self, bridge=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Motion Resolve for DaVinci Resolve Studio")
        self.resize(460, 900)
        self.setMinimumSize(400, 520)
        self.setWindowFlags(self.windowFlags() | Qt.WindowType.WindowStaysOnTopHint)

        # Initialize Core Engines
        self.bridge = bridge or ResolveBridge()
        self.builder = TextPlusBuilder(self.bridge)
        self.animator = AnimationEngine()

        self.is_minimized_bar = False
        self.normal_height = 900

        # Apply Global Dark Purple/Neon Orange Theme
        self.setStyleSheet(GLOBAL_QSS)

        self._diag_thread = None
        self._diag_worker = None
        self._build_ui()
        self._wire_signals()
        self._check_resolve_connection()

        # Live Real-Time Timeline Sync Timer (every 400ms)
        from PyQt6.QtCore import QTimer
        self.sync_timer = QTimer(self)
        self.sync_timer.setInterval(400)
        self.sync_timer.timeout.connect(self._on_sync_timer_tick)
        self.sync_timer.start()

        # Auto-reconnect: Resolve may start after this app, be restarted, or
        # refuse scripting for a while. Keep checking so PREVIEW turns LIVE.
        self._was_live = None
        self.conn_timer = QTimer(self)
        self.conn_timer.setInterval(2500)
        self.conn_timer.timeout.connect(self._poll_connection)
        self.conn_timer.start()

        # Immediate Initial Sync
        self.tab_workspace.sync_from_timeline()

    def _build_ui(self):
        self.central_container = QWidget(self)
        self.setCentralWidget(self.central_container)

        self.root_layout = QVBoxLayout(self.central_container)
        self.root_layout.setContentsMargins(6, 6, 6, 6)
        self.root_layout.setSpacing(4)

        # 1. Custom Header Bar (DaVinci Studio Obsidian Dark)
        self.header_bar = QWidget()
        self.header_bar.setFixedHeight(38)
        self.header_bar.setStyleSheet(f"""
            QWidget {{
                background-color: {COLOR_CARD};
                border: 1px solid {COLOR_BORDER};
                border-radius: 8px;
            }}
        """)
        h_layout = QHBoxLayout(self.header_bar)
        h_layout.setContentsMargins(10, 2, 8, 2)
        h_layout.setSpacing(6)

        # App Brand Logo & Live Status Dot
        logo_layout = QHBoxLayout()
        logo_layout.setSpacing(6)
        self.lbl_logo = QLabel(f"<b>motion<span style='color:{COLOR_ORANGE};'>resolve</span></b>")
        self.lbl_logo.setStyleSheet("font-size: 13px; color: #f3f4f6; letter-spacing: 0.5px; border: none; background: transparent;")
        logo_layout.addWidget(self.lbl_logo)

        self.lbl_live_badge = QLabel("● LIVE")
        self.lbl_live_badge.setStyleSheet("""
            background-color: #0d2818;
            color: #00e676;
            border: 1px solid #1b4d2e;
            border-radius: 4px;
            font-size: 9px;
            font-weight: 800;
            padding: 2px 5px;
        """)
        logo_layout.addWidget(self.lbl_live_badge)
        h_layout.addLayout(logo_layout)

        h_layout.addStretch()

        # Convert Captions Header Pill Button
        self.btn_convert_hdr = QPushButton("CC Convert Captions")
        self.btn_convert_hdr.setStyleSheet(STYLE_ORANGE_OUTLINE)
        h_layout.addWidget(self.btn_convert_hdr)

        # Collapse / Minimize for Playback Button
        self.btn_minimize = QPushButton("−")
        self.btn_minimize.setFixedSize(26, 26)
        self.btn_minimize.setStyleSheet(f"""
            QPushButton {{
                background-color: #20232A;
                border: 1px solid {COLOR_BORDER};
                border-radius: 6px;
                color: #f3f4f6;
                font-size: 13px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #2A2E37;
                border-color: {COLOR_ORANGE};
            }}
        """)
        h_layout.addWidget(self.btn_minimize)

        # Utility Menu Button (···)
        self.btn_more = QPushButton("···")
        self.btn_more.setFixedSize(26, 26)
        self.btn_more.setStyleSheet(f"""
            QPushButton {{
                background-color: #20232A;
                border: 1px solid {COLOR_BORDER};
                border-radius: 6px;
                color: #f3f4f6;
                font-size: 11px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #2A2E37;
                border-color: {COLOR_ORANGE};
            }}
        """)
        h_layout.addWidget(self.btn_more)

        self.root_layout.addWidget(self.header_bar)

        # 2. Main Tab Bar (Workspace | Templates | Presets | Auto)
        self.tab_bar = QTabBar()
        self.tab_bar.addTab("Workspace")
        self.tab_bar.addTab("Templates")
        self.tab_bar.addTab("Presets")
        self.tab_bar.addTab("Auto")
        self.tab_bar.setExpanding(True)
        self.root_layout.addWidget(self.tab_bar)

        # 3. Stacked View Area
        self.stack = QStackedWidget()

        self.tab_workspace = WorkspaceTab(self.bridge, self.builder, self.animator, self)
        self.tab_templates = TemplatesTab(self.bridge, self.builder, self.animator, self)
        self.tab_titles = TitlesTab(self.bridge, self.builder, self.animator, self)
        self.tab_auto = AutoTab(self.bridge, self.builder, self.animator, self)

        self.stack.addWidget(self.tab_workspace) # Index 0
        self.stack.addWidget(self.tab_templates) # Index 1
        self.stack.addWidget(self.tab_titles)    # Index 2
        self.stack.addWidget(self.tab_auto)      # Index 3

        self.root_layout.addWidget(self.stack, stretch=1)

        # 4. Bottom Status Bar
        self.status_bar_frame = QWidget()
        self.status_bar_frame.setFixedHeight(24)
        self.status_bar_frame.setStyleSheet(f"""
            QWidget {{
                background-color: #14161B;
                border: 1px solid {COLOR_BORDER};
                border-radius: 6px;
            }}
        """)
        s_layout = QHBoxLayout(self.status_bar_frame)
        s_layout.setContentsMargins(8, 2, 8, 2)

        self.lbl_status = QLabel("SAMPLE · 1080×1920 · 0 captions at playhead")
        self.lbl_status.setStyleSheet(f"color: {COLOR_MUTED}; font-size: 10px; font-weight: 500; border: none; background: transparent;")
        s_layout.addWidget(self.lbl_status)
        s_layout.addStretch()

        shortcut_hint = "⌘Z / ⇧⌘Z · undo/redo" if platform.system() == "Darwin" else "Ctrl+Z / Ctrl+Y · undo/redo"
        lbl_undo = QLabel(shortcut_hint)
        lbl_undo.setStyleSheet("color: #6B7280; font-size: 9px; border: none; background: transparent;")
        s_layout.addWidget(lbl_undo)

        self.root_layout.addWidget(self.status_bar_frame)

    def _wire_signals(self):
        # Header Actions
        self.btn_convert_hdr.clicked.connect(self._on_convert_captions_clicked)
        self.btn_minimize.clicked.connect(self._toggle_minimize_playback)
        self.btn_more.clicked.connect(self._show_utility_menu)

        # Navigation
        self.tab_bar.currentChanged.connect(self.stack.setCurrentIndex)

        # Inter-tab signaling
        self.tab_titles.switchToAutoTab.connect(self._on_switch_to_auto)
        self.tab_titles.styleSelected.connect(self._on_style_selected)
        self.tab_titles.presetApplied.connect(self._on_preset_applied_globally)
        self.tab_auto.requestStyleChange.connect(lambda: self.tab_bar.setCurrentIndex(2))
        self.tab_templates.statusMessage.connect(self.set_status)

        # Status Bar Updates
        self.tab_workspace.statusMessage.connect(self.set_status)
        self.tab_titles.statusMessage.connect(self.set_status)
        self.tab_auto.statusMessage.connect(self.set_status)

    def _on_sync_timer_tick(self):
        """Periodic sync callback: queries Resolve metadata ONCE per tick (no duplicate IPC)."""
        if not self.bridge.is_connected():
            return
        try:
            tl = self.bridge.get_current_timeline()
            meta = self.bridge.get_active_caption_metadata() if tl else None

            if self.tab_bar.currentIndex() == 0 and not self.is_minimized_bar:
                if hasattr(self.tab_workspace, "sync_from_metadata"):
                    self.tab_workspace.sync_from_metadata(meta)
                else:
                    self.tab_workspace.sync_from_timeline()

            if tl:
                tc = tl.GetCurrentTimecode()
                if meta:
                    title_preview = meta.get("text", "").replace("\n", " ")
                    if len(title_preview) > 28:
                        title_preview = title_preview[:25] + "..."
                    self.lbl_status.setText(f"{tc} · \"{title_preview}\" (Track {meta.get('track', 1)})")
                else:
                    self.lbl_status.setText(f"{tc} · (No title under playhead)")
        except Exception:
            pass

    def _on_preset_applied_globally(self, style_dict):
        """When a preset is applied from Titles tab, update Canvas view instantly."""
        try:
            area = self.tab_workspace.canvas_view.canvas_area
            if "font" in style_dict:
                area.font_family = style_dict["font"]
            if "size" in style_dict:
                area.font_size = max(18, min(64, int(style_dict["size"] * 320.0)))
            if "color" in style_dict:
                c = style_dict["color"]
                area.set_color(c[0], c[1], c[2])
            if "box_enabled" in style_dict:
                area.set_box(style_dict["box_enabled"], style_dict.get("box_color"))
            area.update()
        except Exception:
            pass

    def _poll_connection(self):
        live = self.bridge.is_alive() if hasattr(self.bridge, "is_alive") else self.bridge.is_connected()
        if not live and hasattr(self.bridge, "reconnect"):
            live = self.bridge.reconnect()
        if not live:
            self.bridge.resolve = None
        if live != self._was_live:
            self._was_live = live
            self._check_resolve_connection()

    def _check_resolve_connection(self):
        if self.bridge.is_connected():
            tl = self.bridge.get_current_timeline()
            tl_name = tl.GetName() if tl else "None"
            self.lbl_live_badge.setText("● LIVE")
            self.lbl_live_badge.setStyleSheet("""
                background-color: #0d2818;
                color: #00e676;
                border: 1px solid #1b4d2e;
                border-radius: 4px;
                font-size: 9px;
                font-weight: 800;
                padding: 2px 5px;
            """)
            self.set_status(f"Connected to DaVinci Resolve Studio · Active: '{tl_name}'")
        else:
            self.lbl_live_badge.setText("○ PREVIEW")
            self.lbl_live_badge.setStyleSheet("""
                background-color: #2b1f0d;
                color: #f59e0b;
                border: 1px solid #4d381b;
                border-radius: 4px;
                font-size: 9px;
                font-weight: 800;
                padding: 2px 5px;
            """)
            self.set_status("Checking DaVinci Resolve connection...")
            self._run_async_diagnostics()

    def _run_async_diagnostics(self):
        """Run pgrep / lsof / tasklist off the GUI thread so the window never freezes."""
        if self._diag_thread is not None:
            try:
                if self._diag_thread.isRunning():
                    return
            except RuntimeError:
                self._diag_thread = None

        thread = QThread(self)
        worker = ResolveDiagnosticsWorker()
        worker.moveToThread(thread)
        thread.started.connect(worker.run_check)
        worker.diagnosticsReady.connect(self._on_diagnostics_ready)
        worker.diagnosticsReady.connect(thread.quit)
        thread.finished.connect(worker.deleteLater)
        thread.finished.connect(thread.deleteLater)
        thread.finished.connect(self._clear_diag_thread)
        self._diag_thread = thread
        self._diag_worker = worker
        thread.start()

    def _clear_diag_thread(self):
        self._diag_thread = None
        self._diag_worker = None

    def _on_diagnostics_ready(self, message):
        if not self.bridge.is_connected():
            self.set_status(message)

    def closeEvent(self, event):
        try:
            self.sync_timer.stop()
            self.conn_timer.stop()
        except Exception:
            pass
        if self._diag_thread is not None:
            try:
                if self._diag_thread.isRunning():
                    self._diag_thread.quit()
                    self._diag_thread.wait(1500)
            except RuntimeError:
                pass
        super().closeEvent(event)

    @staticmethod
    def _resolve_port_conflict():
        return detect_resolve_port_conflict()

    @staticmethod
    def _resolve_process_running():
        return detect_resolve_process_running()

    def keyPressEvent(self, event):
        from PyQt6.QtGui import QKeySequence
        if event.matches(QKeySequence.StandardKey.Redo):
            self._redo_batch()
            event.accept()
        elif event.matches(QKeySequence.StandardKey.Undo):
            self._undo_batch()
            event.accept()
        else:
            super().keyPressEvent(event)

    def refresh_undo_redo_ui(self):
        """Keep Workspace Undo/Redo buttons synchronized after operations in any tab."""
        if hasattr(self, "tab_workspace") and hasattr(self.tab_workspace, "_update_undo_redo_state"):
            try:
                self.tab_workspace._update_undo_redo_state()
            except Exception:
                pass

    def set_status(self, message):
        self.lbl_status.setText(message)

    def _on_convert_captions_clicked(self):
        # Switch to workspace tab if not active, and toggle drawer
        self.tab_bar.setCurrentIndex(0)
        self.tab_workspace.toggle_convert_drawer()

    def _on_switch_to_auto(self, style_dict):
        self.tab_auto.set_active_style(style_dict)
        self.tab_bar.setCurrentIndex(3) # Switch to Auto tab

    def _on_style_selected(self, style_dict):
        self.tab_auto.set_active_style(style_dict)

    def _toggle_minimize_playback(self):
        """Collapse into a sleek floating mini-bar for unobstructed timeline playback."""
        if not self.is_minimized_bar:
            self.normal_height = self.height()
            self.tab_bar.hide()
            self.stack.hide()
            self.status_bar_frame.hide()
            self.btn_minimize.setText("+")
            self.setFixedHeight(50)
            self.is_minimized_bar = True
            self.set_status("Mini Playback Mode Active")
        else:
            self.setFixedHeight(self.normal_height)
            self.setMinimumSize(380, 500)
            self.setMaximumSize(16777215, 16777215)
            self.tab_bar.show()
            self.stack.show()
            self.status_bar_frame.show()
            self.btn_minimize.setText("−")
            self.is_minimized_bar = False

    def _show_utility_menu(self):
        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{
                background-color: {COLOR_CARD};
                border: 1px solid {COLOR_BORDER};
                border-radius: 6px;
                color: {COLOR_TEXT};
                padding: 4px;
            }}
            QMenu::item {{
                padding: 6px 14px;
                border-radius: 4px;
            }}
            QMenu::item:selected {{
                background-color: {COLOR_ORANGE};
            }}
        """)

        act_reconnect = QAction("↻ Reconnect to DaVinci Resolve", self)
        act_reconnect.triggered.connect(self._reconnect_resolve)
        menu.addAction(act_reconnect)

        act_render_cache = QAction("⚡ Resolve Render Cache Guidance", self)
        act_render_cache.triggered.connect(self._show_render_cache_info)
        menu.addAction(act_render_cache)

        act_undo = QAction("↶ Undo Last Batch", self)
        act_undo.triggered.connect(self._undo_batch)
        menu.addAction(act_undo)

        act_redo = QAction("↷ Redo Last Batch", self)
        act_redo.triggered.connect(self._redo_batch)
        menu.addAction(act_redo)

        menu.addSeparator()

        act_about = QAction("ℹ About Motion Resolve", self)
        act_about.triggered.connect(self._show_about)
        menu.addAction(act_about)

        menu.exec(self.btn_more.mapToGlobal(QPoint(0, self.btn_more.height())))

    def _reconnect_resolve(self):
        old_undo = getattr(self.bridge, "_undo_history", []) if getattr(self, "bridge", None) else []
        old_redo = getattr(self.bridge, "_redo_history", []) if getattr(self, "bridge", None) else []
        if getattr(self, "bridge", None) and hasattr(self.bridge, "reconnect"):
            self.bridge.reconnect()
        self.bridge = ResolveBridge()
        if old_undo:
            self.bridge._undo_history = old_undo
        if old_redo:
            self.bridge._redo_history = old_redo
        self.builder = TextPlusBuilder(self.bridge)
        self.animator = AnimationEngine()

        # Synchronize all tabs and sub-engines with the fresh bridge
        if hasattr(self, "tab_workspace"):
            self.tab_workspace.bridge = self.bridge
            self.tab_workspace.builder = self.builder
            self.tab_workspace.animator = self.animator
            if hasattr(self.tab_workspace, "sync_from_timeline"):
                try:
                    self.tab_workspace.sync_from_timeline()
                except Exception:
                    pass

        if hasattr(self, "tab_templates"):
            from core.templates.fusion_compiler import FusionCompiler
            self.tab_templates.bridge = self.bridge
            self.tab_templates.builder = self.builder
            self.tab_templates.animator = self.animator
            self.tab_templates.compiler = FusionCompiler(self.bridge, animator=self.animator)

        if hasattr(self, "tab_titles"):
            self.tab_titles.bridge = self.bridge
            self.tab_titles.builder = self.builder
            self.tab_titles.animator = self.animator

        if hasattr(self, "tab_auto"):
            from core.auto_generator import AutoGenerator
            self.tab_auto.bridge = self.bridge
            self.tab_auto.builder = self.builder
            self.tab_auto.animator = self.animator
            self.tab_auto.generator = AutoGenerator(self.bridge)
            if hasattr(self.tab_auto, "refresh_timeline_subtitles"):
                try:
                    self.tab_auto.refresh_timeline_subtitles()
                except Exception:
                    pass

        self._check_resolve_connection()

    def _show_render_cache_info(self):
        QMessageBox.information(
            self,
            "Render Cache Guidance",
            "Performance Tip for Heavy Motion Graphics:\n\n"
            "If your timeline contains multiple animated Text+ captions with motion blur or shake, "
            "set DaVinci Resolve's Playback menu:\n"
            "• Playback > Render Cache > Smart\n"
            "• Playback > Timeline Proxy Resolution > Half\n\n"
            "This ensures smooth real-time 60fps playback!"
        )

    def _undo_batch(self):
        ok, msg = self.bridge.undo_last_batch()
        self.refresh_undo_redo_ui()
        self.set_status(msg)

    def _redo_batch(self):
        ok, msg = self.bridge.redo_last_batch()
        self.refresh_undo_redo_ui()
        self.set_status(msg)

    def _show_about(self):
        QMessageBox.about(
            self,
            f"About {config.APP_NAME}",
            f"<b>{config.APP_NAME} for DaVinci Resolve Studio</b><br>"
            f"Version {config.APP_VERSION} ({config.APP_TAGLINE})<br><br>"
            "A high-performance desktop companion app for DaVinci Resolve Studio.<br>"
            "Automate animated captions, customize After Effects-grade typography, and apply real Fusion spline motion."
        )


def launch():
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtGui import QFont
    app = QApplication.instance()
    if not app:
        app = QApplication(sys.argv)
    app.setFont(QFont("Arial", 10))
    fonts_note = ""
    try:
        from core.font_installer import install_bundled_fonts, register_app_fonts
        new_fonts = install_bundled_fonts()   # user font folder only, never overwrites
        register_app_fonts()                  # preview can use them right away
        if new_fonts:
            fonts_note = (f"Installed {len(new_fonts)} bundled font(s). "
                          "Restart DaVinci Resolve once so Text+ can use them.")
            print("[Motion Resolve] " + fonts_note)
    except Exception as exc:
        print(f"[Motion Resolve] Bundled font setup skipped: {exc}")
    window = MainWindow()
    if fonts_note:
        window.set_status(fonts_note)

    # Position on right side of primary screen near Resolve viewer
    screen = app.primaryScreen()
    if screen:
        geom = screen.availableGeometry()
        x = geom.x() + geom.width() - 480
        y = geom.y() + 60
        window.move(max(0, x), max(0, y))

    window.show()
    window.raise_()
    window.activateWindow()
    return app, window


if __name__ == "__main__":
    app, win = launch()
    sys.exit(app.exec())
