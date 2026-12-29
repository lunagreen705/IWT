# First Part rehearsal: independent from prototype save/trace progression.
default iwt_part1_ambient = None
default iwt_part1_restore_pending = False
default persistent.iwt_part1_large = False
init python:
    def iwt_part1_audio(kind, asset, fade):
        # Only approved catalog assets are looked up at runtime, not user paths.
        channel = {"ambient": "iwt_room", "sound": "sound"}[kind]
        path = iwt_media(asset) if asset else None
        if kind == "ambient":
            store.iwt_part1_ambient = asset if path else None
        if path and kind == "ambient":
            renpy.music.play(path, channel=channel, loop=True, fadein=fade, if_changed=True)
        elif path and not renpy.is_skipping() and not renpy.in_rollback():
            renpy.music.play(path, channel=channel, loop=False, fadein=fade)
        elif kind == "ambient":
            renpy.music.stop(channel=channel)
    
    def iwt_part1_audio_stop(kind, fade):
        if kind == "ambient":
            store.iwt_part1_ambient = None
        renpy.music.stop(channel={"ambient": "iwt_room", "sound": "sound"}[kind], fadeout=fade)

    def iwt_part1_resume_audio():
        # Start after the loaded say/choice interaction is restored. One-shot
        # sound effects are not played again on load.
        if iwt_mode == "part1" and iwt_part1_restore_pending:
            if store.iwt_part1_motion == "push":
                store.iwt_part1_motion = "pushed"
            store.iwt_part1_restore_pending = False
            renpy.music.stop(channel="sound")
            renpy.music.stop(channel="iwt_detail")
            iwt_part1_audio("ambient", iwt_part1_ambient, 0.0)

    config.start_interact_callbacks.append(iwt_part1_resume_audio)

    def iwt_part1_stop_fast_skip():
        # Session-only previous preferences survive rollback/main-menu reset;
        # do not leave prototype or future reading in an unread-skip mode.
        previous = renpy.session.pop("iwt_part1_fast_skip_previous", None)
        if previous is not None:
            preferences.skip_unseen, preferences.skip_after_choices = previous
            config.skipping = None

    def iwt_part1_start_fast_skip():
        if iwt_mode != "part1" or main_menu:
            return
        if "iwt_part1_fast_skip_previous" in renpy.session:
            iwt_part1_stop_fast_skip()
            renpy.restart_interaction()
            return
        renpy.session["iwt_part1_fast_skip_previous"] = (preferences.skip_unseen, preferences.skip_after_choices)
        preferences.afm_enable = False
        # Ren'Py's native Skip action also checks seen-current for fast=True,
        # so enable unseen only for this explicit trip to the next choice.
        preferences.skip_unseen = True
        preferences.skip_after_choices = False
        action = Skip(fast=True, confirm=False)
        if action.get_sensitive():
            action()
        else:
            iwt_part1_stop_fast_skip()

    def iwt_part1_fast_skip_interact():
        if "iwt_part1_fast_skip_previous" in renpy.session and (main_menu or iwt_mode != "part1" or not renpy.is_skipping()):
            iwt_part1_stop_fast_skip()

    config.start_interact_callbacks.append(iwt_part1_fast_skip_interact)

    def iwt_part1_slot(kind, number=1):
        if kind == "manual" and 1 <= number <= 6:
            suffix = "manual-%d" % number
        elif kind == "quick" and number == 1:
            suffix = "quick-1"
        else:
            raise ValueError("Invalid Part 1 file slot")
        # Raw native slot names keep prototype 1-N and quick-N/auto-N intact.
        return "iwt-part1-" + iwt_part1_save_revision + "-" + suffix

    def iwt_part1_compatible(info):
        return bool(info and info.get("iwt_part1_format") == 1
                    and info.get("iwt_part1_revision") == iwt_part1_save_revision)

    def iwt_part1_loadable(slot):
        return FileLoadable(slot, slot=True) and iwt_part1_compatible(FileJson(slot, slot=True))

    def iwt_part1_writeable(slot):
        # Never overwrite a different save identity, even if it is renamed to
        # resemble one of the current slots.
        info = FileJson(slot, slot=True)
        return (not info and not FileLoadable(slot, slot=True)) or iwt_part1_compatible(info)

    def iwt_part1_quicksave_action():
        slot = iwt_part1_slot("quick")
        if iwt_mode == "part1" and not main_menu and iwt_part1_writeable(slot):
            return FileSave(slot, slot=True, confirm=False, action=Notify("第一部已快速存檔"))
        return Notify("第一部快速槽無法寫入；原有存檔保留。")

    def iwt_part1_quickload_action():
        slot = iwt_part1_slot("quick")
        if iwt_part1_loadable(slot):
            return FileLoad(slot, slot=True)
        return Notify("本修訂版沒有可讀取的快速存檔。")

    def iwt_part1_place(stage, actor, position):
        return tuple((a, p) for a, p in stage if a != actor and p != position) + ((actor, position),)

    def iwt_part1_hide(stage, actor):
        return tuple((a, p) for a, p in stage if a != actor)

    def iwt_part1_portrait(who):
        # Existing engine-approved A04 portraits only. Never identify the unknown speaker.
        if who is None and iwt_part1_view.startswith("01"):
            who = "埃斯特"
        key = {"埃斯特": "nora", "維拉": "vera", "米拉": "mila",
               "洛朗": "laurent", "基甸": "gideon", "奧蕾莉亞": "aurelia"}.get(who)
        return iwt_media("a05_engine_a04_portraits_" + key + "_base") if key else None

