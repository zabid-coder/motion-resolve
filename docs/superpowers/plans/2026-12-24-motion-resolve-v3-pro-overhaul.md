# Motion Resolve v3.0.0 Pro Overhaul Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Upgrade Motion Resolve from `v2.1.0` to a world-class `v3.0.0` DaVinci Resolve Studio companion — fixing all 8+ critical Resolve/Fusion/Bengali/UI bugs, eliminating main-thread freezes, elevating all 73 templates & 45 presets to After Effects-grade motion/color/typography craft, refreshing the PyQt6 UI to DaVinci Studio Obsidian Dark, fixing the cross-platform installer, and shipping automated macOS & Windows PyInstaller releases.

**Architecture:** Preserve the proven 3-layer desktop architecture (`core/` Resolve/Text+/Motion engines → `core/templates/` declarative JSON-to-Fusion spline compiler + shared WYSIWYG `scene.py` → `ui_qt/` PyQt6 4-tab companion), adding a non-blocking `QThread` Resolve status worker, unified frame-coordinate math for `01:00:00:00` + Drop-Frame timelines, real Fusion gradient/SoftGlow/border primitives, and single-spec PyInstaller packaging + multi-OS GitHub Actions CI.

**Tech Stack:** Python 3.12, PyQt6, DaVinci Resolve Studio Scripting API (18/19/20/21+), Fusion BezierSpline/PolyPath/SoftGlow/TextPlus, PyInstaller, pytest, ruff, GitHub Actions.

## Global Constraints

- Version string everywhere is `config.APP_VERSION = "3.0.0"`.
- Zero regressions across all 127 existing tests in `tests/`.
- All new bug fixes and features follow strict RED → GREEN → REFACTOR TDD.
- Bengali text (`\u0980-\u09FF`) must NEVER receive per-character `StyledTextFollower` animation (conjunct protection enforced in both `core/templates/scene.py` and `core/animation_engine.py`).
- Cross-platform compatibility: all tests and builds must pass on Ubuntu (`QT_QPA_PLATFORM=offscreen`), macOS, and Windows.
- Never modify the user's real DaVinci Resolve project (`2026-12-20_Drik_Rohingya_Camp_Photo_Video`) during QA; always use an isolated temp QA project and restore in `finally`.

---

### Task 1: Centralized Config, Paths Hardening & Repo Hygiene

**Files:**
- Create: `config.py`, `requirements.txt`, `requirements-dev.txt`
- Modify: `core/paths.py`, `core/font_installer.py`, `main.py`, `.gitignore`
- Delete: `EasyMotion-Toolkit-Full-A....pdf`, `tab1_workspace_v17.png`, `tab2_templates_v17.png`, `tab3_presets_v17.png`, `tab4_auto_v17.png`, `ui_qt/widgets/template_preview_canvas.py`
- Test: `tests/test_v3_packaging_and_paths.py`

**Interfaces:**
- Produces: `config.APP_NAME`, `config.APP_VERSION` (`"3.0.0"`), `config.APP_TAGLINE`; `core.paths.get_bundle_dir()` (PyInstaller-aware); `main.py --smoke-test` JSON stdout contract.

- [ ] **Step 1: Write failing tests in `tests/test_v3_packaging_and_paths.py`** covering `config.APP_VERSION == "3.0.0"`, `core.paths.get_bundle_dir()`, `core.paths.ensure_sys_path()` on macOS/Linux/Windows, `main.py --smoke-test` JSON output (`{"success": true, "version": "3.0.0", "templates": >=73, "presets": >=45}`), and verifying stray root binaries & unused `template_preview_canvas.py` are absent.
- [ ] **Step 2: Run `python3 -m pytest tests/test_v3_packaging_and_paths.py -v`** and verify RED failures.
- [ ] **Step 3: Implement `config.py`, `requirements.txt`, `requirements-dev.txt`, update `.gitignore`, harden `core/paths.py` (PyInstaller `sys._MEIPASS` support, macOS/Linux `RESOLVE_SCRIPT_API`/`RESOLVE_SCRIPT_LIB`, Windows `CREATE_NO_WINDOW`), replace `os.system` in `core/font_installer.py` with `subprocess.run`, add `--smoke-test` to `main.py`, and remove stray root binaries & `template_preview_canvas.py`.**
- [ ] **Step 4: Run `python3 -m pytest -q tests`** and verify GREEN.
- [ ] **Step 5: Commit `chore: add config, dependency manifests, frozen path support, smoke-test CLI, and repo cleanup`.**

