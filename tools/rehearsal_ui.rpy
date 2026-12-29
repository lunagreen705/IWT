# Private isolated rehearsal controls. Not a replacement for IWT production UI.
init -2 python:
    gui.init(1280, 720)
default persistent.iwt_directed_large_text = False
default persistent.iwt_directed_mixer_setup = False
default persistent.iwt_directed_seen_lines = ()
default persistent.iwt_directed_seen_cg = ()
default persistent.iwt_directed_seen_music = ()
define config.history_length = 200
define config.preserve_volume_when_muted = True

init python:
    renpy.music.register_channel("iwt_ed_review", mixer="music", loop=False)
    def iwt_ui_literal(value):
        return str(value).replace("{", "{{")

    def iwt_ui_mark(field, item):
        values = getattr(persistent, field)
        if item not in values:
            setattr(persistent, field, values + (item,))

    def iwt_ui_init_mixers():
        if persistent.iwt_directed_mixer_setup:
            return
        # Existing isolated preferences shared ambience/detail with sound.
        # Carry their previous gain/mute forward exactly once, not every launch.
        gain = preferences.get_volume("sfx")
        muted = preferences.get_mute("sfx")
        for mixer in ("iwt_ambience","iwt_detail"):
            preferences.set_volume(mixer,gain)
            preferences.set_mute(mixer,muted)
        persistent.iwt_directed_mixer_setup = True

    def iwt_ui_title():
        return "PRIVATE PREVIEW / CANDIDATE ASSETS" if iwt_directed_preview_only else "PRIVATE QA / APPROVED ASSETS ONLY"

style iwt_rehearsal_button:
    background Solid("#232a25")
    hover_background Solid("#454f43")
    insensitive_background Solid("#171b18")
    padding (18, 10)
style iwt_rehearsal_button_text:
    font iwt_directed_font
    size 24
    color "#e9e3d5"
    insensitive_color "#777b72"
    hover_color "#ffffff"
style iwt_rehearsal_small is iwt_rehearsal_button
style iwt_rehearsal_small_text is iwt_rehearsal_button_text:
    size 18
style iwt_rehearsal_mixbar:
    bar_vertical False
    bar_invert False
    left_bar Solid("#748b73")
    right_bar Solid("#2a342c")
    thumb Transform(Solid("#d9cdac"),xysize=(16,22))
    hover_thumb Transform(Solid("#ffffff"),xysize=(16,22))
style iwt_rehearsal_scroll:
    bar_vertical True
    bar_invert True
    base_bar Solid("#2a342c")
    thumb Solid("#b8b39c")
    hover_thumb Solid("#f4e6b2")
    unscrollable "hide"

screen iwt_rehearsal_header(title, title_size=38):
    add Solid("#101511")
    text ("IWT EDITOR / " + iwt_ui_title()) font iwt_directed_font size 18 color "#b9b7a5" pos (85, 42)
    add Solid("#c1b58e") pos (85, 76) xysize (1110, 1)
    text title substitute False font iwt_directed_font size title_size color "#e9e3d5" pos (85, 100)

screen main_menu():
    tag menu
    on "show" action [Function(iwt_directed_shutdown),Function(iwt_ui_init_mixers)]
    use iwt_rehearsal_header("我也想知道｜獨立排演")
    text "I WONDER, TOO" font iwt_directed_font size 28 color "#c4b48b" pos (87, 160)
    text "編輯器測試專案，非正式發行版" font iwt_directed_font size 19 color "#a0a89d" pos (87, 207)
    vbox:
        pos (85, 275)
        spacing 12
        textbutton "開始排演" id "ed_main_start" style "iwt_rehearsal_button" action Start()
        textbutton "讀取進度" id "ed_main_load" style "iwt_rehearsal_button" action ShowMenu("iwt_rehearsal_storage", "load")
        textbutton "系統設定" id "ed_main_settings" style "iwt_rehearsal_button" action ShowMenu("iwt_rehearsal_settings")
        textbutton "排演回顧" id "ed_main_review" style "iwt_rehearsal_button" action ShowMenu("iwt_rehearsal_review")
        textbutton "離開" id "ed_main_quit" style "iwt_rehearsal_button" action Quit(confirm=False)
    text "DOS / PRIVATE WORKBENCH" font iwt_directed_font size 20 color "#7c8479" xalign .88 ypos 630

screen iwt_rehearsal_pause():
    tag menu
    use iwt_rehearsal_header("排演選單")
    vbox:
        pos (85, 200)
        spacing 12
        textbutton "返回閱讀" id "ed_resume" style "iwt_rehearsal_button" action Return()
        textbutton "儲存進度" id "ed_pause_save" style "iwt_rehearsal_button" action ShowMenu("iwt_rehearsal_storage", "save")
        textbutton "讀取進度" id "ed_pause_load" style "iwt_rehearsal_button" action ShowMenu("iwt_rehearsal_storage", "load")
        textbutton "匯出可攜進度" id "ed_export_checkpoint" style "iwt_rehearsal_button" action Function(iwt_directed_export_checkpoint)
        textbutton "閱讀紀錄" id "ed_pause_history" style "iwt_rehearsal_button" action ShowMenu("iwt_rehearsal_history")
        textbutton "系統設定" id "ed_pause_settings" style "iwt_rehearsal_button" action ShowMenu("iwt_rehearsal_settings")
        textbutton "回主選單" id "ed_pause_main" style "iwt_rehearsal_button" action MainMenu(confirm=True,save=False)
    key "game_menu" action Return()