# Readability policy for current CJK prose and future revised long paragraphs.
# Conservative full-width estimate: a longer paragraph scrolls instead of being
# clipped, even if the actual font could fit more characters on one line.
init python:
    def iwt_part1_layout(what, large=False):
        size = 33 if large else 27
        top = 304 if large else 356
        width = 1056
        body_height = 560 - top
        capacity = max(1, width // size - 2)
        plain = renpy.filter_text_tags(str(what), allow=[])
        lines = sum(max(1, (len(row) + capacity - 1) // capacity) for row in plain.split("\n"))
        overflow = lines * (size + 8) > body_height
        return top, size, width, body_height, overflow

    def iwt_part1_speaker_code(who):
        return {"埃斯特": "01 / E.WEISS", "維拉": "02 / V.STEIN",
                "米拉": "03 / M.STEIN", "洛朗": "04 / T.LAURENT",
                "基甸": "05 / G.VOSS", "奧蕾莉亞": "06 / A.WEBER"}.get(who, "")

    def iwt_part1_visible_cast(scene, view, stage, known, special=None):
        # Reviewed scene contexts, not names mentioned in narration. CG and
        # black cues remain distinct; no daylight replacement for night attire.
        if not scene or scene == "black" or scene.startswith("cg_"):
            return ()
        scene_positions = {
            "bg_archive_classroom_morning": (("vera", "left"),),
            "bg_old_attic_dusk_sun": (("aurelia", "center"),),
            "bg_basement_zone_c_dim": (("aurelia", "left"), ("gideon", "center")),
            "bg_old_wing_corner_sunset": (("vera", "left"), ("mila", "center"), ("aurelia", "right")),
            "bg_dining_hall_evening": (("vera", "left"), ("mila", "right")),
            "bg_courtyard_greenhouse_afternoon": (("laurent", "center"),),
            "bg_optics_room_outside_morning": (("aurelia", "left"), ("mila", "right")),
        }
        eligible = scene_positions.get(scene, ())
        aliases = {"mira": "mila", "esther": "nora"}
        revealed = {aliases.get(actor, actor) for actor in known}
        pov = {"01": "nora", "02": "vera", "03": "mila", "04": "laurent",
               "05": "gideon", "06": "aurelia"}.get(view[:2])
        allowed = {actor for actor, _ in eligible} - {"nora", pov, special}
        allowed &= revealed
        result, used = [], set()
        # Authored positions take precedence. Keep named, directly present
        # actors through replies and narration, but never a new unnamed actor.
        for actor, position in stage:
            actor = aliases.get(actor, actor)
            if actor in allowed and position in ("left", "center", "right") and position not in used:
                result.append((actor, position))
                used.add(position)
        for actor, preferred in eligible:
            if actor not in allowed or any(a == actor for a, _ in result):
                continue
            free = next((p for p in (preferred, "center", "left", "right") if p not in used), None)
            if free:
                result.append((actor, free))
                used.add(free)
        return tuple(result)

    def iwt_part1_crop_height(reading_top):
        return max(248, min(350, reading_top - 101 + 54))

    def iwt_part1_half_body(actor, height):
        if actor == "nora" or not iwt_character_ready(actor, "base"):
            return None
        rect = iwt_character_crop(actor, "base", 2)
        if rect is None:
            return None
        x, y, w, h = rect
        tile = Transform(iwt_character_raw(actor, "base"), crop=rect)
        return Transform(tile, xysize=(int(round(w * height / float(h))), height))

style iwt_p1_tool is iwt_small:
    xysize (90, 42)
style iwt_p1_tool_text is iwt_small_text:
    size 18
style iwt_p1_choice is button:
    xsize 1048
    yminimum 84
    padding (26, 18)
    background Solid("#253338")
    hover_background Solid("#c5d1ce")
    insensitive_background Solid("#182124")
style iwt_p1_choice_text is button_text:
    font lamp_font
    size 27
    color "#f1f4ef"
    hover_color "#101719"
    insensitive_color "#81908e"
    xmaximum 996
    line_spacing 5

screen iwt_part1_stage_layer(cast=(), reading_top=356):
    add Solid("#11191c")
    $ background = iwt_media(iwt_part1_bg) if iwt_part1_bg else None
    if background:
        add iwt_part1_background_display(background)
        add Solid("#11191c35")
    for actor, position in cast:
        $ half_body = iwt_part1_half_body(actor, iwt_part1_crop_height(reading_top))
        if half_body:
            add half_body id ("p1_stage_" + actor) xcenter ({"left": 320, "center": 640, "right": 960}[position]) ypos 101
    $ prop = iwt_media(iwt_part1_prop) if iwt_part1_prop else None
    if prop:
        add Transform(prop, xysize=(260, 215), fit="contain") xcenter 640 ypos 110
    use iwt_part1_performance_layer

screen iwt_part1_header():
    add Solid("#10171ae8") pos (0, 0) xysize (1280, 101)
    add Solid("#758381") pos (72, 100) xysize (1136, 1)
    add Solid("#c7d1ce") pos (72, 96) xysize (1, 9)
    add Solid("#c7d1ce") pos (1207, 96) xysize (1, 9)
    text "IWT    /    NARROW ISLANDS    /    RC" pos (72, 21) size 17 color "#b8c4c1"
    text iwt_part1_title pos (72, 51) size 25 color "#f2f3ef" xmaximum 1085
    text ("敘事視角｜" + iwt_part1_view) xanchor 1.0 pos (1208, 20) size 18 color "#dce5e1"

screen iwt_part1_say(who, what):
    default art_only = False
    $ top, reading_size, reading_width, body_height, overflowing = iwt_part1_layout(what, persistent.iwt_part1_large)
    $ cast = iwt_part1_visible_cast(iwt_part1_scene_symbol, iwt_part1_view, iwt_part1_stage, iwt_part1_scene_speakers, iwt_part1_special_actor)
    use iwt_part1_stage_layer(cast, top)
    key "hide_windows" action [Preference("auto-forward", "disable"), SetScreenVariable("art_only", not art_only)]
    if not art_only:
        use iwt_part1_header
    $ portrait = iwt_part1_portrait(who)
    $ speaker_on_stage = any(iwt_character_registry[a]["name"] == who and iwt_character_ready(a, "base") for a, _ in cast)
    if portrait and not speaker_on_stage and not art_only and not iwt_part1_sheet_pair():
        add Solid("#bac5c2") pos (92, top - 79) xysize (80, 80)
        add Transform(portrait, fit="contain", xysize=(76, 76)) pos (94, top - 77)
    window:
        id "window"
        at Transform(alpha=(0.0 if art_only else 1.0))
        background Solid("#0b1216fa")
        pos (72, top)
        xysize (1136, 636 - top)
        padding (0, 0)
        fixed:
            add Solid("#a7b6b4") pos (0, 0) xysize (1136, 2)
            add Solid("#536765") pos (0, 52) xysize (1136, 1)
            add Solid("#a7b6b4") pos (0, 0) xysize (1, 12)
            add Solid("#a7b6b4") pos (1135, 0) xysize (1, 12)
            if who is not None:
                text who id "who" pos (34, 13) size 24 color "#dce8e4" substitute False
            else:
                text "旁白" pos (34, 13) size 24 color "#dce8e4"
            $ speaker_code = iwt_part1_speaker_code(who)
            if speaker_code:
                text speaker_code pos (270, 16) size 18 color "#a5b7b3"
            if overflowing:
                text "長文｜滾輪或 ↑ ↓ 捲動" xanchor 1.0 pos (1100, 17) size 17 color "#d4dfd9"
                $ scroll_id = "p1_text_scroll_" + str(hash(str(what)))
                viewport:
                    id scroll_id
                    pos (34, 59)
                    xysize (reading_width, body_height)
                    mousewheel True
                    draggable True
                    arrowkeys True
                    text what:
                        id "what"
                        size reading_size
                        color "#f1f3ef"
                        xmaximum reading_width
                        line_spacing 5
                        slow_cps (0 if persistent.iwt_reduced else preferences.text_cps)
                vbar:
                    pos (1100, 59)
                    xysize (8, body_height)
                    value YScrollValue(scroll_id)
                    top_bar Solid("#334441")
                    bottom_bar Solid("#334441")
                    thumb Solid("#c0cbc5")
            else:
                text what:
                    id "what"
                    pos (34, 59)
                    size reading_size
                    color "#f1f3ef"
                    xmaximum reading_width
                    line_spacing 5
                    slow_cps (0 if persistent.iwt_reduced else preferences.text_cps)
    if art_only:
        key "dismiss" action SetScreenVariable("art_only", False)
        key "game_menu" action SetScreenVariable("art_only", False)
        textbutton "返回文字  /  H" id "p1_art_return" style "iwt_option" xsize 230 pos (977, 650) action SetScreenVariable("art_only", False)
    else:
        use iwt_part1_controls
        textbutton "隱藏文字  /  H" id "p1_art_only" style "iwt_small" xsize 188 pos (210, 649) action [Preference("auto-forward", "disable"), SetScreenVariable("art_only", True)]

screen iwt_part1_choices(items):
    modal True
    on "show" action Function(iwt_part1_stop_fast_skip, _update_screens=False)
    $ cast = iwt_part1_visible_cast(iwt_part1_scene_symbol, iwt_part1_view, iwt_part1_stage, iwt_part1_scene_speakers, iwt_part1_special_actor)
    $ choice_top = 304 if iwt_part1_sheet_pair() else 330
    use iwt_part1_stage_layer(cast, choice_top)
    use iwt_part1_header
    add Solid("#0b1216eF") pos (72, choice_top) xysize (1136, 626 - choice_top)
    add Solid("#a7b6b4") pos (72, choice_top) xysize (1136, 1)
    text "請選擇回應    /    1、2 或方向鍵" pos (100, choice_top + 14) size 20 color "#dce8e4"
    if len(items) >= 1:
        key "K_1" action items[0].action
    if len(items) >= 2:
        key "K_2" action items[1].action
    viewport:
        id "p1_choice_view"
        pos (100, choice_top + 48)
        xysize (1056, 604 - choice_top - 48)
        mousewheel True
        vbox:
            spacing 18
            for index, item in enumerate(items):
                textbutton (("A  /  " if index == 0 else "B  /  ") + item.caption):
                    id ("p1_choice_" + str(index))
                    action item.action
                    style "iwt_p1_choice"
                    text_size (31 if persistent.iwt_part1_large else 27)
    vbar:
        pos (1174, choice_top + 48)
        xysize (8, 604 - choice_top - 48)
        value YScrollValue("p1_choice_view")
        top_bar Solid("#334441")
        bottom_bar Solid("#334441")
        thumb Solid("#c0cbc5")
    use iwt_part1_controls(choosing=True)

screen iwt_part1_storage_keys():
    if iwt_mode == "part1":
        key "K_F5" action iwt_part1_quicksave_action()
        key "K_F9" action iwt_part1_quickload_action()

screen iwt_part1_controls(choosing=False):
    use iwt_part1_storage_keys
    key "K_l" action ShowMenu("history")
    if not choosing:
        key "K_a" action Preference("auto-forward", "toggle")
        key "K_TAB" action Function(iwt_part1_start_fast_skip)
    else:
        key "K_TAB" action NullAction()
    key "game_menu" action ShowMenu("iwt_pause")
    text ("1 / 2 選擇｜F5 / F9 存讀" if choosing else "TAB 快轉") pos (72, 664) size 17 color "#aeb9bb"
    hbox:
        pos (424, 650)
        spacing 8
        textbutton "回退" id "p1_rollback" style "iwt_p1_tool" action Rollback()
        textbutton "紀錄" id "p1_history" style "iwt_p1_tool" action ShowMenu("history")
        textbutton "自動" id "p1_auto" style "iwt_p1_tool" action Preference("auto-forward", "toggle") sensitive (not choosing)
        textbutton "快轉" id "p1_skip" style "iwt_p1_tool" action Function(iwt_part1_start_fast_skip) sensitive (not choosing)
        textbutton "大字" id "p1_size" style "iwt_p1_tool" action SetField(persistent, "iwt_part1_large", not persistent.iwt_part1_large) selected persistent.iwt_part1_large
        textbutton "存檔" id "p1_save" style "iwt_p1_tool" action ShowMenu("iwt_part1_save")
        textbutton "讀檔" id "p1_load" style "iwt_p1_tool" action ShowMenu("iwt_part1_load")
        textbutton "選單" id "p1_pause" style "iwt_p1_tool" action ShowMenu("iwt_pause")

screen iwt_part1_pause_contents():
    use iwt_panel("第一部暫停", "NARROW ISLANDS  /  SYSTEM")
    text iwt_part1_title pos (86, 120) size 30
    text "第一部正式候選版｜獨立存檔，從目前段落繼續。" pos (87, 165) style "iwt_note"
    vbox:
        pos (85, 215)
        spacing 10
        textbutton "繼續閱讀" style "iwt_option" action Return()
        textbutton "儲存進度" style "iwt_option" action ShowMenu("iwt_part1_save")
        textbutton "讀取進度" style "iwt_option" action ShowMenu("iwt_part1_load")
        textbutton "系統設定" style "iwt_option" action ShowMenu("preferences")
        textbutton "回主選單" style "iwt_option" action MainMenu(confirm=True, save=False)
        textbutton "離開遊戲" style "iwt_option" action Quit(confirm=True)
    vbox:
        pos (709, 215)
        spacing 10
        textbutton "閱讀紀錄" style "iwt_option" action ShowMenu("history")
        textbutton "快速存檔    /    F5" style "iwt_option" action iwt_part1_quicksave_action()
        textbutton "快速讀取    /    F9" style "iwt_option" action iwt_part1_quickload_action()
        textbutton "閱讀大字" id "p1_pause_size" style "iwt_option" action SetField(persistent, "iwt_part1_large", not persistent.iwt_part1_large) selected persistent.iwt_part1_large
        textbutton "操作說明" style "iwt_option" action ShowMenu("iwt_help")
    use iwt_part1_storage_keys
    use iwt_back

screen iwt_part1_save():
    tag menu
    use iwt_part1_file_contents(True)

screen iwt_part1_load():
    tag menu
    use iwt_part1_file_contents(False)

screen iwt_part1_file_contents(saving):
    use iwt_panel("第一部儲存進度" if saving else "第一部讀取進度", "NARROW ISLANDS  /  " + ("SAVE" if saving else "LOAD"))
    text "六個手動槽位｜與原型、不同修訂版分開" pos (78, 108) size 23
    $ quick = iwt_part1_slot("quick")
    if saving:
        textbutton "快速存檔" id "p1_quick_save" style "iwt_small" pos (1028, 96) action iwt_part1_quicksave_action()
    else:
        textbutton "快速讀取" id "p1_quick_load" style "iwt_small" pos (1028, 96) sensitive iwt_part1_loadable(quick) action iwt_part1_quickload_action()
    grid 2 3:
        pos (78, 159)
        spacing 16
        for n in range(1, 7):
            $ slot = iwt_part1_slot("manual", n)
            $ info = FileJson(slot, slot=True)
            $ occupied = FileLoadable(slot, slot=True) or bool(info)
            $ compatible = iwt_part1_loadable(slot)
            $ task = FileSave(slot, slot=True, action=Notify("第一部已儲存至 %02d" % n)) if saving else FileLoad(slot, slot=True)
            fixed:
                xysize (554, 136)
                button:
                    id ("p1_slot_%d" % n)
                    action task
                    sensitive ((saving and iwt_mode == "part1" and not main_menu and iwt_part1_writeable(slot)) or (not saving and compatible))
                    padding (0, 0)
                    xysize (554, 136)
                    background Solid("#151b1f")
                    hover_background Solid("#324047")
                    insensitive_background Solid("#111619")
                    add Solid("#070a0c") pos (14, 14) xysize (192, 108)
                    if compatible:
                        add FileScreenshot(slot, slot=True) pos (14, 14) xysize (192, 108)
                    else:
                        text "—" color "#758186" pos (98, 50)
                    text ("%02d" % n) size 20 pos (227, 12) color "#bcc9cb"
                    text (FileSaveName(slot, empty="空白", slot=True) if compatible or not occupied else "版本不相容（保留原檔）") size 19 pos (227, 42) xmaximum 310 substitute False
                    text FileTime(slot, format="%Y-%m-%d %H:%M", slot=True) style "iwt_note" pos (227, 105)
    # Chapter title remains in manual slot metadata. Old text revisions are
    # retained in storage, but not offered by a changed script.
    text ("修訂識別：" + iwt_part1_save_revision[:12]) style "iwt_note" pos (78, 614)
    use iwt_back
