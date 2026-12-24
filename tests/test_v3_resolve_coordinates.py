"""Task 2 regression tests: 01:00:00:00 coordinates, Drop-Frame TC, Resolve 18/19 settings, and AutoGenerator track routing."""

from core.auto_generator import AutoGenerator
from core.resolve_api import ResolveBridge
from core.subtitle_parser import SubtitleCue


class _FakeTool:
    def GetAttrs(self):
        return {"TOOLS_RegID": "TextPlus"}


class _FakeComp:
    def FindTool(self, name):
        return _FakeTool() if name == "Template" else None

    def GetToolList(self):
        return {1: _FakeTool()}


class _FakeItem:
    def __init__(self, start, end, name="Clip", track=2, is_text=True):
        self._start = start
        self._end = end
        self._name = name
        self._track = track
        self._is_text = is_text

    def GetStart(self):
        return self._start

    def GetEnd(self):
        return self._end

    def GetName(self):
        return self._name

    def GetTrackTypeAndIndex(self):
        return ("video", self._track)

    def GetFusionCompCount(self):
        return 1 if self._is_text else 0

    def GetFusionCompByIndex(self, idx):
        return _FakeComp() if self._is_text else None


class _FakeResolve18Timeline:
    """Resolve 18/19 style timeline: GetSetting(key) only, no GetSettings(), starts at 01:00:00:00 (24fps -> 86400)."""

    def __init__(self):
        self.tracks = {
            1: [_FakeItem(86400, 86520, name="A_Roll.mov", track=1, is_text=False)],
            2: [_FakeItem(86420, 86490, name="Title_1", track=2, is_text=True)],
        }
        self.subtitles = [
            _FakeItem(86410, 86450, name="Hello world", track=1, is_text=False),
            _FakeItem(86600, 86640, name="Outside range", track=1, is_text=False),
        ]
        self.current_tc = "01:00:02:00"  # absolute frame 86448 (relative 48)
        self.marks = {"video": {"in": 10, "out": 80}}  # 0-based relative marks from Resolve
        self.moved_calls = []
        self.deleted_calls = []
        self.locks = {}
        self.inserted = []

    def GetSetting(self, key):
        return {
            "timelineFrameRate": "24",
            "timelineResolutionWidth": "1920",
            "timelineResolutionHeight": "1080",
        }.get(key)

    def GetStartTimecode(self):
        return "01:00:00:00"

    def GetStartFrame(self):
        return 86400

    def GetCurrentTimecode(self):
        return self.current_tc

    def GetMarkInOut(self):
        return self.marks

    def SetMarkInOut(self, start, end):
        self._last_mark = (start, end)
        return True

    def ClearMarkInOut(self):
        return True

    def GetTrackCount(self, track_type):
        if track_type == "subtitle":
            return 1
        return max(self.tracks.keys())

    def AddTrack(self, track_type):
        if track_type == "video":
            nxt = max(self.tracks.keys()) + 1
            self.tracks[nxt] = []
            return True
        return False

    def GetItemListInTrack(self, track_type, idx):
        if track_type == "subtitle":
            return list(self.subtitles)
        return list(self.tracks.get(idx, []))

    def GetIsTrackLocked(self, track_type, idx):
        return self.locks.get(idx, False)

    def SetTrackLock(self, track_type, idx, locked):
        self.locks[idx] = bool(locked)
        return True

    def InsertFusionTitleIntoTimeline(self, name):
        # Resolve inserts onto topmost unlocked track
        unlocked = [t for t in sorted(self.tracks.keys(), reverse=True) if not self.locks.get(t, False)]
        tr = unlocked[0] if unlocked else max(self.tracks.keys())
        st, en = getattr(self, "_last_mark", (86448, 86520))
        item = _FakeItem(st, en, name="Text+", track=tr, is_text=True)
        self.tracks[tr].append(item)
        self.inserted.append(item)
        return item

    def MoveItems(self, items, target):
        self.moved_calls.append((items, target))
        for it in items:
            old_tr = it._track
            new_tr = int(target["trackIndex"])
            if it in self.tracks.get(old_tr, []):
                self.tracks[old_tr].remove(it)
            it._track = new_tr
            self.tracks.setdefault(new_tr, []).append(it)
        return True

    def DeleteClips(self, items):
        self.deleted_calls.append(items)
        for it in items:
            if it in self.tracks.get(it._track, []):
                self.tracks[it._track].remove(it)
        return True

    def GetSelectedClips(self):
        return []