screen iwt_rehearsal_storage(mode):
    tag menu
    use iwt_rehearsal_header("儲存進度" if mode == "save" else "讀取進度")
    grid 3 2:
        pos (85, 180)
        spacing 16
        for i in range(1, 7):
            button:
                id ("ed_slot_%d" % i)
                xysize (355, 220)
                background Solid("#242a25")
                hover_background Solid("#3b4940")
                action (FileSave(i,page=1,confirm=True) if mode=="save" else FileLoad(i,page=1,confirm=True))
                vbox:
                    spacing 6
                    text ("%02d" % i) font iwt_directed_font size 20 color "#c4b48b"
                    if FileLoadable(i,page=1):
                        add FileScreenshot(i,page=1) xysize (204, 114)
                        text FileTime(i,format="%Y-%m-%d %H:%M",page=1) font iwt_directed_font size 17
                        text iwt_ui_literal(FileSaveName(i,page=1)) substitute False font iwt_directed_font size 16 xmaximum 340
                    else:
                        text "空白存檔" font iwt_directed_font size 22 color "#a0a89d"
    textbutton "返回" id "ed_storage_back" style "iwt_rehearsal_button" pos (1050, 650) action Return()
    key "game_menu" action Return()

screen iwt_rehearsal_settings():
    tag menu
    use iwt_rehearsal_header("系統設定")
    hbox:
        pos (85, 185)
        spacing 70
        vbox:
            xsize 520
            spacing 12
            text "文字與閱讀" font iwt_directed_font size 24 color "#c4b48b"
            text "文字速度" font iwt_directed_font size 20
            bar value Preference("text speed") xsize 450
            text "自動翻頁速度" font iwt_directed_font size 20
            bar value Preference("auto-forward time") xsize 450
            textbutton ("大字：開" if persistent.iwt_directed_large_text else "大字：關") id "ed_large_text" style "iwt_rehearsal_small" action ToggleField(persistent,"iwt_directed_large_text")
            textbutton ("減少動態：開" if persistent.iwt_directed_reduced else "減少動態：關") id "ed_reduce_pref" style "iwt_rehearsal_small" action [ToggleField(persistent,"iwt_directed_reduced"),Function(iwt_directed_refresh_quality)]
            textbutton ("效能優先：開" if persistent.iwt_directed_performance else "效能優先：關") id "ed_performance_pref" style "iwt_rehearsal_small" action [ToggleField(persistent,"iwt_directed_performance"),Function(iwt_directed_refresh_quality)]
            textbutton "切換系統朗讀" id "ed_tts" style "iwt_rehearsal_small" action Preference("self voicing","toggle")
        vbox:
            xsize 520
            spacing 12
            text "獨立混音｜玩家音量" font iwt_directed_font size 24 color "#c4b48b"
            for mixer, caption in (("main","總音量"),("music","配樂"),("iwt_ambience","環境"),("sfx","事件音效"),("iwt_detail","細節音效")):
                hbox:
                    spacing 8
                    text caption font iwt_directed_font size 19 xsize 95 yalign .5
                    bar id ("ed_mixer_"+mixer) style "iwt_rehearsal_mixbar" value MixerValue(mixer) xysize (240,22) yalign .5
                    text ("%d%%" % round(preferences.get_volume(mixer)*100)) font iwt_directed_font size 16 xsize 55 yalign .5
                    if mixer != "main":
                        textbutton ("已靜音" if preferences.get_mute(mixer) else "靜音") id ("ed_mute_"+mixer) style "iwt_rehearsal_small" action Preference("mixer "+mixer+" mute","toggle")
            textbutton "全部靜音／取消" id "ed_mute_all" style "iwt_rehearsal_small" action Preference("all mute","toggle")
            text "玩家混音不改劇本 cue 音量或計時。快捷鍵 L、A、H、F5／F9、F3。" font iwt_directed_font size 18 color "#adb4a9" xmaximum 460
    textbutton "返回" id "ed_settings_back" style "iwt_rehearsal_button" pos (1050, 650) action Return()
    key "game_menu" action Return()

screen iwt_rehearsal_history():
    tag menu
    predict False
    use iwt_rehearsal_header("閱讀紀錄")
    viewport:
        id "ed_history_scroll"
        pos (85, 178)
        xysize (1084, 450)
        mousewheel True
        draggable True
        vbox:
            spacing 16
            for item in _history_list:
                if item.who:
                    text item.who substitute False font iwt_directed_font size 19 color "#c4b48b"
                text renpy.filter_text_tags(item.what,allow={"alt","noalt","rt","rb"}) substitute False font iwt_directed_font size 23 xmaximum 1040
            if not _history_list:
                text "尚無閱讀紀錄" font iwt_directed_font size 22 color "#9a9e96"
    vbar:
        style "iwt_rehearsal_scroll"
        pos (1175,180)
        xysize (20,450)
        value YScrollValue("ed_history_scroll")
    textbutton "返回" id "ed_history_back" style "iwt_rehearsal_button" pos (1050,650) action Return()
    key "game_menu" action Return()