---

### Task 2: Resolve Frame Coordinates, Drop-Frame Timecode, Resolve 18/19 Compatibility & Track Routing

**Files:**
- Modify: `core/resolve_api.py`, `core/timeline_intelligence.py`, `core/auto_generator.py`
- Test: `tests/test_v3_resolve_coordinates.py`

**Interfaces:**
- Produces:
  - `ResolveBridge.get_timeline_setting(self, key, default=None, tl=None)`
  - `ResolveBridge.get_timeline_start_frame(self, tl=None) -> int`
  - `ResolveBridge.get_playhead_absolute_frame(self, tl=None) -> int`
  - `ResolveBridge.get_in_out_absolute_range(self, tl=None) -> Optional[Tuple[int, int]]`
  - `ResolveBridge.insert_text_plus_title(self, start_frame=None, end_frame=None, snap_to_footage=False, target_track=None)`
  - Drop-Frame accurate `ResolveBridge.timecode_to_frames(timecode_str, fps=30.0)` & `frames_to_timecode(total_frames, fps=30.0, drop_frame=False)`

- [ ] **Step 1: Write failing tests in `tests/test_v3_resolve_coordinates.py`** covering:
  - `01:00:00:00` timeline (`start_frame=86400` at 24fps): `get_target_clips("playhead")` and `get_target_clips("inout")` find clips at absolute frames `86420..86500`.
  - `insert_text_plus_title(snap_to_footage=True)` snaps to Track 1 clips on `01:00:00:00` timelines.
  - `AutoGenerator.convert_timeline_subtitles(..., filter_in_out=True)` filters absolute subtitle frames against 0-based `GetMarkInOut()` on `01:00:00:00` timelines.
  - `AutoGenerator.generate_captions()` passes `target_track=target_track_idx` so `insert_text_plus_title` never moves captions to V2 and triggers false deletion.
  - Resolve 18/19 mock timeline with `GetSetting(key)` only (no `GetSettings()`) returns exact FPS and resolution.
  - 29.97 DF (`00:01:00;02` == `1800`, `00:10:00;00` == `17982`) and 59.94 DF timecode conversion round-trip.
- [ ] **Step 2: Run `python3 -m pytest tests/test_v3_resolve_coordinates.py -v`** and verify RED failures.
- [ ] **Step 3: Implement coordinate normalization, Drop-Frame math, `get_timeline_setting`, and explicit `target_track` routing in `core/resolve_api.py`, `core/timeline_intelligence.py`, and `core/auto_generator.py`.**
- [ ] **Step 4: Run `python3 -m pytest -q tests`** and verify GREEN.
- [ ] **Step 5: Commit `fix: unify 01:00:00:00 frame coordinates, Drop-Frame TC, Resolve 18/19 settings, and AutoGenerator track routing`.**

---

### Task 3: Text+ Engine, Gradient Shading, 9:16 Scaling, Line Spacing, Opacity4 & Bengali Conjunct Guard

**Files:**
- Modify: `core/text_plus_builder.py`, `core/animation_engine.py`, `core/templates/motion_curves.py`, `core/templates/motion_tokens.py`, `core/templates/fusion_compiler.py`
- Test: `tests/test_v3_text_motion_engine.py`

**Interfaces:**
- Produces:
  - `TextPlusBuilder._get_aspect_font_scale() -> float`
  - `TextPlusBuilder.apply_style(...)` supporting `"line_spacing_multiplier"` and `"gradient_overlay"` (`Type1 = 2`, `GradientType1 = 0`, `MappingAngle1`, `Gradient1` stops)
  - `TextPlusBuilder.extract_style_from_clip(...)` returning aspect-normalized `size` and `Opacity4` box alpha
  - `TextPlusBuilder.paste_clip_attributes(...)` writing `Opacity4`
  - Bengali conjunct protection in `AnimationEngine._apply_char_motion(...)`
  - Step `"hold"` easing in `motion_curves.py` & `merge.Blend` guard on follower failure in `fusion_compiler.py`

