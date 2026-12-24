# Motion Resolve v3.0.0 — Pro Studio Overhaul Design Specification

**Date:** 2026-12-24
**Repository:** `/Users/audiovisual/Downloads/Zabid/motion-resolve` (`zabid-coder/motion-resolve`)
**Target Release:** `v3.0.0` (macOS + Windows)
**Selected Approach:** Approach 1 — Core Resolve/Fusion Engine Hardening, Non-Blocking DaVinci Studio Dark PyQt6 Refresh, Cross-Platform Installer & Single-Spec All-Platform Packaging

---

## 1. Goals & Success Criteria

Motion Resolve `v2.1.0` already has a strong declarative Fusion spline compiler (73 templates, 45 presets, 127 tests), but real-world production use in DaVinci Resolve Studio exposes 8 verified critical bugs, UI main-thread stalls, macOS installer breakage, and a lack of CI/packaging.

**`v3.0.0` succeeds when:**
1. Every Resolve timeline operation (`Playhead`, `In/Out`, magnetic snap, batch Auto Captions, subtitle conversion) works reliably on **both `00:00:00:00` and standard `01:00:00:00` timelines**, across **23.976 / 24 / 25 / 29.97 DF / 30 / 59.94 DF / 60 fps**, and on **DaVinci Resolve Studio 18, 19, 20, and 21+**.
2. All 5 premium gradient presets render accurately in both the PyQt6 gallery preview and inside DaVinci Resolve Text+ shading, Bengali text never breaks conjuncts in either Templates or Presets/AnimationEngine, and 9:16 Undo/Redo/Duplicate preserve exact font sizes and line spacing.
3. The PyQt6 companion UI never freezes on Resolve connection checks or port diagnostics, uses a refined DaVinci Resolve Studio neutral obsidian dark aesthetic, supports global Undo/Redo shortcuts + live Auto Caption cancellation + true motion preview + hole-free filtered grids, and protects all 45 built-in presets.
4. `install.py` works cleanly on both macOS and Windows without hardcoded developer paths or cross-OS pollution, root stray binaries and dead code are removed, and GitHub Actions CI verifies Ubuntu/macOS/Windows and publishes smoke-tested macOS `.app` and Windows `.exe` release zips on `v*` tags.

---

## 2. Architecture & Component Boundaries

### 2.1 Centralized Metadata (`config.py`)
Create `config.py` at the repository root:
- `APP_NAME = "Motion Resolve"`
- `APP_VERSION = "3.0.0"`
- `APP_TAGLINE = "DaVinci Resolve Studio Motion & Caption Suite"`

All UI dialogs (`About`), CLI smoke tests (`main.py --smoke-test`), installer banners (`install.py`), and packaging specs (`Motion Resolve.spec`) import `APP_VERSION` from `config.py`.

---

### 2.2 Core Resolve & Timeline Engine

#### A. Unified Frame Coordinate Contract (`core/resolve_api.py`, `core/timeline_intelligence.py`, `core/auto_generator.py`)
- Add `ResolveBridge.get_timeline_start_frame(tl=None) -> int` using `tl.GetStartFrame()` when available, falling back to `timecode_to_frames(tl.GetStartTimecode(), fps, drop_frame=...)`.
- Add `ResolveBridge.get_playhead_absolute_frame(tl=None) -> int` returning absolute timeline frame (`timecode_to_frames(tl.GetCurrentTimecode(), fps, drop_frame=...)`). Keep `get_playhead_frame()` returning 0-based relative offset for backwards compatibility with existing callers/tests.
- Add `ResolveBridge.get_in_out_absolute_range(tl=None) -> Optional[Tuple[int, int]]` that normalizes Resolve's `GetMarkInOut()` output: if `in_f < start_frame` and `start_frame > 0`, shifts `(in_f + start_frame, out_f + start_frame)`.
- Add helper `_frame_matches_item(frame_rel, frame_abs, item)` and `_range_intersects_item(in_rel, out_rel, in_abs, out_abs, item)` used consistently across:
  - `get_target_clips("playhead")`
  - `get_target_clips("inout")`
  - `get_active_caption_metadata()`
  - `insert_text_plus_title(start_frame=..., end_frame=..., snap_to_footage=..., target_track=...)`
  - `AutoGenerator.convert_timeline_subtitles(..., filter_in_out=True)`
