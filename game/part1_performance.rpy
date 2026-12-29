# First-part director operations, no authored code execution / no new media.
# Persistent store values are ordinary immutable rollbackable data.
default iwt_part1_frame = None
default iwt_part1_effect = None
default iwt_part1_dos = False
default iwt_part1_motion = None
default iwt_part1_blueprints = None

transform iwt_p1_gentle_push:
    align (0.5, 0.5)
    zoom 1.0
    ease 5.0 zoom 1.03

transform iwt_p1_cursor_blink:
    alpha 1.0
    pause 0.6
    alpha 0.0
    pause 0.5
    repeat

init python:
    iwt_part1_frame_colors = {
        "vera": ("#39b87e", "#39b87e"),
        "mila": ("#8e2033", "#c33848"),
        "laurent": ("#528dda", "#80bbff"),
        "gideon": ("#aa8445", "#ffe362"),
        "aurelia_orange": ("#cb813c", "#ff943e"),
        "aurelia_violet": ("#a175cf", "#c387ff"),
        "aurelia_deep": ("#a175cf", "#a175cf"),
    }

    def iwt_part1_motion_quiet():
        return bool(persistent.iwt_reduced or renpy.is_skipping() or renpy.in_rollback() or iwt_part1_restore_pending)

    def iwt_part1_performance_reset():
        store.iwt_part1_frame = None
        store.iwt_part1_effect = None
        store.iwt_part1_dos = False
        store.iwt_part1_motion = None
        store.iwt_part1_blueprints = None
        store.iwt_part1_stage_fx = ("off", 0.0)
        store.iwt_part1_beat_fx = ("off", 0.0)
        store.iwt_part1_stage_fx_epoch = 0.0
        store.iwt_part1_beat_fx_epoch = 0.0
        store.iwt_part1_stage_fx_restored = False
        store.iwt_part1_trace_targets = ()
        store.iwt_part1_reverse_target = None
        store.iwt_part1_reverse_event = None

    def iwt_part1_performance_beat_done():
        # One readable beat, not every subsequent speech by that actor.
        store.iwt_part1_effect = None
        store.iwt_part1_beat_fx = ("off", 0.0)
        store.iwt_part1_beat_fx_epoch = 0.0
        store.iwt_part1_stage_fx_restored = False
        store.iwt_part1_trace_targets = ()
        store.iwt_part1_reverse_target = None
        store.iwt_part1_reverse_event = None
        if store.iwt_part1_motion == "push":
            store.iwt_part1_motion = "pushed"

    def iwt_part1_perform(kind, value, extra=None):
        if kind == "scene":
            store.iwt_part1_dos = value is True
            store.iwt_part1_motion = "push" if extra is True else None
            store.iwt_part1_effect = None
            store.iwt_part1_blueprints = None
            store.iwt_part1_stage_fx = ("off", 0.0)
            store.iwt_part1_beat_fx = ("off", 0.0)
            store.iwt_part1_stage_fx_epoch = 0.0
            store.iwt_part1_beat_fx_epoch = 0.0
            store.iwt_part1_stage_fx_restored = False
            store.iwt_part1_trace_targets = ()
            store.iwt_part1_reverse_target = None
            store.iwt_part1_reverse_event = None
        elif kind == "memory_fx":
            iwt_part1_record_memory(value,extra)
        elif kind == "trace_fx":
            iwt_part1_trace_memory(value,extra)
        elif kind == "reverse_fx":
            iwt_part1_reverse_fx(value,extra)
        elif kind == "reverse_mark":
            iwt_part1_record_reverse(value,extra)
        elif kind in ("stage_fx", "beat_fx"):
            iwt_part1_set_stage_fx(kind, value, extra)
        elif kind == "frame" and value in iwt_part1_frame_colors:
            store.iwt_part1_frame = value
        elif kind == "effect" and value in ("gold_align", "clock_shift"):
            store.iwt_part1_effect = value
        elif kind == "blueprints" and value in ("dual", "highlight", None):
            store.iwt_part1_blueprints = value
            if value is not None:
                store.iwt_part1_prop = None
        elif kind == "silence" and value == 0.5:
            if not iwt_part1_motion_quiet():
                renpy.pause(0.5, hard=False)
        elif kind == "transition" and value in ("fade", "dissolve", "vpunch", "hpunch"):
            # Only queue one transition for the next interaction, never force a
            # second say/menu or replay motion while skipping/rolling back.
            if not iwt_part1_motion_quiet():
                if value == "fade":
                    effect = Fade(0.18, 0.0, 0.2, color="#080909")
                elif value == "dissolve":
                    effect = Dissolve(0.28)
                elif value == "vpunch":
                    effect = vpunch
                else:
                    effect = hpunch
                renpy.transition(effect, layer="screens")

    def iwt_part1_background_display(path):
        # UI passes only the already resolved approved catalog path. These
        # director-approved static crops and grades apply ONLY to exact
        # scene + original registered path. Never recolor a substituted asset.
        # All crop rectangles are source pixels of the reviewed 1672x941 PNG.
        symbol = getattr(store, "iwt_part1_scene_symbol", None)
        source = path
        matrix = None
        if symbol == "bg_archive_classroom_morning" and path == "art/classroom.png":
            # Crop below the original inaccurate clock (bbox y84..182).
            source = Transform(path, crop=(177, 200, 1312, 738))
        elif path == "art/stage/bg_old_attic_night_lamp.png":
            if symbol == "bg_old_attic_dusk_sun":
                # Reframe outside visible moon disk, lamp, and kettle flame.
                source = Transform(path, crop=(272, 114, 1184, 666))
                matrix = TintMatrix("#ffce96") * BrightnessMatrix(0.13) * SaturationMatrix(0.48)
            elif symbol == "bg_old_attic_dark_alone":
                # Cold near-dark frame; direct lit lamp and flame not in crop.
                source = Transform(path, crop=(272, 0, 1184, 666))
                matrix = TintMatrix("#9fb6da") * BrightnessMatrix(-0.06) * SaturationMatrix(0.30)
        if matrix is None:
            plate = Transform(source, xysize=(1280, 720), fit="cover")
        else:
            plate = Transform(source, xysize=(1280, 720), fit="cover", matrixcolor=matrix)
        if store.iwt_part1_motion == "push" and not iwt_part1_motion_quiet():
            return At(plate, iwt_p1_gentle_push)
        if store.iwt_part1_motion in ("push", "pushed"):
            return Transform(plate, align=(0.5, 0.5), zoom=1.03)
        return plate

    def iwt_part1_sheet_pair():
        if store.iwt_part1_blueprints not in ("dual", "highlight"):
            return None
        old, new = iwt_media("sheet_w17_old"), iwt_media("sheet_w17_new")
        return (old, new) if old and new else None

