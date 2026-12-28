# IWT B21 temporary-project adapter. Copied by build_rehearsal.py only; not part of production game/.
default iwt_directed_page = None
default iwt_directed_fired = ()
default iwt_directed_comp = ""
default iwt_directed_opacity = 1.0
default iwt_directed_camera = (640.0, 360.0, 1.0)
default iwt_directed_loops = {}
default iwt_directed_restored = False
default iwt_directed_log = ()
default persistent.iwt_directed_reduced = False

transform iwt_directed_move(x, y, z, tx, ty, tz, duration):
    xpos 0.5
    ypos 0.5
    xanchor x
    yanchor y
    zoom z
    ease duration xanchor tx yanchor ty zoom tz

init python:
    iwt_directed_channels = {"music": "iwt_ed_music", "ambience": "iwt_ed_amb", "sfx": "iwt_ed_sfx", "detail": "iwt_ed_detail"}
    renpy.music.register_channel("iwt_ed_music", mixer="music", loop=True)
    renpy.music.register_channel("iwt_ed_amb", mixer="sfx", loop=True)
    renpy.music.register_channel("iwt_ed_sfx", mixer="sfx", loop=False)
    renpy.music.register_channel("iwt_ed_detail", mixer="sfx", loop=False)

    def iwt_directed_media_path(asset):
        path = iwt_directed_media.get(asset)
        return path if path and renpy.loadable(path) else None

    def iwt_directed_draw(old_camera=None, duration=0):
        # IWT background/body coordinate system is always 1280×720.
        layers = [Solid("#181d19")]
        comp = iwt_directed_compositions.get(iwt_directed_comp, {})
        bg = iwt_directed_media_path(comp.get("background"))
        if bg:
            layers.append(Transform(bg, xysize=(1280, 720), alpha=iwt_directed_opacity))
        for entry in comp.get("slots", []):
            asset, x, y, w, h = entry[:5]
            crop = entry[5] if len(entry) > 5 else None
            path = iwt_directed_media_path(asset)
            if path:
                art = Transform(path, crop=crop) if crop else path
                layers.append(Transform(art, xpos=x, ypos=y, xysize=(w, h)))
        frame = Fixed(*layers, xysize=(1280, 720))
        x, y, zoom = iwt_directed_camera
        if old_camera and duration and not persistent.iwt_directed_reduced:
            ox, oy, oz = old_camera
            frame = At(frame, iwt_directed_move(ox/1280., oy/720., oz, x/1280., y/720., zoom, duration/1000.))
        else:
            frame = Transform(frame, xpos=0.5, ypos=0.5, xanchor=x/1280., yanchor=y/720., zoom=zoom)
        renpy.show("iwt_directed_stage", what=frame)

    def iwt_directed_portrait(actor):
        spec = iwt_directed_compositions.get(iwt_directed_comp, {}).get("portraits", {}).get(actor)
        if not spec:
            return None
        asset, crop = spec
        path = iwt_directed_media_path(asset)
        if not path:
            return None
        art = Transform(path, crop=crop) if crop else path
        return Transform(art, xysize=(134, 134), fit="contain", matrixcolor=SaturationMatrix(0.0))

    def iwt_directed_note(cue, disposition):
        store.iwt_directed_log = (iwt_directed_log + ((cue, disposition),))[-256:]
        renpy.log("IWT directed cue {} {}".format(cue, disposition))

    def iwt_directed_current():
        return iwt_directed_pages.get(iwt_directed_page, ())

    def iwt_directed_stop_channel(channel):
        renpy.music.stop(channel=iwt_directed_channels[channel], fadeout=0)

    def iwt_directed_play_loop(data):
        channel = iwt_directed_channels[data["channel"]]
        path = iwt_directed_media_path(data["asset"])
        if path:
            renpy.music.set_volume(data["volume"], channel=channel)
            renpy.music.play(path, channel=channel, loop=True, if_changed=True, fadeout=0)
        else:
            renpy.music.stop(channel=channel, fadeout=0)

    def iwt_directed_fire(cue_id, restore=False):
        # Timer callbacks can arrive after a screen transition; never apply another page's cue.
        cue = next((c for c in iwt_directed_current() if c["id"] == cue_id), None)
        if cue is None or cue_id in iwt_directed_fired:
            return
        store.iwt_directed_fired = iwt_directed_fired + (cue_id,)
        kind, d = cue["type"], cue["data"]
        suppress = restore or iwt_directed_restored or renpy.in_rollback() or renpy.is_skipping()
        if kind == "composition":
            store.iwt_directed_comp, store.iwt_directed_opacity = d["composition"], d["opacity"]
            iwt_directed_draw()
        elif kind == "camera":
            old = iwt_directed_camera
            store.iwt_directed_camera = (d["x"], d["y"], d["zoom"])
            iwt_directed_draw(old, 0 if suppress else d["duration"])
        elif kind == "transition":
            if not suppress and not persistent.iwt_directed_reduced and d["duration"]:
                renpy.transition(Dissolve(d["duration"]/1000.), layer="master")
        elif kind == "audio":
            channel = d["channel"]
            loops = dict(iwt_directed_loops)
            if d["action"] == "stop":
                loops.pop(channel, None)
                store.iwt_directed_loops = loops
                iwt_directed_stop_channel(channel)
            elif d["loop"]:
                loops[channel] = dict(d)
                store.iwt_directed_loops = loops
                iwt_directed_play_loop(d)
            else:
                loops.pop(channel, None)
                store.iwt_directed_loops = loops
                iwt_directed_stop_channel(channel)
                path = iwt_directed_media_path(d["asset"])
                if not suppress and path:
                    engine_channel = iwt_directed_channels[channel]
                    renpy.music.set_volume(d["volume"], channel=engine_channel)
                    renpy.music.play(path, channel=engine_channel, loop=False, fadeout=0)
                    iwt_directed_note(cue_id, "one-shot")
                else:
                    iwt_directed_note(cue_id, "silent-or-suppressed")
                return
        iwt_directed_note(cue_id, "restore" if suppress else "apply")

    def iwt_directed_enter(scene, line):
        store.iwt_directed_page = (scene, line)
        store.iwt_directed_fired = ()
        store.iwt_directed_restored = bool(renpy.in_rollback())
        for channel in ("sfx", "detail"):
            iwt_directed_stop_channel(channel)
        for cue in iwt_directed_current():
            if cue["at"] == 0 or iwt_directed_restored:
                iwt_directed_fire(cue["id"], restore=iwt_directed_restored)

    def iwt_directed_leave():
        # Fast readers do not wait for delayed cues. Carry forward persistent state,
        # but suppress any not-yet-fired one-shot, transition and animated movement.
        for cue in iwt_directed_current():
            if cue["id"] not in iwt_directed_fired:
                iwt_directed_fire(cue["id"], restore=True)
        for channel in ("sfx", "detail"):
            iwt_directed_stop_channel(channel)
        store.iwt_directed_page = None

    def iwt_directed_restore():
        store.iwt_directed_restored = True
        for channel in iwt_directed_channels:
            iwt_directed_stop_channel(channel)
        for data in iwt_directed_loops.values():
            iwt_directed_play_loop(data)
        # Native save checkpoints are at say interactions, not exact animation frames.
        # Restore the saved page's persistent targets, never restart its one-shots.
        for cue in iwt_directed_current():
            if cue["id"] not in iwt_directed_fired:
                iwt_directed_fire(cue["id"], restore=True)
        iwt_directed_draw()

    def iwt_directed_reset():
        store.iwt_directed_page, store.iwt_directed_fired = None, ()
        store.iwt_directed_comp, store.iwt_directed_opacity = "", 1.0
        store.iwt_directed_camera = (640., 360., 1.)
        store.iwt_directed_loops = {}
        store.iwt_directed_restored = False
        store.iwt_directed_log = ()
        for channel in iwt_directed_channels:
            iwt_directed_stop_channel(channel)
        iwt_directed_draw()

    def iwt_directed_shutdown():
        for channel in iwt_directed_channels:
            iwt_directed_stop_channel(channel)
        store.iwt_directed_loops = {}
        store.iwt_directed_page = None
        renpy.hide("iwt_directed_stage")

    iwt_directed_codes = {"nora": "N.WEISS", "vera": "V.STEIN", "mila": "M.STEIN", "laurent": "T.LAURENT", "gideon": "G.VOSS", "aurelia": "A.WEBER", "narrator": ""}