- Fix `timecode_to_frames()` and `frames_to_timecode()` to handle **SMPTE Drop-Frame (`;`)** accurately for `29.97` (drop 2 frames/min except every 10th minute) and `59.94` (drop 4 frames/min except every 10th minute) while keeping Non-Drop-Frame exact for all other rates.

#### B. Resolve 18 / 19 / 20 / 21 Setting Compatibility (`core/resolve_api.py`)
- Add `ResolveBridge.get_timeline_setting(key, default=None, tl=None)`:
  1. Try `tl.GetSetting(key)` (works on Resolve 18, 19, 20, 21).
  2. If `None`/unsupported, fall back to `tl.GetSettings().get(key)` (Resolve 20+/21).
  3. Return `default` on failure.
- Use `get_timeline_setting()` inside `get_timeline_fps()` (`"timelineFrameRate"`) and `get_timeline_resolution()` (`"timelineResolutionWidth"`, `"timelineResolutionHeight"`).

#### C. Dedicated Track Routing Without Conflicts (`core/resolve_api.py`, `core/auto_generator.py`)
- Extend `ResolveBridge.insert_text_plus_title(start_frame=None, end_frame=None, snap_to_footage=False, target_track=None)`:
  - When `target_track` is explicitly provided (as by `AutoGenerator`), skip `TimelineIntelligence.find_best_title_track()` and route directly to `max(2, int(target_track))`.
  - When `target_track` is `None`, compute via `TimelineIntelligence.find_best_title_track()` using absolute frames and enforce `>= 2`.
- In `AutoGenerator.generate_captions()`, pass `target_track=target_track_idx` to `insert_text_plus_title(...)` so `ResolveBridge` and `AutoGenerator` never compete over track placement.

#### D. Reliable Reconnect & Undo/Redo (`core/resolve_api.py`, `ui_qt/main_window.py`)
- `MainWindow._reconnect_resolve()` calls `self.bridge.reconnect()` (which resets module globals `_RESOLVE_INSTANCE` and `_FUSION_INSTANCE`) instead of constructing a fresh `ResolveBridge()` against stale globals.
- Wire global `Redo` (`QKeySequence.StandardKey.Redo`, i.e., `Cmd+Shift+Z` on macOS, `Ctrl+Y` / `Ctrl+Shift+Z` on Windows) alongside `Undo` in `MainWindow.keyPressEvent` and in the `···` utility menu.
- Emit/invoke a single `MainWindow.refresh_undo_redo_ui()` hook whenever any tab (`WorkspaceTab`, `TemplatesTab`, `TitlesTab`, `AutoTab`) pushes an undo/redo snapshot so Workspace Undo/Redo button states stay synchronized at all times.

---

### 2.3 Text+, Motion, Gradient & Bengali Engine

#### A. Gradient Presets — Preview & Resolve Shading (`ui_qt/tabs/titles_tab.py`, `core/text_plus_builder.py`)
- **Preview fix (`ui_qt/tabs/titles_tab.py:paint_gradient_fill`):** Clamp normalized float channels `[0.0, 1.0]` **before** multiplying by `255` (`int(max(0.0, min(1.0, float(v))) * 255)`), restoring full color rendering for `aurora_gradient_hero`, `gold_leaf_luxury`, `holo_prism_shine`, `liquid_chrome_y2k`, and `sunset_vaporwave`.
- **Resolve shading support (`core/text_plus_builder.py`):** When `style.get("gradient_overlay")` is present (dict or list of RGBA stops), configure Text+ Shading Element 1 gradient mode (`Type1 = 2` for Gradient, `GradientType1 = 0` Linear, `MappingAngle1` from angle, and `Gradient1` Fusion gradient table/stops via `set_input_safe` with clean fallback to the primary stop color if a mock/tool rejects gradient tables).

#### B. Aspect-Safe Size Round-Tripping & Explicit Line Spacing (`core/text_plus_builder.py`)
- **Prevent 1.35× compounding:** Compute `aspect_scale = self._get_aspect_font_scale()` (`1.35` on 9:16, `1.12` on 1:1, `1.0` on 16:9).
  - In `extract_style_from_clip()`: normalize the extracted `size` back to canonical 16:9 design space (`raw_size / aspect_scale`), so re-applying via Undo, Redo, Duplicate, or "Add From Timeline" produces the exact same Resolve `Size` without compounding.
