"""Tool definitions of the edit__ tools."""
from .common import B, I, N, S, T

IDS = {"type": "array", "items": S}
WHEN = {"type": ["integer", "string"], "description": "Absolute timeline frame or timecode like 01:00:12:05"}
CONFIRM = {"type": "boolean", "description": "Omit for a preview. Set true only after the user approves."}
TIMELINE = {"type": "string", "description": "With confirm=true: the timeline named in the preview. The edit is "
            "refused if another timeline is current."}
SEGMENTS = {"type": "array", "items": {"type": "object", "properties": {"start": N, "end": N, "text": S},
                                       "required": ["start", "end", "text"]},
            "description": "Caption lines in seconds; a newline in text is kept as a line break. Omit to transcribe "
            "`path` instead."}
INPUTS = {"type": "object", "description": "Text+ inputs by id, set after the other style arguments: a number, a "
          "string or [x, y], e.g. {\"Enabled2\": 1, \"Thickness2\": 0.05, \"Red2\": 0} for a black outline. Not "
          "StyledText (the text comes from the segments)."}
LINES = {"line_split": {"type": "string", "enum": ["stack", "sequence"],
                        "description": "Text longer than max_chars: stack (default) wraps it onto lines shown one "
                        "under another, at most max_lines at once; sequence shows one line after another"},
         "max_lines": {"type": "integer", "minimum": 1,
                       "description": "Lines on screen at once with stack (default 2)"}}
