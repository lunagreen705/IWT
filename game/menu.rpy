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
    add Transform("art/classroom.png", xysize=(1280, 720), alpha=0.095)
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

screen main_menu():
    tag menu
    use iwt_panel("中央教務終端", "N.WEISS    /    01")
    text "我也想知道" size 57 pos (78, 108)
    text "I WONDER, TOO" size 24 color "#c1cbcd" pos (84, 190)
    text "寫了兩遍的我    /    I WRITE TWICE" size 20 color "#a9b2b6" pos (84, 239)
    vbox:
        pos (84, 298)
        spacing 10
        textbutton "01     新遊戲" style "iwt_option" action Start()
        textbutton "02     讀取進度" style "iwt_option" action ShowMenu("load")
        textbutton "03     系統設定" style "iwt_option" action ShowMenu("preferences")
        textbutton "04     獨立試演" style "iwt_option" action ShowMenu("iwt_studies")
        textbutton "00     離開遊戲" style "iwt_option" action Quit(confirm=True)
    add Solid("#526065") pos (649, 115) xysize (1, 482)
    for i in range(33):
        add Solid("#758184") pos (649, 115 + i * 15) xysize (12 if i % 4 == 0 else 4, 1)
    add "art/ink/clear-window.png" pos (735, 105)
    text "FIG. 01    /    透明" style "iwt_note" xcenter 935 ypos 576
    text "國立高等工業預科學院    /    檔案檢索與系統編目科" style "iwt_note" pos (65, 662)
    text ("IWT    " + config.version) style "iwt_note" xanchor 1.0 pos (1215, 662)

screen iwt_studies():
    tag menu
    use iwt_panel("獨立試演", "PREVIEW    /    04")
    text "試演目錄" size 42 pos (84, 120)
    text "可單獨試讀。試演不會寫入遊戲進度。" style "iwt_note" pos (86, 204)
    vbox:
        pos (84, 283)
        spacing 15
        textbutton "01     開場獨白    /    04-B" style "iwt_option" action Start("iwt_read_study")
        textbutton "02     頁邊        /    姊妹同場" style "iwt_option" action Start("iwt_duo")
        textbutton "03     姊妹        /    八種表情" style "iwt_option" action Start("iwt_faces")
        textbutton "04     檢索        /    圖紙對照" style "iwt_option" action Start("iwt_search_study")
    use iwt_stein_selector
    use iwt_back

screen iwt_pause():
    tag menu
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
    add Transform("art/ink/clear-window.png", alpha=0.65) pos (734, 122)
    use iwt_back

screen save():
    tag menu
    use iwt_files(True)

screen load():
    tag menu
    use iwt_files(False)

screen iwt_files(saving):
    use iwt_panel("儲存進度" if saving else "讀取進度", "SAVE" if saving else "LOAD")
    text ("選擇儲存位置" if saving else "選擇讀取位置") pos (78, 101) size 31
    if not saving and not any(FileLoadable(n, page=1) for n in range(1, 7)):
        text "還沒有存檔。" style "iwt_note" xanchor 1.0 pos (1203, 113)
    grid 2 3:
        pos (78, 167)
        spacing 16
        for n in range(1, 7):
            $ occupied = FileLoadable(n, page=1)
            button:
                id ("slot_%d" % n)
                action (FileSave(n, page=1, newest=False, action=Notify("已儲存至 %02d" % n)) if saving else FileLoad(n, page=1, newest=False))
                padding (0, 0)
                xysize (554, 136)
                background Solid("#151b1f")
                hover_background Solid("#324047")
                insensitive_background Solid("#111619")
                add Solid("#070a0c") pos (14, 14) xysize (192, 108)
                if occupied:
                    add FileScreenshot(n, page=1) pos (14, 14) xysize (192, 108)
                else:
                    text "—" color "#758186" pos (98, 50)
                text ("%02d" % n) size 20 pos (227, 13) color "#bcc9cb"
                text FileSaveName(n, empty="空白", page=1) size 22 pos (227, 48) xmaximum 320 color ("#f3f5f4" if occupied else "#8b999e")
                text FileTime(n, format="%Y-%m-%d   %H:%M", page=1) style "iwt_note" pos (227, 93)
    use iwt_back

screen preferences():
    tag menu
    use iwt_panel("系統設定", "PREFERENCES    /    04-B")
    text "閱讀" size 30 pos (84, 100)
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
    text "聲音" size 30 pos (84, 373)
    text "試作版尚未收錄音樂與音效。" style "iwt_note" pos (321, 383)
    for i, (title, pref) in enumerate((("配樂", "music volume"), ("環境", "mixer iwt_amb volume"), ("音效", "sound volume"))):
        text title pos (84, 438 + 60 * i)
        bar:
            pos (321, 442 + 60 * i)
            xysize (726, 30)
            id ("level_%d" % i)
            value Preference(pref)
            left_bar Solid("#c8d5d5")
            right_bar Solid("#293135")
            thumb Solid("#f5faf8", xsize=8)
            thumb_offset 4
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
