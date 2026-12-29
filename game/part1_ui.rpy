# First Part rehearsal: independent from prototype save/trace progression.
default iwt_part1_ambient = None
default iwt_part1_restore_pending = False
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
            store.iwt_part1_restore_pending = False
            renpy.music.stop(channel="sound")
            renpy.music.stop(channel="iwt_detail")
            iwt_part1_audio("ambient", iwt_part1_ambient, 0.0)

    config.start_interact_callbacks.append(iwt_part1_resume_audio)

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

screen iwt_part1_say(who, what):
    # All authored paragraphs are shown in full without paging outside the script.
    add Solid("#11191c")
    $ background = iwt_media(iwt_part1_bg) if iwt_part1_bg else None
    if background:
        add Transform(background, xysize=(1280, 720), fit="cover")
        add Solid("#11191c88")
    add Solid("#57656d") pos (72, 102) xysize (1136, 1)
    text "第一部試讀    /    NARROW ISLANDS" pos (72, 28) size 18 color "#aeb9bb"
    text iwt_part1_title pos (72, 58) size 27 color "#e5e9e8"
    text ("敘事視角｜" + iwt_part1_view) xanchor 1.0 pos (1208, 32) size 18 color "#aeb9bb"
    for actor, position in iwt_part1_stage:
        if iwt_character_ready(actor, "base"):
            add iwt_character_staged(actor, "base", height=218) xcenter ({"left": 320, "center": 640, "right": 960}[position]) ypos 108
    $ prop = iwt_media(iwt_part1_prop) if iwt_part1_prop else None
    if prop:
        add Transform(prop, xysize=(240, 210), fit="contain") xcenter 640 ypos 110
    $ portrait = iwt_part1_portrait(who)
    if portrait:
        add Transform(portrait, fit="contain", xysize=(144, 144)) pos (1040, 115)
    window:
        id "window"
        background Solid("#0c1114")
        pos (72, 328)
        xysize (1136, 304)
        padding (34, 21)
        vbox:
            spacing 10
            if who is not None:
                text who id "who" size 25 color "#b4ded9"
            text what id "what" size 24 line_spacing 5
    text "SPACE 繼續 ｜ F5 / F9 快速存讀" pos (72, 665) size 18 color "#aeb9bb"
    use iwt_part1_controls

screen iwt_part1_choices(items):
    modal True
    add Solid("#11191c")
    text iwt_part1_title pos (72, 48) size 30 color "#e5e9e8"
    text ("敘事視角｜" + iwt_part1_view) pos (72, 90) size 20 color "#aeb9bb"
    vbox:
        pos (72, 160)
        spacing 25
        for index, item in enumerate(items):
            textbutton item.caption:
                id ("p1_choice_" + str(index))
                action item.action
                xsize 1136
                yminimum 130
                padding (28, 20)
                background Solid("#27373b")
                hover_background Solid("#435b61")
                text_font lamp_font
                text_size 25
                text_color "#e5e9e8"

    use iwt_part1_controls

screen iwt_part1_storage_keys():
    if iwt_mode == "part1":
        key "K_F5" action iwt_part1_quicksave_action()
        key "K_F9" action iwt_part1_quickload_action()

screen iwt_part1_controls():
    use iwt_part1_storage_keys
    key "K_l" action ShowMenu("history")
    key "K_a" action Preference("auto-forward", "toggle")
    key "game_menu" action ShowMenu("iwt_pause")
    hbox:
        pos (548, 650)
        spacing 8
        textbutton "回退" id "p1_rollback" style "iwt_tool" action Rollback()
        textbutton "紀錄" id "p1_history" style "iwt_tool" action ShowMenu("history")
        textbutton "自動" id "p1_auto" style "iwt_tool" action Preference("auto-forward", "toggle")
        textbutton "存檔" id "p1_save" style "iwt_tool" action ShowMenu("iwt_part1_save")
        textbutton "讀檔" id "p1_load" style "iwt_tool" action ShowMenu("iwt_part1_load")
        textbutton "選單" id "p1_pause" style "iwt_tool" action ShowMenu("iwt_pause")

screen iwt_part1_pause_contents():
    use iwt_panel("第一部暫停", "NARROW ISLANDS  /  SYSTEM")
    text iwt_part1_title pos (86, 120) size 30
    text "第一部存檔與原型分開；試讀從目前段落繼續。" pos (87, 165) style "iwt_note"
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