screen iwt_part1_blueprint_display():
    $ pair = iwt_part1_sheet_pair()
    if pair:
        add Solid("#11191cf2") pos (68, 110) xysize (1144, 272)
        if iwt_part1_blueprints == "dual":
            text "舊圖" pos (88, 123) size 19 color "#e5e9e8"
            text "現行圖" pos (654, 123) size 19 color "#e5e9e8"
            add Transform(pair[0], xysize=(542, 146), fit="contain") pos (88, 157)
            add Transform(pair[1], xysize=(542, 146), fit="contain") pos (654, 157)
        else:
            text "舊圖 / 現行圖　疊合" pos (87, 110) size 17 color "#e5e9e8"
            # The lower edge stays above the large-text dialogue plate (y304).
            $ sw = 620 if persistent.iwt_part1_large else 820
            $ sh = int(round(sw * 300.0 / 1114.0))
            $ sx = (1280 - sw) // 2
            $ sy = 132
            add Transform(pair[0], xysize=(sw, sh)) pos (sx, sy)
            add Transform(pair[1], xysize=(sw, sh), alpha=0.55) pos (sx, sy)
            # Exact approved image bounds (656,81,94,146), scaled with sheet.
            $ bx = sx + int(round(656 * sw / 1114.0))
            $ by = sy + int(round(81 * sh / 300.0))
            $ bw = int(round(94 * sw / 1114.0))
            $ bh = int(round(146 * sh / 300.0))
            for x,y,w,h in ((bx,by,bw,2),(bx,by+bh-2,bw,2),(bx,by,2,bh),(bx+bw-2,by,2,bh)):
                add Solid("#FFE383") pos (x,y) xysize (w,h)

screen iwt_part1_performance_layer():
    # Composited behind text and controls. Static frame does not reveal
    # identities of unknown speakers and never changes relationship flags.
    use iwt_part1_blueprint_display
    if iwt_part1_dos:
        if iwt_part1_motion_quiet():
            text "_" pos (74, 117) size 27 color "#d7dfdf"
        else:
            text "_" pos (74, 117) size 27 color "#d7dfdf" at iwt_p1_cursor_blink
    $ frame = iwt_part1_frame
    if frame in iwt_part1_frame_colors:
        $ outer, inner = iwt_part1_frame_colors[frame]
        if frame == "vera":
            add Solid(outer) pos (24, 646) xysize (1232, 4)
        else:
            for x,y,w,h in ((24,106,1232,2),(24,648,1232,2),(24,106,2,544),(1254,106,2,544)):
                add Solid(outer) pos (x,y) xysize (w,h)
            if frame == "mila":
                for x,y,w,h in ((30,112,1220,2),(30,642,1220,2),(30,112,2,532),(1248,112,2,532)):
                    add Solid(inner) pos (x,y) xysize (w,h)
    if iwt_part1_effect == "gold_align":
        # Abstract alignment geometry only; exact blueprint box is separately
        # gated by the explicit highlighted cue and the official pair.
        add Solid("#FFE383") pos (600, 235) xysize (80, 2)
        add Solid("#FFE383") pos (639, 196) xysize (2, 80)
        for x,y in ((120,145),(1160,145),(120,350),(1160,350)):
            add Solid("#FFE38399") pos (x-13,y) xysize (26,2)
            add Solid("#FFE38399") pos (x,y-13) xysize (2,26)
    elif iwt_part1_effect == "clock_shift":
        # Quiet edge displacement motifs; no blinking, no timers or invented
        # watch face. Reduced motion displays the same static geometry.
        for x,y,w,h in ((24,108,70,2),(30,113,70,2),(1180,108,70,2),(1174,113,70,2),
                       (24,647,70,2),(30,642,70,2),(1180,647,70,2),(1174,642,70,2)):
            add Solid("#80bbff99") pos (x,y) xysize (w,h)
