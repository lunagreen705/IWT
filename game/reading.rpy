# 不更改原稿。已讀判定、回退和歷史紀錄採用 Ren'Py 自帶的對話狀態。
style iwt_tool is iwt_small:
    xysize (102, 42)
style iwt_tool_text is iwt_small_text:
    size 19

screen iwt_tools():
    use iwt_storage_keys
    key "K_l" action ShowMenu("history")
    key "K_a" action Preference("auto-forward", "toggle")
    hbox:
        spacing 8
        textbutton "回退" style "iwt_tool" action Rollback()
        textbutton "紀錄" id "reader_log" style "iwt_tool" action ShowMenu("history")
        textbutton "自動" id "reader_auto" style "iwt_tool" action Preference("auto-forward", "toggle")
        textbutton "快轉" style "iwt_tool" action Skip()
        textbutton "隱藏" style "iwt_tool" action HideInterface()
        if iwt_mode == "story":
            textbutton "存檔" style "iwt_tool" action ShowMenu("save")
        else:
            textbutton "回主選單" style "iwt_tool" action MainMenu(confirm=False, save=False)
        textbutton "選單" style "iwt_tool" action ShowMenu("iwt_pause")

screen iwt_read_controls():
    text "空白鍵翻頁    /    H 隱藏" style "iwt_note" pos (84, 632)
    fixed:
        pos (435, 619)
        xysize (762, 42)
        use iwt_tools

screen history():
    tag menu
    predict False
    use iwt_panel("閱讀紀錄" if iwt_mode == "part1" else "閱讀紀錄", "HISTORY    /    %03d" % len(_history_list))
    if not _history_list:
        text "還沒有閱讀紀錄。" align (0.5, 0.5)
    else:
        viewport:
            id "history_view"
            pos (84, 105)
            xysize (1112, 501)
            mousewheel True
            draggable True
            pagekeys True
            arrowkeys True
            yinitial 1.0
            vbox:
                spacing 17
                for n, entry in enumerate(_history_list, 1):
                    $ line = renpy.filter_text_tags(entry.what, allow=[])
                    $ speaker = entry.who or ("旁白" if iwt_mode == "part1" else ("04-B" if line.startswith(">") else "埃斯特"))
                    hbox:
                        spacing 25
                        text ("%03d" % n) style "iwt_note" xsize 53 ypos 6
                        text speaker xsize 140 size 22 color "#afc4c4" ypos 2 substitute False
                        text line size 24 line_spacing 5 xmaximum 855 substitute False
                    add Solid("#323c41") xysize (1090, 1)
        vbar:
            pos (1204, 104)
            xysize (8, 502)
            value YScrollValue("history_view")
            top_bar Solid("#293135")
            bottom_bar Solid("#293135")
            thumb Solid("#c8d5d5")
    use iwt_back

screen iwt_help():
    tag menu
    use iwt_panel("閱讀設定與操作", "MANUAL    /    09")
    text "自動翻頁間隔" size 29 pos (84, 114)
    hbox:
        pos (381, 108)
        spacing 12
        for seconds, caption in ((22, "慢"), (14, "標準"), (8, "快")):
            textbutton caption style "iwt_small" action Preference("auto-forward time", seconds)
    # The prototype's controls remain unchanged. Part 1 uses its separate
    # DOS presentation, fast-skip to a choice, and independent save identity.
    if iwt_mode == "part1" or main_menu:
        $ shortcuts = (("Space / 點擊", "逐字顯示中先補完，再點擊續讀。"), ("A / Tab", "自動閱讀／快轉已讀。跳段會略過未讀，需確認。"), ("1–4 / 方向鍵", "按數字選擇，或以方向鍵移動後按 Enter。"), ("H / L / M", "隱藏文字／最近 200 句紀錄／靜音切換。"), ("PageUp / Esc / F", "回退一步／選單／切換無邊框全螢幕。"), ("F5 / F9", "快速存檔／讀取最近快存。章節與選項另有自動存檔。"))
    else:
        $ shortcuts = (("Space  /  點擊", "補完本句或繼續閱讀。自動播放遇到選擇時停下。"), ("A  /  Tab", "自動翻頁或快轉已讀文字。未讀頁無法快轉。"), ("H  /  L", "隱藏介面或查看最近 200 句。按 H 或點擊可恢復。"), ("PageUp  /  Esc", "回退一步或打開選單。"), ("F5  /  F9", "快速存檔及讀取。"), ("W-17", "檢索時可手動輸入或帶入索引。疊圖時以方向鍵或滑鼠選窗。"))
    vbox:
        pos (85, 205)
        spacing 21
        for shortcut, note in shortcuts:
            hbox:
                spacing (18 if iwt_mode == "part1" or main_menu else 0)
                if iwt_mode == "part1" or main_menu:
                    fixed:
                        xysize (250, 32)
                        text shortcut size 23 color "#aac0c4"
                else:
                    text shortcut size 23 xsize 273 color "#aac0c4"
                text note size 22 xmaximum 804
    textbutton "回系統設定" style "iwt_small" pos (84, 553) action ShowMenu("preferences")
    use iwt_back