screen iwt_directed_say(who, what, actor_key="narrator"):
    $ portrait = iwt_directed_portrait(actor_key)
    # Scope each timer to the current native say interaction and saved cue ID.
    for cue in iwt_directed_current():
        if cue["at"] > 0 and cue["id"] not in iwt_directed_fired:
            timer (cue["at"]/1000.) action Function(iwt_directed_fire, cue["id"])
    window:
        id "window"
        pos (0, 532)
        xanchor 0
        yanchor 0
        xysize (1280, 188)
        padding (0, 0)
        margin (0, 0)
        background Solid("#060707")
        fixed:
            pos (0, 0)
            xanchor 0
            yanchor 0
            xysize (1280, 188)
            add Solid("#e1e1e1") pos (0, 0) xysize (1280, 2)
            if portrait:
                add Solid("#e1e1e1") pos (36, 24) xysize (142, 142)
                add Solid("#080808") pos (37, 25) xysize (140, 140)
                add portrait pos (40, 28)
            if who:
                text who id "who" font iwt_directed_font size 24 color "#e1e1e1" pos ((208 if portrait else 75), 22)
            text iwt_directed_codes.get(actor_key, "") font iwt_directed_font size 19 color "#b7b9b6" pos ((400 if portrait else 275), 26)
            text ">" font iwt_directed_font size 32 color "#a1a9a6" pos ((208 if portrait else 76), 68)
            text what id "what" font iwt_directed_font size 31 color "#ffffff" xmaximum (970 if portrait else 1080) pos ((246 if portrait else 110), 66) language "unicode"
    if iwt_logic_traces:
        add IwtTraceFrame(iwt_logic_traces)
    key "K_F3" action ToggleScreen("iwt_directed_debug")
    textbutton "下一句" id "ed_next" text_font iwt_directed_font action Return() pos (1142, 674)
    textbutton "儲存" id "ed_save" text_font iwt_directed_font action FileSave(1, confirm=False) pos (880, 30)
    textbutton "讀取" id "ed_load" text_font iwt_directed_font action FileLoad(1, confirm=False) pos (980, 30)
    textbutton "減少動態" id "ed_reduce" text_font iwt_directed_font action ToggleField(persistent, "iwt_directed_reduced") pos (1080, 30)