- **Unambiguous Line Spacing:** In `apply_style()`:
  - If `"line_spacing_multiplier"` is present in `style`, clamp to `[0.4, 3.0]` and pass directly to `LineSpacingClone`.
  - Otherwise keep legacy `"line_spacing"` interpretation consistent: treat values in `[-0.6, 0.4]` as offsets (`1.0 + v`, with `abs(v) < 0.05` -> `1.05`) and values `> 0.4` as direct multipliers.
  - Update `TitlesTab` spinbox (`0.40–2.50`) to pass `"line_spacing_multiplier": float(ui_val)` directly so values like `1.50` or `2.00` never collapse to `0.50`.

#### C. Fusion RegID, Translucent Box Alpha & Bengali Conjunct Protection
- Replace `"MediaOutput"` with `"MediaOut"` in `core/text_plus_builder.py` (matching Fusion's actual RegID).
- In `extract_style_from_clip()` and `paste_clip_attributes()`, read/write `Opacity4` (falling back to `Alpha4` only if `Opacity4` is absent) so translucent background boxes round-trip faithfully.
- In `core/animation_engine.py:_apply_char_motion()`, inspect `StyledText` via `contains_bengali(text)`: if Bengali characters are present, never attach `StyledTextFollower` (which breaks matras/conjuncts); fall back cleanly to smooth whole-clip `slide_up_blur` / `fade_in_slow`.
- In `core/templates/motion_curves.py`: handle `"hold"` easing as a true step keyframe (flat outgoing tangent / hold interpolation) matching the preview's `cubic_bezier("hold")`.
- In `core/templates/fusion_compiler.py`: only set `merge.Blend = 1.0` after `_apply_follower(...)` succeeds; if follower attachment fails, keep standard `merge.Blend` fade animation so layers remain transparent on first/last frames.
- Consolidate `core/templates/motion_tokens.py`: remove duplicated/conflicting Bezier control point constants so `motion_curves.py` is the single source of truth for easing tokens while retaining `seconds_to_frame()` for compatibility.

---

### 2.4 Non-Blocking DaVinci Studio Pro Dark UI (`ui_qt/*`)

#### A. Background Resolve Monitor Worker (`ui_qt/resolve_worker.py` + `ui_qt/main_window.py`)
- Create a small, focused `ResolveStatusWorker(QObject)` running on a dedicated `QThread`:
  - Checks `bridge.is_alive()` / `bridge.reconnect()` and (when disconnected on macOS/Linux) runs `pgrep`/`lsof` port-conflict diagnostics off the GUI thread, emitting `connectionStateChanged(bool, str, str)` signals back to `MainWindow`.
- Deduplicate the 400ms playhead sync tick in `MainWindow._on_sync_timer_tick()`: query `get_active_caption_metadata()` **once** per tick and pass the resulting metadata into both `WorkspaceTab.sync_from_metadata(meta)` and the bottom status bar.
- Cleanly stop the worker thread on `MainWindow.closeEvent()`.

#### B. DaVinci Resolve Studio Obsidian Dark Theme (`ui_qt/styles.py`, `ui_qt/theme.py`)
- Replace legacy dark-purple colors (`#110e1e`, `#1a152d`, `#0c0916`) with neutral DaVinci Studio dark tones:
  - Base background: `#111215`
  - Card surface: `#181A1F`
  - Elevated surface: `#20232A`
  - Hairline borders: `#2A2E37` / `#383D49`
  - Studio primary accent: `#E8402C` (hover `#FF543F`, pressed `#C62E1C`)
  - Live status green: `#22C55E` / Preview amber: `#F59E0B`
- Keep all exported token names in `ui_qt/theme.py` backwards-compatible so existing widgets and tests keep working seamlessly.
- Make shortcut hints OS-aware (`⌘Z / ⇧⌘Z` on macOS, `Ctrl+Z / Ctrl+Y` on Windows/Linux).
- Fix `launch()` to display the bundled-font installation notice via `window.set_status(fonts_note)` instead of creating a stray default `QStatusBar`.

#### C. Tab Workflow & Bug Fixes
1. **Auto Captions (`ui_qt/tabs/auto_tab.py`, `core/subtitle_parser.py`):**
   - Add `position="end"` parameter to `SubtitleParser.move_word(plan, from_idx, to_idx, word_idx, position="end")`; when `position="start"`, insert at index `0`. Update `_on_shift_right` to pass `position="start"` so `"A B" | "C D"` becomes `"A" | "B C D"`.
   - Expose a live **Cancel** button during `AutoGenerator.generate_captions()` wired to a `self._cancel_requested` flag passed via `cancel_check`.
   - Initialize the active style label from `self.active_style.get("name")` instead of hardcoding `"Hormozi Bold Yellow"`.
   - When motion mode is `"From Style"`, honor `self.active_style.get("animation_out")` instead of hardcoding `"slide_down"`.
2. **Workspace (`ui_qt/tabs/workspace_tab.py`, `ui_qt/widgets/canvas_view.py`):**
   - Fix `align_left`/`align_center`/`align_right` undo/redo snapshots to record `horizontal_anchor` (`-1.0`, `0.0`, `1.0`) matching `TextPlusBuilder.apply_style`.
   - Push modify undo snapshots on canvas text edit commit and drag-reposition release.
   - Fix `_on_auto_motion_clicked` in batch In/Out mode to pass `continuity=False` so directions alternate cleanly across clips (`up`, `down`, `left`, `right`, ...).
   - Upgrade `CanvasView` Play Preview button to animate using the currently selected IN/OUT motion mode & direction (Slide, Bounce, Fade, Scale, Shake, Jitter) instead of a hardcoded slide-up/down.
3. **Presets (`ui_qt/tabs/titles_tab.py`, `core/style_manager.py`):**
   - Mark every style loaded from `data/styles/` with `"is_builtin": True` (and never show the `×` delete button on built-in presets, replacing the stale 27-item `default_ids` whitelist).
   - Switch the title composer input to a compact 2-line `QPlainTextEdit` (preserving `\n`) so `Template 2` and `Template 3` work as multi-line layouts.
   - Preserve `hero_font` on `Insert Title` and avoid uppercasing script fonts (`Pinyon Script`, `Dancing Script`, etc.).
   - Deep-copy `self.active_style` before font pairing overrides and cache `_base_font_pair` so selecting `"Auto"` restores the preset's original fonts cleanly.
   - Reflow visible cards in `QGridLayout` whenever category/search filters change (zero blank grid holes).
4. **Templates (`ui_qt/tabs/templates_tab.py`):**
   - Reflow visible template cards in `QGridLayout` when filtering by category or search query (zero blank grid holes).
   - Notify `MainWindow.refresh_undo_redo_ui()` after template apply/undo/redo.

---

### 2.5 Cross-Platform Installer, Repo Hygiene & Packaging

#### A. Clean OS-Aware `install.py`, `core/paths.py`, `core/font_installer.py`, `Motion Resolve.py`
- **`install.py`:**
  - **macOS (`Darwin`):** Install a single clean `Motion Resolve.py` launcher into macOS Resolve Scripts dirs (`Comp`, `Edit`, `Utility`), prepending `APP_DIR` to `sys.path` **before** importing `core.paths`, setting `RESOLVE_SCRIPT_API` & `RESOLVE_SCRIPT_LIB`, and launching `main.py` detached. Never create `C:\ProgramData`, never write Windows `explorer.exe` `.lua` files, never copy `.bat` onto macOS Desktop.
  - **Windows (`Windows`):** Install launchers into `%APPDATA%` (and `%PROGRAMDATA%` only if writable), dynamically generate `Launch Motion Resolve.bat` using `%~dp0` + discovered Python executable (zero hardcoded `G:\Zabid` or `C:\Users\zabid` paths), and create Desktop shortcut on Windows only.
  - Add `--uninstall` flag to cleanly remove installed launchers.
- **`core/paths.py`:** Set `RESOLVE_SCRIPT_API` and `RESOLVE_SCRIPT_LIB` for macOS, Windows, and Linux; pass `CREATE_NO_WINDOW` in `find_system_python()` on Windows; support frozen PyInstaller bundles (`sys.frozen` / `sys._MEIPASS`) cleanly for reading `data/` & `resources/` while writing user styles/templates to `~/.motion_resolve/`.
- **`core/font_installer.py`:** Replace `os.system("fc-cache -f ...")` on Linux with `subprocess.run(["fc-cache", "-f", ...], check=False)`.
- **`main.py`:** Support `--smoke-test` CLI flag (verifies PyQt6 + core modules + 73 templates + 45 presets load cleanly without requiring a display server or Resolve, prints JSON `{"success": true, "version": "3.0.0", "templates": 73, "presets": 45}`, exits `0`).

#### B. Repo Hygiene
- Remove stray root artifacts: `EasyMotion-Toolkit-Full-A....pdf`, `tab1_workspace_v17.png`, `tab2_templates_v17.png`, `tab3_presets_v17.png`, `tab4_auto_v17.png`.
- Remove unused widget `ui_qt/widgets/template_preview_canvas.py` and dead legacy rendering helpers in `ui_qt/widgets/template_canvas_area.py`.
- Add `requirements.txt`, `requirements-dev.txt`, `CHANGELOG.md`, updated `README.md`, and complete `.gitignore` (`.venv/`, `build/`, `dist/`, `*.egg-info/`, `.env`, etc.).

#### C. Single-Spec Packaging & Multi-OS CI
- **`Motion Resolve.spec`:** Unified PyInstaller spec bundling `data/` (73 templates + 45 presets), `resources/fonts/`, and `PyQt6` into:
  - macOS: `dist/Motion Resolve.app` (`BUNDLE`)
  - Windows: `dist/Motion Resolve/Motion Resolve.exe` (`COLLECT`)
- **`.github/workflows/build.yml`:**
  - `Verify` matrix on `ubuntu-latest` (with `QT_QPA_PLATFORM=offscreen`), `macos-latest`, `windows-latest`: `ruff` syntax/undefined-name lint + full `pytest -q tests`.
  - On `v*` tags: `Package macOS` (PyInstaller + `--smoke-test` + `Motion-Resolve-macOS.zip`), `Package Windows` (PyInstaller + `--smoke-test` + `Motion-Resolve-Windows.zip`), and `Publish GitHub Release` (`softprops/action-gh-release@v2`).

---

### 2.6 After Effects-Grade Art Direction Overhaul (Individual Templates, Presets, Motion, Color & Typography)

Audit of `docs/qa/contact-sheet-presets.jpg` and `docs/qa/contact-sheet-templates.jpg` revealed why the existing 73 templates and 45 presets felt generic ("AI slop"): microscopic lower-thirds floating in black voids, flat grey boxes, crushed zero-tracking presets (`CUTONTHE`, `MAKETHECUT`), nearly invisible dim luxury presets, duplicate plain white/yellow clones, and identical single-line slide animations.

**`v3.0.0` elevates both the rendering engine and every individual asset to true After Effects broadcast/agency quality:**

1. **Template Renderer & Compiler Visual Primitives (`core/templates/scene.py`, `core/templates/fusion_compiler.py`, `ui_qt/widgets/template_canvas_area.py`, `core/templates/theme_tokens.py`):**
   - **2-Stop Gradient Shapes (`gradient_end` + `gradient_angle`):** Compiles to native Fusion `Background` (`Type = "Horizontal"` / `"Vertical"` with dual corner colors) and draws identically via `QLinearGradient` in the PyQt preview.
   - **Optical Bloom (`soft_glow: {gain, size, threshold}`):** Compiles to a native Fusion `SoftGlow` node in `fusion_compiler.py` (with graceful mock fallback) and matches with a crisp soft aura pass in `template_canvas_area.py`.
   - **Broadcast Glass Borders (`border_color`, `border_width`):** Crisp hairline glass strokes on shapes in both Fusion (`RectangleMask` border overlay) and PyQt preview.
   - **Curated Studio Theme Palettes:** Add `swiss_vermilion` (`#0B0C10` / `#F4EFE6` / `#E8402C`), `a24_cinema` (`#0E0D0C` / `#F5EFE4` / `#D4A359`), `vox_editorial` (`#121210` / `#FFFDF7` / `#F2C94C`), and `dhaka_heritage` (`#140F0D` / `#FAF3E6` / `#D95338` + `Hind Siliguri`) to `GLOBAL_THEMES`.
2. **Individual Art Direction of All 45 Presets (`data/styles/*.json` + `scripts/upgrade_presets_ae.py`):**
   - Eliminate all squished kerning (`character_spacing >= 0.98` everywhere), restore high-luminance legibility on every luxury/HUD preset, and equip all 5 gradient presets with vibrant multi-stop `gradient_overlay` palettes.
   - Give every preset a distinct typography pairing using cross-platform bundled OFL fonts (`Syne`, `Barlow`, `Playfair Display`, `DM Serif Display`, `JetBrains Mono`, `Pinyon Script`, `Hind Siliguri`, `Noto Sans Bengali`), tailored color harmony, grounded shadows/glows, and authentic motion entrance/exit physics.
   - Elevate all 5 Bengali presets to flagship Bangladeshi documentary & creator art direction (`Hind Siliguri Bold` / `Noto Sans Bengali Bold`, conjunct-safe motion, generous line-height).
3. **Individual Art Direction of All 73 Templates (`data/templates/**/*.json` + `scripts/build_signature_pack.py` + `scripts/build_trend_pack.py` + `scripts/overhaul_ae_templates.py`):**
   - Upgrade all 19 Signature + Trend 2026 templates individually with confident broadcast scale (`+35–60%` on previously tiny lower-thirds/locators/tags), multi-plane visual depth (gradient glass plates, crisp 1px borders, optical `soft_glow` accents, subtle ghost backdrop typography), and layered After Effects choreography (accent bar draw → plate wipe → clip-masked headline rise → blur-tracked eyebrow → subtle hold breathe → staggered reverse exit).
   - Art-direct all 54 category templates across `agency`, `cinematic`, `documentary`, `editorial`, `kinetic`, `minimal`, `podcast`, `saas`, and `social` so every category has cohesive cinema/agency color systems, bundled cross-platform typography pairings, readable screen presence, and non-repetitive motion design.
   - Regenerate fresh visual QA contact sheets (`docs/qa/contact-sheet-presets.jpg`, `docs/qa/contact-sheet-templates.jpg`) and inspect them visually before release.

---

## 3. Verification Strategy

1. **Automated Unit & Regression Tests (`pytest -q tests`):**
   - Preserve all 127 existing tests + add dedicated regression test suites covering:
     - `01:00:00:00` timeline frame offset targeting (`playhead`, `inout`, magnetic snap, subtitle conversion) and 29.97/59.94 Drop-Frame timecode math
     - Resolve 18/19 `GetSetting(key)` fallback
     - `AutoGenerator` dedicated track routing without conflict + live Cancel
     - 5 gradient presets pixel color verification (non-black/vibrant) + Resolve `Gradient1` shading writes
     - 9:16 Undo/Redo/Duplicate size preservation (no 1.35× inflation) + line spacing `> 1.40` non-collapse
     - `Opacity4` translucent box extract/paste round-trip + `"MediaOut"` RegID
     - Bengali conjunct guard in `AnimationEngine._apply_char_motion`
     - `Shift Right` word ordering (`"A" | "B C D"`), built-in preset deletion protection (all 45), grid reflow without holes, font pairing `"Auto"` restore, and `install.py` dry/temp-dir tests for both macOS and Windows
     - `main.py --smoke-test` JSON contract
2. **Local Packaging Verification:** Build `dist/Motion Resolve.app` via PyInstaller on this Mac and run `"dist/Motion Resolve.app/Contents/MacOS/Motion Resolve" --smoke-test`.
3. **Live DaVinci Resolve Studio Smoke QA:** Against an isolated temporary QA project (strictly restoring the user's real project in `finally`), verify live connection, `01:00:00:00` playhead title insertion, gradient preset apply, template apply, and Undo/Redo.
4. **Multi-OS CI & Release Verification:** Merge to `main`, push `v3.0.0`, and verify all 6 GitHub Actions jobs (`Verify` × 3, `Package macOS`, `Package Windows`, `Publish GitHub Release`) pass green.