- [ ] **Step 1: Write failing tests in `tests/test_v3_text_motion_engine.py`** covering:
  - 9:16 extract → apply round-trip preserves exact Resolve `Size` across 3 Undo/Redo/Duplicate cycles (no `1.35×` inflation).
  - `line_spacing_multiplier=1.60` and `2.00` set `LineSpacingClone` to `1.60` and `2.00` (never collapsing to `0.60`).
  - `gradient_overlay` sets `Type1 = 2` and gradient color stops on Text+ Shading Element 1.
  - Translucent box (`box_color=[1, 0.8, 0, 0.45]`) extracts `0.45` from `Opacity4` and pastes `Opacity4 == 0.45`.
  - `"MediaOut"` RegID lookup (no `"MediaOutput"` bug).
  - `AnimationEngine.apply_motion_preset(item, effect_in="char_cascade")` on Bengali text `"বাংলা শিরোনাম"` does NOT attach `StyledTextFollower` and falls back cleanly to whole-clip animation.
  - `"hold"` easing produces flat step keyframe handles in `fusion_keyframes`, and follower failure keeps `merge.Blend` animated.
- [ ] **Step 2: Run `python3 -m pytest tests/test_v3_text_motion_engine.py -v`** and verify RED failures.
- [ ] **Step 3: Implement fixes in `core/text_plus_builder.py`, `core/animation_engine.py`, `core/templates/motion_curves.py`, `core/templates/motion_tokens.py`, and `core/templates/fusion_compiler.py`.**
- [ ] **Step 4: Run `python3 -m pytest -q tests`** and verify GREEN.
- [ ] **Step 5: Commit `fix: resolve 9:16 size compounding, line spacing, gradient shading, Opacity4, MediaOut, and Bengali follower guard`.**

---

### Task 4: After Effects Visual Primitives in Scene, Fusion Compiler & Preview Canvas

**Files:**
- Modify: `core/templates/theme_tokens.py`, `core/templates/scene.py`, `core/templates/fusion_compiler.py`, `ui_qt/widgets/template_canvas_area.py`
- Test: `tests/test_v3_ae_primitives.py`

**Interfaces:**
- Produces:
  - New curated themes in `GLOBAL_THEMES`: `"swiss_vermilion"`, `"a24_cinema"`, `"vox_editorial"`, `"dhaka_heritage"`
  - `SceneLayer` fields: `gradient_end: Optional[List[float]]`, `gradient_angle: float`, `soft_glow: Optional[Dict[str, float]]`
  - Fusion `Background` dual-color gradient (`Type="Horizontal"`/`"Vertical"`), `RectangleMask` glass border overlay, and `SoftGlow` optical bloom node in `FusionCompiler`
  - Matching `QLinearGradient` shape fill & soft optical bloom rendering in `TemplateCanvasArea` (and removal of unused legacy lines 86–340)

- [ ] **Step 1: Write failing tests in `tests/test_v3_ae_primitives.py`** verifying the 4 new studio themes, `SceneLayer` gradient/glow parsing, `FusionCompiler` creating gradient `Background` + `SoftGlow` nodes in `FakeComp`, and `TemplateCanvasArea` painting a gradient + glow template cleanly into an offscreen `QImage` with expected non-black pixels.
- [ ] **Step 2: Run `python3 -m pytest tests/test_v3_ae_primitives.py -v`** and verify RED failures.
- [ ] **Step 3: Implement new themes in `core/templates/theme_tokens.py`, `SceneLayer` support in `core/templates/scene.py`, `Background` gradient + `SoftGlow` + border support in `core/templates/fusion_compiler.py`, and matching preview rendering + dead-code removal in `ui_qt/widgets/template_canvas_area.py`.**
- [ ] **Step 4: Run `python3 -m pytest -q tests`** and verify GREEN.
- [ ] **Step 5: Commit `feat: add After Effects gradient shapes, SoftGlow bloom, glass borders, and studio theme palettes`.**

---

### Task 5: After Effects-Grade Art Direction Overhaul — All 45 Presets & All 73 Templates

**Files:**
- Create: `scripts/upgrade_presets_ae.py`, `scripts/overhaul_ae_templates.py`, `scripts/render_qa_contact_sheets.py`
- Modify: `scripts/build_signature_pack.py`, `scripts/build_trend_pack.py`, `data/styles/*.json` (45 presets), `data/templates/**/*.json` (73 templates), `docs/qa/contact-sheet-presets.jpg`, `docs/qa/contact-sheet-templates.jpg`
- Test: `tests/test_v3_ae_design_quality.py`