screen choice(items):
    vbox:
        pos (90, 340)
        spacing 12
        for item in items:
            textbutton item.caption action item.action text_font iwt_directed_font text_size 27

label after_load:
    $ iwt_directed_restore()
    return


screen iwt_directed_debug():
    zorder 180
    key "K_F3" action Hide("iwt_directed_debug")
    frame:
        pos (14, 14)
        xysize (660, 480)
        background Solid("#101510ef")
        padding (18, 14)
        vbox:
            spacing 8
            text "IWT / DEVELOPMENT DEBUG (F3)" size 25 color "#c4b48b"
            text ("Page: " + repr(iwt_directed_page)) size 18
            text ("Flags: " + repr(iwt_logic_flags).replace("{", "{{")) size 18 xmaximum 620
            text ("Traces: " + repr(iwt_logic_traces)) size 18 xmaximum 620
            text ("Composition: " + str(iwt_directed_comp)) size 18
            text ("Camera: " + repr(iwt_directed_camera)) size 18
            text ("Loops: " + repr(tuple(iwt_directed_loops.keys()))) size 18
            text ("Fired: " + repr(iwt_directed_fired)) size 18 xmaximum 620
            viewport:
                ymaximum 130
                mousewheel True
                text ("\n".join("%s: %s" % entry for entry in iwt_directed_log[-12:])) size 16
            textbutton "Close" id "ed_debug_close" action Hide("iwt_directed_debug")
