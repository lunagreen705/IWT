# 保留 Ren'Py 的主選單與遊戲選單上下文，儲存的永遠是選單下方的遊戲。
init -2 python:
    gui.init(1280, 720)

style default:
    font "fonts/NotoSansMonoCJKtc-Regular.otf"
    language "unicode"
    size 24
    color "#e5e9e8"
    outlines []

style iwt_option is button:
    xysize (498, 52)
    padding (17, 0)
    background Solid("#151a1cf2")
    hover_background Solid("#e4e9e7")
    selected_background Solid("#c5cdcc")
    insensitive_background Solid("#121517")

style iwt_option_text is button_text:
    font lamp_font
    color "#e6ebea"
    hover_color "#0b0f10"
    selected_color "#0b0f10"
    insensitive_color "#737b7e"
    size 23
    yalign 0.5
    outlines []

style iwt_small is iwt_option:
    xysize (174, 44)
    padding (0, 0)

style iwt_small_text is iwt_option_text:
    xalign 0.5
    size 21

style iwt_note is text:
    size 18
    color "#aeb9bb"

screen iwt_panel(title, index):
    add Solid("#090d0f")
    add Transform("lamp classroom", alpha=0.095)
    add Solid("#06090b75")
    text ("IWT    /    04-B     +     " + title) style "iwt_note" pos (64, 31)
    text index style "iwt_note" xanchor 1.0 pos (1215, 31)
    for y in (76, 636):
        add Solid("#626d70") pos (64, y) xysize (1152, 1)
        for x in (64, 1215):
            add Solid("#e0e5e3") pos (x, y - 4) xysize (1, 9)

screen iwt_back():
    key "game_menu" action Return()
    text ("ESC    /    返回主選單" if main_menu else "ESC    /    繼續閱讀") style "iwt_note" pos (66, 662)
    textbutton "返回" style "iwt_small" pos (1041, 652) action Return()

style iwt_rc_primary is iwt_option:
    xysize (498, 56)
    background Solid("#DCE4E8")
    hover_background Solid("#FFFFFF")
style iwt_rc_primary_text is iwt_option_text:
    color "#172725"
    hover_color "#0b1214"
style iwt_rc_secondary is iwt_option:
    xysize (242, 46)
style iwt_rc_secondary_text is iwt_option_text:
    size 19

screen main_menu():
    tag menu
    use iwt_panel("中央教務終端", "E.WEISS    /    01")
    text "我也想知道" size 57 pos (78, 108)
    text "I WONDER, TOO" size 24 color "#c1cbcd" pos (84, 190)
    text "Ⅰ  孤島    /    Ⅱ  廢墟" pos (84, 229) size 20 color "#aebcb8"
    $ latest = iwt_duo_latest()
    if latest:
        textbutton "繼續遊戲" id "p1_continue" style "iwt_rc_primary" pos (84, 272) action FileLoad(latest, slot=True)
        text FileSaveName(latest, slot=True) style "iwt_note" pos (85, 334) xmaximum 490 substitute False
    textbutton "新遊戲" id "p1_main_start" style ("iwt_option" if latest else "iwt_rc_primary") pos (84, 374 if latest else 288) action Start()
    textbutton "讀取進度" id "p1_main_load" style "iwt_option" pos (84, 436 if latest else 362) action ShowMenu("iwt_part1_load")
    textbutton "系統設定" style "iwt_option" pos (84, 498 if latest else 432) action ShowMenu("preferences")
    textbutton "離開遊戲" style "iwt_option" pos (84, 560 if latest else 502) action Quit(confirm=True)
    add Solid("#526065") pos (649, 115) xysize (1, 482)
    for i in range(33):
        add Solid("#758184") pos (649, 115 + i * 15) xysize (12 if i % 4 == 0 else 4, 1)
    add iwt_card() pos (735, 105)
    add Solid("#10171aeF") pos (724, 563) xysize (485, 65)
    text "Ⅰ  ISLANDS      /      Ⅱ  RUINS" pos (741, 582) size 22 color "#dde9e4"
    text "國立高等工業預科學院    /    檔案檢索與系統編目科" style "iwt_note" pos (65, 662)
    text ("IWT    " + config.version) style "iwt_note" xanchor 1.0 pos (1215, 662)