def _bridge_for(tl):
    b = ResolveBridge.__new__(ResolveBridge)
    b.resolve = None
    b.fusion = None
    b._undo_history = []
    b._redo_history = []
    b.get_current_timeline = lambda: tl
    return b


def test_resolve_18_get_setting_fallback():
    tl = _FakeResolve18Timeline()
    b = _bridge_for(tl)
    assert b.get_timeline_fps() == 24.0
    assert b.get_timeline_resolution() == (1920, 1080)


def test_target_clips_on_01_hour_timeline_playhead_and_inout():
    tl = _FakeResolve18Timeline()
    b = _bridge_for(tl)

    playhead_clips = b.get_target_clips("playhead")
    assert len(playhead_clips) == 1
    assert playhead_clips[0].GetName() == "Title_1"

    inout_clips = b.get_target_clips("inout")
    assert len(inout_clips) == 1
    assert inout_clips[0].GetName() == "Title_1"


def test_magnetic_snap_on_01_hour_timeline():
    tl = _FakeResolve18Timeline()
    b = _bridge_for(tl)

    item = b.insert_text_plus_title(snap_to_footage=True)
    assert item is not None
    assert item.GetStart() == 86400
    assert item.GetEnd() == 86520


def test_auto_generator_dedicated_track_no_conflict_and_inout_filter():
    tl = _FakeResolve18Timeline()
    # Add an extra empty V2 gap? V2 already has Title_1 (86420..86490), so AutoGenerator adds V3.
    # Put cue at 86500..86550 where V2 is FREE: previously insert_text_plus_title moved it from V3 to V2
    # and AutoGenerator then deleted it as a placement failure!
    b = _bridge_for(tl)
    gen = AutoGenerator(bridge=b)
    gen.builder.apply_style = lambda item, style, text_override=None: True
    gen.animator.apply_motion_preset = lambda item, **kw: True

    cues = [SubtitleCue(86500, 86550, "Test Caption")]
    created = gen.generate_captions(cues, {"name": "Test"}, layouts_only=True)
    assert len(created) == 1
    assert created[0].GetTrackTypeAndIndex() == ("video", 3)
    assert tl.deleted_calls == []

    # Subtitle In/Out filter on 01:00:00:00 timeline (marks 10..80 -> 86410..86480 -> matches "Hello world" only)
    converted = gen.convert_timeline_subtitles({"name": "Test"}, filter_in_out=True, layouts_only=True)
    assert len(converted) == 1


def test_drop_frame_timecode_accuracy():
    # SMPTE 29.97 DF: at minute 01, frames 00 and 01 are dropped, so 00:01:00;02 == frame 1800
    assert ResolveBridge.timecode_to_frames("00:01:00;02", 29.97) == 1800
    assert ResolveBridge.timecode_to_frames("00:10:00;00", 29.97) == 17982
    assert ResolveBridge.frames_to_timecode(1800, 29.97, drop_frame=True) == "00:01:00;02"
    assert ResolveBridge.frames_to_timecode(17982, 29.97, drop_frame=True) == "00:10:00;00"
    # Non-drop remains exact
    assert ResolveBridge.timecode_to_frames("01:00:00:00", 24.0) == 86400
    assert ResolveBridge.frames_to_timecode(86400, 24.0) == "01:00:00:00"
