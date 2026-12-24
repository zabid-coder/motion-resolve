# Changelog

## v3.0.0 — Pro Studio Overhaul & After Effects Art Direction

### Core Resolve & Motion Engine Fixes
- **Unified `01:00:00:00` Frame Coordinates:** Fixed playhead targeting, In/Out targeting, magnetic cut snapping, and subtitle In/Out conversion on standard `01:00:00:00` timelines.
- **SMPTE Drop-Frame Timecode:** Accurate 29.97 DF and 59.94 DF frame math (`timecode_to_frames` / `frames_to_timecode`).
- **DaVinci Resolve Studio 18 / 19 / 20 / 21 Compatibility:** Added `get_timeline_setting()` supporting both `GetSetting(key)` and `GetSettings()`.
- **AutoGenerator Dedicated Track Fix:** Passed explicit `target_track` into `insert_text_plus_title()` so batch caption generation never conflicts with track routing or deletes new captions.
- **9:16 Undo / Redo / Duplicate Size Preservation:** Normalized extracted font size by aspect factor (`1.35x` / `1.12x`) so repeated Undo/Redo/Duplicate cycles never compound font size.
- **Explicit Line Spacing Multiplier:** Prevented line overlap collapse for line spacing values above `1.40`.
- **Real Text+ Gradient Shading & Translucent Box Round-Trip:** Wired `gradient_overlay` to Text+ Shading Element 1 (`Type1 = 2`, `Gradient1` stops), fixed `Opacity4` extraction/pasting, and corrected Fusion `"MediaOut"` RegID lookup.
- **Bengali Conjunct Protection Everywhere:** Guarded `AnimationEngine._apply_char_motion()` with `contains_bengali()` so per-letter followers never break Bengali conjuncts/matras.
- **Fusion Spline & Compiler Polish:** Added true step `"hold"` keyframes, unified `motion_tokens.py` handles with `motion_curves.py`, and guarded `merge.Blend` if a follower fails to attach.

### After Effects-Grade Art Direction (All 45 Presets & All 73 Templates)
- **New Visual Primitives:** Added vertical/horizontal 2-stop gradient plates, native Fusion `SoftGlow` optical bloom (`MR_Glow_*`) with matching Qt preview, and 4 new curated studio themes (`Swiss Vermilion`, `A24 Cinema`, `Vox Editorial`, `Dhaka Heritage`).
- **45 Individually Art-Directed Presets:** Fixed black gradient clamping in preview, eliminated squished kerning (`character_spacing >= 0.99`), standardized on cross-platform bundled OFL studio fonts (`Syne`, `Barlow`, `Playfair Display`, `DM Serif Display`, `Pinyon Script`, `JetBrains Mono`, `Hind Siliguri`, `Noto Sans Bengali`), and elevated all 5 Bengali presets.
- **73 Broadcast-Scale Templates:** Boosted timid/microscopic lower-thirds and locators, added glass gradient plates + 1px borders + optical bloom, and regenerated verified QA contact sheets (`docs/qa/`).

### DaVinci Studio Obsidian Dark UI & Workflow Fixes
- **Non-Blocking Resolve Diagnostics:** Moved `pgrep`/`lsof`/`tasklist` checks onto a dedicated `QThread` worker (`ui_qt/resolve_worker.py`) and deduplicated 400ms playhead polling.
- **DaVinci Studio Obsidian Dark Theme:** Neutral studio obsidian surfaces (`#111215` / `#181A1F`) with studio vermilion accents (`#E8402C`).
- **Workflow Fixes:** Fixed Auto Captions `Shift Right` reading order, added live batch **Cancel** button, respected style exits in `"From Style"` mode, fixed true Resolve reconnect, wired global Undo + Redo shortcuts, protected all 45 built-in presets from deletion, fixed hole-free `QGridLayout` reflow on filter, restored original fonts when Font Pairing = `"Auto"`, and added undo snapshots for canvas text/drag edits and alignment.

### Cross-Platform Installer, Packaging & CI
- Rewrote `install.py` with strict macOS vs Windows branching (`sys.path` fix, no `C:\ProgramData` or `.bat` on macOS) and `--uninstall`.
- Made `Launch Motion Resolve.bat` portable (`%~dp0`).
- Removed stray root binaries and dead legacy preview code; added `config.py`, `requirements.txt`, `requirements-dev.txt`, `main.py --smoke-test`, `Motion Resolve.spec`, and multi-OS `.github/workflows/build.yml` releasing macOS `.app` and Windows `.exe` archives.