screen iwt_rehearsal_review():
    tag menu
    use iwt_rehearsal_header("排演回顧｜已讀內容")
    viewport:
        id "ed_review_scroll"
        pos (85,180)
        xysize (1084,450)
        mousewheel True
        draggable True
        vbox:
            spacing 10
            text "已閱讀的場次（不改遊戲變數）" font iwt_directed_font size 24 color "#c4b48b"
            for scene, title in iwt_directed_review_scenes.items():
                if any(pair[0]==scene for pair in persistent.iwt_directed_seen_lines):
                    textbutton "[title!q]" id ("ed_review_scene_"+scene) style "iwt_rehearsal_small" action [Stop("iwt_ed_review"),ShowMenu("iwt_rehearsal_review_lines",scene)]
            text "已遇到且核准的事件圖" font iwt_directed_font size 24 color "#c4b48b"
            for comp, asset in iwt_directed_review_cg.items():
                if comp in persistent.iwt_directed_seen_cg and iwt_directed_media_path(asset):
                    textbutton asset id ("ed_review_cg_"+comp) style "iwt_rehearsal_small" action [Stop("iwt_ed_review"),ShowMenu("iwt_rehearsal_review_cg",asset)]
            text "已聽過且核准的原創配樂" font iwt_directed_font size 24 color "#c4b48b"
            for asset in iwt_directed_review_music:
                if asset in persistent.iwt_directed_seen_music and iwt_directed_media_path(asset):
                    textbutton asset id ("ed_review_music_"+asset) style "iwt_rehearsal_small" action Play("iwt_ed_review",iwt_directed_media_path(asset))
            if not persistent.iwt_directed_seen_lines and not persistent.iwt_directed_seen_cg and not persistent.iwt_directed_seen_music:
                text "尚無回顧內容；開始排演後解鎖。" font iwt_directed_font size 20 color "#a0a89d"
    vbar:
        style "iwt_rehearsal_scroll"
        pos (1175,180)
        xysize (20,450)
        value YScrollValue("ed_review_scroll")
    textbutton "停止聆聽" id "ed_review_stop" style "iwt_rehearsal_small" pos (850,650) action Stop("iwt_ed_review")
    textbutton "返回" id "ed_review_exit" style "iwt_rehearsal_button" pos (1050,650) action [Stop("iwt_ed_review"),Return()]
    key "game_menu" action [Stop("iwt_ed_review"),Return()]

screen iwt_rehearsal_review_lines(scene):
    tag menu
    use iwt_rehearsal_header(iwt_ui_literal(iwt_directed_review_scenes.get(scene,scene)))
    viewport:
        id "ed_review_lines_scroll"
        pos (85,180)
        xysize (1084,450)
        mousewheel True
        draggable True
        vbox:
            spacing 14
            for pair, value in iwt_directed_review_lines.items():
                if pair[0]==scene and pair in persistent.iwt_directed_seen_lines:
                    text iwt_ui_literal(value[0]) substitute False font iwt_directed_font size 19 color "#c4b48b"
                    text iwt_ui_literal(value[1]) substitute False font iwt_directed_font size 23 xmaximum 1040
    vbar:
        style "iwt_rehearsal_scroll"
        pos (1175,180)
        xysize (20,450)
        value YScrollValue("ed_review_lines_scroll")
    textbutton "回顧目錄" id "ed_review_back" style "iwt_rehearsal_button" pos (1000,650) action ShowMenu("iwt_rehearsal_review")
    key "game_menu" action ShowMenu("iwt_rehearsal_review")

screen iwt_rehearsal_review_cg(asset):
    tag menu
    add Solid("#101511")
    if iwt_directed_media_path(asset):
        add Transform(iwt_directed_media_path(asset),xysize=(1280,720),fit="contain")
    textbutton "回顧目錄" style "iwt_rehearsal_button" pos (1000,650) action ShowMenu("iwt_rehearsal_review")
    key "game_menu" action ShowMenu("iwt_rehearsal_review")


screen confirm(message, yes_action, no_action):
    modal True
    zorder 220
    add Solid("#060907d9")
    frame:
        xalign .5
        yalign .5
        xysize (680,230)
        background Solid("#222b24")
        padding (30,24)
        vbox:
            spacing 22
            text message font iwt_directed_font size 25 xmaximum 620
            hbox:
                spacing 20
                textbutton "確認" id "ed_confirm_yes" style "iwt_rehearsal_button" action yes_action
                textbutton "取消" id "ed_confirm_no" style "iwt_rehearsal_button" action no_action
    key "game_menu" action no_action
