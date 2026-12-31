# DOS 0.10 presentation bridge. The original source and the existing
# point-line-plane sprites are retained. Only typed, authored cue operations
# may change the current line's rendering; presentation never edits flags.
default iwt_part1_opening_page = 0
default iwt_part1_text_fx_kind = None
default iwt_part1_fx_settled = False
default duo_fx_settled_event = None

init python:
    iwt_part1_dos_colors = {
        "rise": "#FFE383",
        "seek": "#A3E5C1",
        "amber": "#FFC078",
        "violet": "#C387FF",
    }

    def iwt_part1_text_fx(kind):
        if kind not in (None, "rise", "seek", "amber", "violet"):
            raise ValueError("Invalid typed DOS text effect")
        store.iwt_part1_text_fx_kind = kind
        store.iwt_part1_fx_settled = False

    def iwt_part1_dos_line_color():
        return iwt_part1_dos_colors.get(iwt_part1_text_fx_kind, "#EDF1F3")

    def iwt_part1_dos_location(page):
        return ("04-B" if page < 20 else "舊終端機室" if page < 38 else
                "舊校舍長廊" if page < 54 else "拱窗" if page < 68 else "長廊")

    def iwt_part1_dos_geometry_enabled():
        # Large-text reading and reduced motion keep the authored color
        # without fixed graphic layout. No missing asset can alter the text.
        kind = iwt_part1_text_fx_kind
        return bool(kind in ("rise", "seek") and persistent.iwt_geometry
                    and not persistent.iwt_reduced and not persistent.iwt_part1_large
                    and renpy.loadable(iwt_sheets[kind][0]))

    def iwt_part1_dos_text(what):
        if what is None:
            return what
        # Native nestled CTC renders the authored underscore at P1 (also
        # static under reduced motion); history restores the literal byte.
        if (iwt_part1_opening_page == 1 and what.startswith("> ")
                and what.endswith("_")):
            return what[:-1]
        if iwt_part1_text_fx_kind == "rise" and iwt_part1_opening_page == 28 and what == "但我卻如此欣喜。":
            return what + "{iwt_dos_rise_hold}"
        if (iwt_part1_opening_page == 47 and iwt_part1_text_fx_kind == "seek"
                and what.startswith("好奇" * 4 + "，")):
            # Custom tag expands during native Text layout, rather than
            # baking a font/geometry preference into the say string.
            return "{iwt_dos_seek}" + what + "{/iwt_dos_seek}"
        return what

    def iwt_part1_dos_seek_tag(tag, value, contents):
        from renpy.text.textsupport import TAG, TEXT
        if not iwt_part1_dos_geometry_enabled():
            return contents
        if any(kind != TEXT for kind, text in contents):
            return contents
        what = "".join(text for kind, text in contents)
        if not what.startswith("好奇" * 4 + "，"):
            return contents
        # Same 5/7/10/14 character cadence and offsets as the 0.10 project.
        # Preference scale is relative to the 14 CPS source default.
        parts = [(TAG, "size=54")]
        for i, (cps, gap) in enumerate(((5, 65), (7, 33), (10, 11), (14, 0))):
            pair = what[2*i:2*i+2]
            speed = preferences.text_cps
            if speed:
                parts.append((TAG, "cps=%d" % max(1, round(cps * speed / 14))))
            parts.append((TEXT, pair))
            if speed:
                parts.append((TAG, "/cps"))
            if gap:
                parts.append((TAG, "space=%d" % gap))
        first, comma, last = what[9:].partition("，")
        parts.extend([(TEXT, what[8]), (TAG, "/size"), (TAG, "vspace=80"),
                      (TEXT, first + comma), (TAG, "vspace=18"), (TEXT, last)])
        return parts

    def iwt_part1_dos_rise_hold_tag(tag, value):
        from renpy.text.textsupport import TAG, DISPLAYABLE
        if not (iwt_part1_dos_geometry_enabled() and preferences.text_cps
                and not iwt_part1_motion_quiet()):
            return []
        # The short gold sentence completes in about 0.5 seconds at source
        # speed; the original 12 Hz geometry lasts 26 frames. One invisible
        # native glyph extends the same interaction to about 2.1 seconds,
        # so one click completes both text and geometry. No extra say/pause.
        remaining = max(0.08, 26.0 / 12 - len("但我卻如此欣喜。") / float(preferences.text_cps))
        return [(TAG, "cps=%.6f" % (1.0/remaining)),
                (DISPLAYABLE, Null(width=1, height=1)), (TAG, "/cps")]

    config.custom_text_tags["iwt_dos_seek"] = iwt_part1_dos_seek_tag
    config.self_closing_custom_text_tags["iwt_dos_rise_hold"] = iwt_part1_dos_rise_hold_tag

    def iwt_part1_dos_callback(event, interact=True, **kwargs):
        if event == "slow_done" and interact and iwt_mode == "part1" and iwt_part1_text_fx_kind:
            # Native click/skip and natural completion share the same end
            # state. Dynamic geometry reaches its final frame immediately.
            store.iwt_part1_fx_settled = True

    def iwt_part1_dos_history(entry):
        if iwt_mode != "part1":
            return
        # Only engine-inserted formatting tags are removed from the native
        # history entry. P1's source underscore is always retained.
        entry.what = entry.what.replace("{iwt_dos_seek}", "").replace("{/iwt_dos_seek}", "").replace("{iwt_dos_rise_hold}", "")
        if (iwt_part1_opening_page == 1 and entry.what.startswith("> ")
                and entry.what.endswith("：")):
            entry.what += "_"

    config.history_callbacks.append(iwt_part1_dos_history)

    def iwt_part1_dos_geometry_frame(st, at, motif):
        # The native sheet is the previously approved engine implementation
        # of the same 0.10 geometry.js basis used by A's ink.js. Frame clocks
        # are isolated from author text. Rollback/load settle immediately.
        if iwt_part1_motion_quiet() or iwt_part1_fx_settled or not preferences.text_cps:
            st = iwt_sheets[motif][-1] / 12.0
        return iwt_ink_frame(st, at, motif)

    def iwt_part1_dos_caret_frame(st, at):
        # Nestled CTC follows the actual native text flow, including wrapped
        # lines. No separate overlay cursor, and no duplicated literal "_".
        quiet = iwt_part1_motion_quiet()
        phase = st % 1.0
        caret = Text("_", font=lamp_font, size=27,
                     color=iwt_part1_dos_line_color(), outlines=[])
        return Transform(caret, alpha=1.0 if quiet or phase < 0.55 else 0.0), (
            None if quiet else (0.55 - phase if phase < 0.55 else 1.0 - phase))

    def iwt_part1_dos_capsule_pair():
        # DOS source P68 explicitly requires bell + capsule in the same beat.
        # Resolve both from the existing approved catalog, never source paths.
        if renpy.is_skipping() or renpy.in_rollback() or iwt_part1_restore_pending:
            return
        for channel, asset in (("sound", "sfx_bell"), ("iwt_detail", "sfx_capsule")):
            path = iwt_media(asset)
            if path:
                renpy.music.play(path, channel=channel, loop=False)

    def iwt_part1_dos_door_pair():
        # A's Ch1 block 8: door impact followed by the approved capsule
        # roll after 460ms. Separate channels prevent truncation. Native
        # silence spec introduces no new audio file or blocking interaction.
        if renpy.is_skipping() or renpy.in_rollback() or iwt_part1_restore_pending:
            return
        door = iwt_media("sfx_door_swing_sudden")
        capsule = iwt_media("sfx_capsule_roll")
        if door:
            renpy.music.play(door, channel="sound", loop=False)
        if capsule:
            renpy.music.play(["<silence 0.46>", capsule], channel="iwt_detail", loop=False)

    # DUO30 is a different event stream, not the old 72-page numbering.
    # Only exact reviewed beats get color or geometry. No new story statements.
    def duo_dos_text_kind(event=None):
        number = getattr(store, "duo_event", -1) if event is None else event
        return {64:"rise",94:"seek",95:"seek",337:"amber",338:"amber",1136:"amber",1819:"violet"}.get(number)

    def duo_dos_line_color():
        return iwt_part1_dos_colors.get(duo_dos_text_kind(), "#EDF1F3")

    def duo_dos_geometry_enabled():
        kind = duo_dos_text_kind()
        return bool(getattr(store,"duo_event",-1) in (64,95) and persistent.iwt_geometry
                    and not persistent.iwt_reduced and not persistent.iwt_part1_large
                    and renpy.loadable(iwt_sheets[kind][0]))

    def duo_dos_geometry_frame(st, at, motif):
        if iwt_part1_motion_quiet() or duo_fx_settled_event == duo_event or not preferences.text_cps:
            st = iwt_sheets[motif][-1] / 12.0
        elif motif == "seek":
            st += 0.4
        return iwt_ink_frame(st, at, motif)

    def duo_dos_callback(event, interact=True, **kwargs):
        if interact and duo_dos_geometry_enabled():
            if event == "begin" and not iwt_part1_motion_quiet():
                store.duo_fx_settled_event = None
            elif event == "slow_done":
                store.duo_fx_settled_event = duo_event

    def duo_dos_caret_frame(st, at):
        quiet = iwt_part1_motion_quiet()
        phase = st % 1.0
        caret = Text("_", font=lamp_font, size=27, color=duo_dos_line_color(), outlines=[])
        return Transform(caret, alpha=1.0 if quiet or phase < 0.55 else 0.0), (
            None if quiet else (0.55-phase if phase < 0.55 else 1.0-phase))

    def duo_reverse_badge(event):
        return {675:("aurelia","aurelia_orange"),1282:("vera","vera"),
                1693:("laurent","laurent"),2102:("aurelia","aurelia_orange"),
                2105:("aurelia","aurelia_orange")}.get(event)


define iwt_p1_dos_caret = DynamicDisplayable(iwt_part1_dos_caret_frame)
define duo_dos_caret = DynamicDisplayable(duo_dos_caret_frame)

screen iwt_part1_dos_chapter_card(title):
    modal True
    add Solid("#000000")
    add Transform(iwt_card(), xysize=(530, 404), fit="contain") xalign 0.5 ypos 70
    text title font lamp_font size 32 color "#EDF1F3" xalign 0.5 ypos 490
    textbutton "進入  /  ENTER" id "p1_dos_card_next" style "iwt_option" xalign 0.5 ypos 610 action Return()
    key "dismiss" action Return()
    key "K_TAB" action Return()
    key "K_m" action Preference("all mute", "toggle")
    key "game_menu" action ShowMenu("iwt_pause")
    if renpy.is_skipping():
        timer 0.01 action Return()