**Interfaces:**
- Produces: 45 individually art-directed presets & 73 After Effects-grade templates using cross-platform bundled OFL fonts, readable broadcast scales, zero squished tracking, distinct color harmony, multi-plane choreography, and regenerated QA contact sheets.

- [ ] **Step 1: Write failing design-quality gate tests in `tests/test_v3_ae_design_quality.py`** asserting:
  - Every one of the 45 presets has `character_spacing >= 0.98` (no crushed letters), visible high-contrast text luminance (`>= 0.55` on dark or crisp contrast on boxes), bundled/installed font families, and all 5 gradient presets render vibrant non-black RGB pixels in `TitlesTab` preview.
  - Every Bengali preset uses `Hind Siliguri` or `Noto Sans Bengali` with safe line spacing and conjunct-safe animation.
  - Every one of the 73 templates compiles cleanly on 16:9 and 9:16, has readable broadcast primary typography (`size >= 0.040` on hero/lower-thirds, no microscopic `0.015` main headlines), uses bundled/cross-platform fonts, and Signature/Trend packs include multi-plane depth (gradient/glass/glow/accent-bar choreography).
- [ ] **Step 2: Run `python3 -m pytest tests/test_v3_ae_design_quality.py -v`** and verify RED failures on current presets/templates.
- [ ] **Step 3: Author `scripts/upgrade_presets_ae.py` (individually art-directing all 45 presets), upgrade `scripts/build_signature_pack.py` & `scripts/build_trend_pack.py` (all 19 Signature + Trend 2026 templates), and author `scripts/overhaul_ae_templates.py` (art-directing all 54 category templates); run all scripts to regenerate `data/styles/` and `data/templates/`.**
- [ ] **Step 4: Run `python3 -m pytest -q tests`** and verify ALL tests pass GREEN; then render fresh `docs/qa/contact-sheet-presets.jpg` and `docs/qa/contact-sheet-templates.jpg` via `scripts/render_qa_contact_sheets.py` and visually inspect both contact sheets with `read_file`!
- [ ] **Step 5: Commit `feat: art-direct all 45 presets and 73 templates to After Effects broadcast quality`.**

---

### Task 6: Non-Blocking Resolve Worker, DaVinci Studio Obsidian Dark UI & Tab Workflow Fixes

**Files:**
- Create: `ui_qt/resolve_worker.py`
- Modify: `ui_qt/styles.py`, `ui_qt/theme.py`, `ui_qt/main_window.py`, `ui_qt/tabs/workspace_tab.py`, `ui_qt/tabs/templates_tab.py`, `ui_qt/tabs/titles_tab.py`, `ui_qt/tabs/auto_tab.py`, `ui_qt/widgets/canvas_view.py`, `core/subtitle_parser.py`, `core/style_manager.py`
- Test: `tests/test_v3_ui_workflows.py`

**Interfaces:**
- Produces:
  - `ResolveStatusWorker(QObject)` off-main-thread Resolve liveness & port-conflict monitor
  - `SubtitleParser.move_word(plan, from_idx, to_idx, word_idx, position="end")`
  - `StyleManager` tagging all built-in `data/styles/*.json` styles with `"is_builtin": True`
  - `MainWindow.refresh_undo_redo_ui()` + global Undo/Redo keyboard shortcuts + true `_reconnect_resolve()` calling `bridge.reconnect()`
  - DaVinci Studio Obsidian Dark `GLOBAL_QSS` tokens in `ui_qt/styles.py`
  - Auto Captions live Cancel button + fixed Shift Right + accurate initial style label + `"From Style"` exit respect
  - Workspace Undo/Redo for drag/edit/alignment (`horizontal_anchor`), alternating `AUTO` motion (`continuity=False`), and live selected-motion `CanvasView` preview
  - Presets/Templates hole-free `QGridLayout` reflow, multi-line composer (`QPlainTextEdit`), `hero_font` preservation, `"Auto"` font-pairing restore, and 45 built-in delete protection