TOOLS = [
    T("doctor", "Check Python, FFmpeg, transcription, the upstream engine and the live Resolve bridge."),
    T("timeline_summary", "Compact health check of the current timeline: per-track counts, gaps, overlaps, "
      "transitions and reused source clips, with timecodes. Run before editing. limit caps listed issues.",
      {"limit": I}),
    T("inspect_range", "Items between two points (frames or timecodes). details=true adds grade, transform, "
      "fades, speed and markers per item. source_start is in the clip's own frames; a clip at another frame rate "
      "also has clip_fps (frames stays timeline frames).", {"start": WHEN, "end": WHEN, "details": B}, ["start", "end"]),
    T("find_media", "Search the media pool by name. Returns id, name, frames, fps.", {"query": S, "limit": I}),
    T("snapshot_timeline", "Duplicate the current timeline as a timestamped backup and stay on the original.",
      {"label": S}),
    T("place_clips", "Put media-pool clips on the timeline at exact frames. Source range is [start_frame, end_frame) "
      "in the clip's own frames, inside the clip. On the timeline its length is in timeline frames: a clip at another "
      "frame rate is converted (30 fps on a 60 fps timeline takes twice as many frames); the preview's frames gives "
      "it. Refuses anything that would overwrite existing items or another clip of the same call. Video and audio of the "
      "same clip, range and record placed as separate parts (media_type 1 and 2, e.g. video on V3, audio on A1) are "
      "linked; link=false keeps them apart.",
      {"clips": {"type": "array", "items": {"type": "object", "properties": {
          "clip": S, "start_frame": I, "end_frame": I, "record": WHEN, "track_index": I,
          "media_type": {"type": "integer", "enum": [1, 2], "description": "1 video only, 2 audio only"}},
          "required": ["clip", "record"]}}, "link": B, "confirm": CONFIRM, "timeline": TIMELINE}, ["clips"]),
    T("move_item", "Move a clip (and its linked audio/video) to a new frame or track. Builds the replacement first and "
      "copies grade, transform, audio levels, fades, colour, flags and markers onto it. Keyframes are not copied. A clip "
      "at another frame rate keeps its source range.",
      {"item_id": S, "record": WHEN, "track_index": I, "include_linked": B, "confirm": CONFIRM, "timeline": TIMELINE},
      ["item_id", "record"]),
    T("trim_item", "Trim a clip (and its linked audio/video). Positive frames shorten that end, negative extend it "
      "into spare source media. Same settings-preserving method as move_item. Frames are timeline frames; for a clip at "
      "another frame rate they must make whole source frames (30 fps on a 60 fps timeline: even numbers).",
      {"item_id": S, "head_frames": I, "tail_frames": I, "include_linked": B, "confirm": CONFIRM, "timeline": TIMELINE},
      ["item_id"]),
    T("ripple_trim", "Shorten clips' ends by tail_frames and pull everything after them earlier on all tracks, so the "
      "gaps stay the same. Works on Text+ titles and generators: nothing is rebuilt, so text, style, fades and "
      "keyframes stay. Video items without linked audio only.",
      {"item_ids": IDS, "tail_frames": I, "confirm": CONFIRM, "timeline": TIMELINE}, ["item_ids", "tail_frames"]),
    T("set_enabled", "Disable or enable clips: a reversible alternative to deleting them.",
      {"item_ids": IDS, "enabled": B}, ["item_ids", "enabled"]),
    T("set_fades", "Set video or audio fade-in/out lengths in frames on clips, with read-back. An end you leave out "
      "keeps its current length. Resolve bug: fades are only saved on clips where the user has dragged a fade "
      "handle by hand at least once; otherwise they are lost on restart.",
      {"item_ids": IDS, "fade_in": I, "fade_out": I}, ["item_ids"]),
    T("add_transition", "Add a native transition at the start or end of a clip (Resolve 21.1+). Needs spare source "
      "frames on the side the alignment covers (center: both; right: after the outgoing clip; left: before the "
      "incoming clip); with none on that side it refuses, and right is always added at the incoming clip's start, "
      "left at the outgoing clip's end (a Resolve bug renders one side black otherwise). Previews first (cut, "
      "expected span, spare source frames in timeline frames); confirm makes a backup timeline, adds it and "
      "checks what Resolve made. On a video clip, linked audio at the same cut gets a "
      "matching crossfade (audio_type, default 'Cross Fade +3 dB') unless include_linked is false. With no linked audio, "
      "unlinked audio of the same source and range at the cut counts as linked; other audio there gets a warning.",
      {"item_id": S, "type": S, "position": {"type": "string", "enum": ["start", "end"]},
       "alignment": {"type": "string", "enum": ["left", "center", "right"]},
       "duration": {"type": "integer", "minimum": 1, "description": "Frames; leave out for Resolve's default"},
       "category": {"type": "string", "enum": ["simple", "fusion", "ofx", "audio"]}, "include_linked": B,
       "audio_type": S, "confirm": CONFIRM,
       "timeline": TIMELINE}, ["item_id"]),
    T("set_audio", "Set clip volume (dB) and/or pan (-100..100) on audio items, with read-back.",
      {"item_ids": IDS, "volume_db": N, "pan": N}, ["item_ids"]),
    T("normalize_audio", "Normalize audio clips with Resolve's own loudness modes (e.g. 'EBU R128', 'YouTube').",
      {"item_ids": IDS, "mode": S, "target_level": N, "target_loudness": N,
       "independent": {"type": "boolean", "description": "Level each clip separately instead of keeping balance"},
       "confirm": CONFIRM, "timeline": TIMELINE}, ["item_ids"]),
    T("set_speed", "Change clip speed (percentage, 0 = freeze). Doesn't ripple the timeline.",
      {"item_id": S, "percentage": N, "confirm": CONFIRM, "timeline": TIMELINE}, ["item_id", "percentage"]),
    T("copy_grade", "Copy one clip's grade onto other clips.",
      {"from_id": S, "to_ids": IDS, "confirm": CONFIRM, "timeline": TIMELINE}, ["from_id", "to_ids"]),
    T("add_markers", "Add several timeline markers at once, read back. Every marker needs a name: Resolve 21.2 "
      "refuses markers without one.",
      {"markers": {"type": "array", "items": {"type": "object", "properties": {
          "at": WHEN, "name": S, "note": S, "color": S, "duration": I}, "required": ["at", "name"]}}}, ["markers"]),
    T("add_audio_markers", "Mark silences or musical onsets found in a file. dry_run only lists them. Measurements, "
      "not edit decisions. timeline_offset_frames is where the file starts relative to the timeline start.",
      {"path": S, "kind": {"type": "string", "enum": ["silence", "beats"]}, "timeline_offset_frames": I,
       "color": S, "noise_db": N, "min_duration": N, "max_markers": I, "dry_run": B}, ["path", "kind"]),
    T("add_captions", "Editable Text+ captions at exact times and lengths, from segments or by transcribing `path`. "
      "record is where the audio starts (default timeline start). Each caption is a small timeline in a bin, "
      "placed like a clip; long text is wrapped onto lines one under another (line_split). box puts a dark box "
      "behind the text. dry_run only lists them.",
      {"path": S, "segments": SEGMENTS, "record": WHEN, "track_index": I, "max_chars": I, "model": S, "language": S,
       "font": S, "style": {"type": "string", "description": "font style, e.g. Regular (Text+ defaults to Semibold)"},
       "size": N, "x": {"type": "number", "description": "0-1 from the left; 0.5 is the centre"},
       "y": {"type": "number", "description": "0-1 from the bottom; with anchor=bottom, where the caption's bottom "
             "edge sits"},
       "inputs": INPUTS,
       "match": {"type": "string", "description": "id of a Text+ title or caption to copy every input from (font, "
                 "size, position, colour, outline...), not its text; the other style arguments override it"},
       "anchor": {"type": "string", "enum": ["bottom", "center"], "description": "bottom (default): extra lines grow "
                  "upward from y; center: the text block is centred on y"},
       "box": {"type": ["boolean", "object"], "description": "dark box behind the text (Text+ shading element 4). "
               "On by default (without match, which keeps its own); true: black at 40 %, one box per line, padding "
               "[0.01, 0.05], round 0.15; an object changes some of these; false: no box",
               "properties": {"per": {"type": "string", "enum": ["line", "caption"],
                                      "description": "a box per line (default) or one around the whole caption"},
                              "opacity": {"type": "number", "minimum": 0, "maximum": 1},
                              "color": {"type": "array", "items": N, "minItems": 3, "maxItems": 3,
                                        "description": "[red, green, blue], 0-1"},
                              "padding": {"type": ["number", "array"], "items": N,
                                          "description": "Text+ extend, a number or [horizontal, vertical]; 0.01 "
                                          "is about half a pixel at 1080p"},
                              "round": {"type": "number", "minimum": 0, "maximum": 1,
                                        "description": "corner rounding"}}},
       "line_spacing": {"type": "number", "description": "Text+ LineSpacing (1 is the font's own); a box per line "
                        "sets 1.25 unless given, so the line boxes don't overlap"},
       "folder": {"type": "string", "description": "top-level bin for the caption timelines (default: Captions "
                  "(Resolve Creative Editor)); a scratch run passes its own _RCE_ bin"},
       "dry_run": B, "confirm": CONFIRM, "timeline": TIMELINE, **LINES}),
    T("list_captions", "Captions on the current timeline (from add_captions), in time order: n, text, in/out, "
      "frames, track and the ids of its parts. Filter by text (case-insensitive), a time range or track_index. Use "
      "it to find the caption the user means before shift_captions.",
      {"text": S, "start": WHEN, "end": WHEN, "track_index": I, "limit": I}),
    T("shift_captions", "Move a caption (all its parts) by a signed time, and by default every later caption on its "
      "track by the same amount (following=false: only this one). Positive is later. Other tracks don't move. "
      "Refuses to land on another clip or before the timeline start. Each part is rebuilt with its settings.",
      {"caption": {"type": ["integer", "string"], "description": "n from list_captions, or the id of any part"},
       "seconds": N, "frames": I, "following": B, "confirm": CONFIRM, "timeline": TIMELINE}, ["caption"]),
    T("remove_captions", "Remove captions: every part off the track (no ripple). By default one backup, which "
      "still places the caption timelines, so they stay (delete_unused_captions frees them once the backup is "
      "gone). delete_timelines=true: no backup, and each caption's own timeline is deleted unless a timeline (older "
      "backups included) still places it (kept and named).",
      {"captions": {"type": "array", "items": {"type": ["integer", "string"]},
                    "description": "n from list_captions, or the id of any part"},
       "delete_timelines": B, "confirm": CONFIRM, "timeline": TIMELINE}, ["captions"]),
    T("delete_unused_captions", "Delete the caption timelines (from add_captions) that no timeline in the project "
      "places any more, e.g. after captions were deleted by hand. Preview lists them.",
      {"limit": I, "confirm": CONFIRM, "timeline": TIMELINE}),
    T("read_titles", "Text, style and state of Text+ titles and captions: kind (title or caption), track, in/out, "
      "enabled, fades, text, and font, style, size, x, y, anchor, colour and outline. all_inputs adds every Text+ "
      "input (for match or inputs elsewhere). Select by item_ids, or a time range and track (default: whole "
      "timeline). A caption placed past the frames its Text+ runs (GlobalIn/GlobalOut) gets a warning.",
      {"item_ids": IDS, "start": WHEN, "end": WHEN, "track_index": I, "all_inputs": B, "limit": I}),
    T("titles_to_captions", "Replace plain Text+ titles with captions (the add_captions kind, which can be placed and "
      "moved by script) with the same text, frames, every Text+ input, fades and enabled state. Same track with the "
      "titles deleted (no ripple), or keep_originals=true: titles disabled and captions on new tracks. Select by "
      "item_ids, or a time range and track (default: every title). One backup.",
      {"item_ids": IDS, "start": WHEN, "end": WHEN, "track_index": I, "keep_originals": B,
       "folder": {"type": "string", "description": "top-level bin for the caption timelines (default: Captions "
                  "(Resolve Creative Editor))"},
       "confirm": CONFIRM, "timeline": TIMELINE}),
    T("export_srt", "Write an .srt subtitle file from segments or by transcribing `path`. Import it in Resolve with "
      "File > Import > Subtitle (importing subtitles by script can crash Resolve 21).",
      {"path": S, "segments": SEGMENTS, "output": S, "model": S, "language": S, "max_chars": I, **LINES}),
    T("export_timeline", "Export the current timeline as OTIO, FCPXML, EDL, AAF or DRT for review or hand-off.",
      {"format": {"type": "string", "enum": ["OTIO", "FCPXML", "EDL", "AAF", "DRT"]}, "output": S}, ["format"]),
    T("qc_file", "Quality check a rendered file: loudness (LUFS, true peak), black frames, frozen frames, silence.",
      {"path": S}, ["path"]),
    T("batch", "Run several edit__ tools in order with one backup, stopping at the first step that isn't a success "
      "(partial included): the result says why and lists not_run. Each operation is "
      "{tool, args}; tool is the edit__ tool's name with or without the prefix (add_transition or "
      "edit__add_transition). Without confirm=true nothing is changed: steps that have a preview show it, the others are only "
      "listed. confirm applies to all of them; confirm inside a step's args is ignored.",
      {"operations": {"type": "array",
                      "items": {"type": "object", "properties": {"tool": S, "args": {"type": "object"}},
                                "required": ["tool"]}},
       "confirm": CONFIRM, "timeline": TIMELINE}, ["operations"]),
    T("audit_log", "Recent changes made through this server.", {"limit": I}),
]
NAMES = {t["name"] for t in TOOLS}