screen iwt_pause():
    tag menu
    if iwt_mode == "part1":
        use iwt_part1_pause_contents
    else:
        use iwt_panel("暫停", "SYSTEM    /    04-B")
        text save_name pos (86, 125) size 35
        vbox:
            pos (85, 215)
            spacing 10
            textbutton "繼續閱讀" style "iwt_option" action Return()
            if iwt_mode == "story":
                textbutton "儲存進度" style "iwt_option" action ShowMenu("save")
                textbutton "讀取進度" style "iwt_option" action ShowMenu("load")
            textbutton "系統設定" style "iwt_option" action ShowMenu("preferences")
            textbutton "回主選單" style "iwt_option" action MainMenu(confirm=iwt_mode == "story", save=False)
            textbutton "離開遊戲" style "iwt_option" action Quit(confirm=True)
        use iwt_trace_window(quiet=True)
        vbox:
            pos (709, 215)
            spacing 10
            textbutton "閱讀紀錄" style "iwt_option" action ShowMenu("history")
            if iwt_mode == "story":
                textbutton "快速存檔    /    F5" style "iwt_option" action QuickSave("已快速存檔")
                textbutton "快速讀取    /    F9" style "iwt_option" sensitive iwt_quick_loadable() action QuickLoad()
            textbutton "操作說明" style "iwt_option" action ShowMenu("iwt_help")
        use iwt_storage_keys
        use iwt_back

screen save():
    tag menu
    if iwt_mode == "part1" and not main_menu:
        use iwt_part1_file_contents(True)
    else:
        use iwt_files(True)

screen load():
    tag menu
    if iwt_mode == "part1" and not main_menu:
        use iwt_part1_file_contents(False)
    else:
        use iwt_files(False)

screen preferences():
    tag menu
    use iwt_panel("系統設定", "PREFERENCES    /    04-B")
    text "閱讀" size 30 pos (84, 100)
    hbox:
        pos (321, 101)
        spacing 10
        for large, caption in ((False, "標準文字"), (True, "放大文字")):
            textbutton caption style "iwt_small" selected (persistent.iwt_part1_large == large) action SetField(persistent, "iwt_part1_large", large)
        text "＞我也想知道。" size (31 if persistent.iwt_part1_large else 26) yalign 0.5 color "#E6EDEF"
    text "字速" pos (84, 166)
    hbox:
        pos (321, 161)
        spacing 10
        for speed, title in ((8, "慢  08"), (14, "標準  14"), (28, "快  28"), (0, "即時")):
            textbutton title style "iwt_small" action Preference("text speed", speed)
    text "情緒顯色" pos (84, 226)
    hbox:
        pos (321, 221)
        spacing 10
        textbutton "點線面" style "iwt_small" action SetField(persistent, "iwt_geometry", True)
        textbutton "純字色" style "iwt_small" action SetField(persistent, "iwt_geometry", False)
    text "減少動態" pos (84, 286)
    hbox:
        pos (321, 281)
        spacing 10
        textbutton "關" style "iwt_small" action SetField(persistent, "iwt_reduced", False)
        textbutton "開" style "iwt_small" action SetField(persistent, "iwt_reduced", True)
        text "直接顯示全文，保留字色。" style "iwt_note" yalign 0.5
    add Solid("#536066") pos (84, 356) xysize (1112, 1)
    text "聲音" size 30 pos (84, 367)
    text "調整音量" style "iwt_note" pos (321, 377)
    for i, (title, pref) in enumerate((("配樂", "music volume"), ("環境", "mixer iwt_amb volume"), ("音效", "sound volume"))):
        text title pos (84, 416 + 47 * i)
        bar:
            pos (321, 420 + 47 * i)
            xysize (726, 30)
            id ("level_%d" % i)
            value Preference(pref)
            left_bar Solid("#c8d5d5")
            right_bar Solid("#293135")
            thumb Solid("#f5faf8", xsize=8)
            thumb_offset 4
    text "顯示" pos (84, 576)
    hbox:
        pos (321, 568)
        spacing 10
        textbutton "視窗" style "iwt_small" action Preference("display", "window")
        textbutton "無邊框全螢幕" style "iwt_small" action Preference("display", "fullscreen")
        textbutton "閱讀設定" style "iwt_small" action ShowMenu("iwt_help")
        textbutton (("對話框  實色", "對話框  微透", "對話框  半透")[persistent.iwt_dos_panel]) style "iwt_small" action SetField(persistent, "iwt_dos_panel", (persistent.iwt_dos_panel + 1) % 3)
    use iwt_back

screen confirm(message, yes_action, no_action):
    modal True
    zorder 200
    key "game_menu" action no_action
    add Solid("#020405c7")
    frame:
        align (0.5, 0.5)
        xsize 800
        padding (40, 30)
        background Solid("#141a1e")
        vbox:
            spacing 24
            text "IWT    /    確認操作" style "iwt_note"
            text iwt_question(message) size 25 xmaximum 715
            hbox:
                xalign 1.0
                spacing 18
                textbutton "取消" style "iwt_small" action no_action
                textbutton "確認" style "iwt_small" action yes_action

screen notify(message):
    zorder 210
    frame:
        align (0.5, 0.05)
        padding (24, 10)
        background Solid("#d1dbdc")
        text message color "#080b0c" size 21
    timer 1.7 action Hide("notify")