- [ ] **Step 1: Write failing tests in `tests/test_v3_ui_workflows.py`** covering:
  - `paint_gradient_fill` produces vibrant non-black pixels on `aurora_gradient_hero` & `gold_leaf_luxury`
  - `SubtitleParser.move_word(..., position="start")` and `AutoTab._on_shift_right` keep exact reading order (`"A" | "B C D"`)
  - All 45 built-in presets are marked `is_builtin=True` and show zero delete `×` buttons in `TitlesTab`
  - `TitlesTab` & `TemplatesTab` category filtering reflows `QGridLayout` with zero blank holes before visible cards
  - `TitlesTab` composer preserves `\n` for Template 2/3, passes `line_spacing_multiplier` directly, and `"Auto"` font pairing restores original fonts
  - `AutoTab` initial style label matches `active_style["name"]`, Cancel button cancels batch generation cleanly, and `"From Style"` preserves `animation_out`
  - `MainWindow._reconnect_resolve()` drops stale `_RESOLVE_INSTANCE`, Undo/Redo shortcuts sync buttons across tabs, and `WorkspaceTab` alignment records `horizontal_anchor`
- [ ] **Step 2: Run `python3 -m pytest tests/test_v3_ui_workflows.py -v`** and verify RED failures.
- [ ] **Step 3: Implement `ui_qt/resolve_worker.py`, Studio Obsidian Dark refresh in `ui_qt/styles.py`, and all fixes across `core/subtitle_parser.py`, `core/style_manager.py`, `ui_qt/main_window.py`, `ui_qt/tabs/*`, and `ui_qt/widgets/canvas_view.py`.**
- [ ] **Step 4: Run `python3 -m pytest -q tests`** and verify GREEN.
- [ ] **Step 5: Commit `feat: add non-blocking Resolve worker, Studio Dark UI refresh, and fix all 4-tab workflow bugs`.**

---

### Task 7: Cross-Platform Installer, Single-Spec Packaging, Multi-OS CI & Docs

**Files:**
- Create: `Motion Resolve.spec`, `.github/workflows/build.yml`, `CHANGELOG.md`
- Modify: `install.py`, `Motion Resolve.py`, `Launch Motion Resolve.bat`, `README.md`
- Test: `tests/test_v3_installer.py`

**Interfaces:**
- Produces:
  - OS-strict `install.py` (`install(target_platform=..., dry_roots=...)` + `--uninstall`)
  - Portable `Launch Motion Resolve.bat` (`%~dp0`, no hardcoded `G:\Zabid`)
  - `Motion Resolve.spec` (macOS `BUNDLE` + Windows `COLLECT`)
  - `.github/workflows/build.yml` (`Verify` on Ubuntu/macOS/Windows + `Package macOS` + `Package Windows` + `Publish GitHub Release`)

- [ ] **Step 1: Write failing tests in `tests/test_v3_installer.py`** verifying:
  - macOS install writes ONLY `.py` launchers with `sys.path.insert(0, APP_DIR)` before `from core.paths` into macOS dirs (no `C:\ProgramData`, no `.lua` `explorer.exe`, no Desktop `.bat`).
  - Windows install writes portable `.bat` (using `%~dp0`, zero `G:\Zabid` or `C:\Users\zabid`) and Windows launchers cleanly.
  - `--uninstall` removes installed launchers cleanly.
- [ ] **Step 2: Run `python3 -m pytest tests/test_v3_installer.py -v`** and verify RED failures.
- [ ] **Step 3: Rewrite `install.py`, fix `Launch Motion Resolve.bat`, update `Motion Resolve.py`, create `Motion Resolve.spec`, `.github/workflows/build.yml`, `CHANGELOG.md`, and update `README.md` for `v3.0.0`.**
- [ ] **Step 4: Run full verification:**
  - `python3 -m ruff check --select E9,F63,F7,F82 core ui_qt tests scripts config.py main.py install.py "Motion Resolve.py"`
  - `python3 -m pytest -q tests`
  - `python3 -m PyInstaller --noconfirm --clean "Motion Resolve.spec"` + `"dist/Motion Resolve.app/Contents/MacOS/Motion Resolve" --smoke-test` (then remove `build/` & `dist/`).
- [ ] **Step 5: Live DaVinci Resolve Studio QA (isolated temp QA project, restoring user's real project in `finally`) and commit `feat: add cross-platform installer, PyInstaller spec, multi-OS CI, and v3.0.0 docs`.**
