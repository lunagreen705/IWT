# W-17 僅為獨立試段的測試圖號，與開場填報無關。
init python:
    def iwt_match(query, clues):
        if not query.strip():
            return "請輸入圖號。"
        if "W-17" in iwt_lookup_ids(query, clues):
            return ""
        return "查無圖號。請核對借閱索引，再試一次。"

screen iwt_search(problem):
    use iwt_auto_point("search")
    use iwt_trial_header("黃昏    /    圖紙檢索", "ARCHIVE    /    04-B")
    default query = ""
    text "中央教務終端" size 39 pos (86, 130)
    text "請輸入索引上的圖號或圖名。" pos (87, 234)
    add Solid("#283034") pos (86, 304) xysize (618, 73)
    text ">" pos (110, 316) size 32
    input:
        id "query"
        value ScreenVariableInputValue("query", returnable=True)
        pos (155, 314)
        length 14
        size 33
        color "#f5fbfa"
        font lamp_font
    if problem and not query:
        text problem pos (86, 400) size 22
    hbox:
        pos (85, 509)
        spacing 15
        textbutton "檢索" style "iwt_small" action Return(query)
        textbutton "清除" style "iwt_small" action SetScreenVariable("query", "")
    add Solid("#3d494d") pos (759, 133) xysize (1, 428)
    text "借閱索引" style "iwt_note" pos (821, 155)
    text "舊翼西側立面圖" pos (821, 222)
    text "W-17" size 44 pos (821, 286)
    textbutton "帶入圖號" style "iwt_small" pos (821, 393) action SetScreenVariable("query", "W-17")
    textbutton "帶入圖名" style "iwt_small" pos (1009, 393) action SetScreenVariable("query", "舊翼西側立面圖")

screen iwt_sheet_result():
    use iwt_trial_header("黃昏    /    檢索結果", "MATCHES    /    02")
    text "W-17    舊翼西側立面圖" size 33 pos (88, 141)
    for i, revision in enumerate(("原圖", "修訂圖")):
        add Solid("#405053") pos (89, 268 + 78 * i) xysize (1100, 1)
        text ("0%d    /    %s" % (i + 1, revision)) pos (90, 283 + 78 * i) size 26
        text "可調閱" pos (1088, 286 + 78 * i) style "iwt_note"
    textbutton "調出兩版圖紙" style "iwt_option" pos (89, 505) action Return()

# 對照工作台只畫可操作的製圖線，保留給 A 組替換正式圖紙的位置。
screen iwt_overlay():
    default view = "old"
    default hint = ""
    use iwt_trial_header("深夜    /    圖紙對照", "W-17    /    A.WEBER")
    text "舊翼西側立面圖" size 32 pos (81, 119)
    hbox:
        pos (526, 119)
        spacing 8
        for mode, caption in (("old", "原圖"), ("new", "修訂圖"), ("both", "疊圖")):
            textbutton caption style "iwt_small" xsize 168 selected (view == mode) action [SetScreenVariable("view", mode), SetScreenVariable("hint", "")]
    fixed:
        pos (83, 210)
        xysize (1114, 300)
        add Solid("#101619")
        for x in range(9, 1114, 24):
            add Solid("#253035") pos (x, 0) xysize (1, 300)
        for y in range(10, 300, 24):
            add Solid("#253035") pos (0, y) xysize (1114, 1)
        $ original = iwt_media("sheet_w17_old")
        $ revised = iwt_media("sheet_w17_new")
        $ paired = original and revised
        if paired:
            if view != "new":
                add original
            if view == "new":
                add revised
            elif view == "both":
                add Transform(revised, matrixcolor=BrightnessMatrix(-0.41))
        else:
            for y in (49, 55, 237, 250):
                add Solid("#899399") pos (39, y) xysize (1036, 2)
        for i in range(7):
            $ left = 85 + i * 144
            if not paired and (view != "new" or i != 4):
                $ tone = "#e9eeef" if view != "both" or i == 4 else "#79868c"
                for x in (0, 41, 82):
                    add Solid(tone) pos (left + x, 82) xysize (2, 136)
                for y in (82, 123, 216):
                    add Solid(tone) pos (left, y) xysize (84, 2)
                add Solid(tone) pos (left - 5, 221) xysize (94, 2)
            text ("%02d" % (i + 1)) pos (left + 31, 263) size 16 color "#a4afb2"
            if view == "both":
                button:
                    id ("pane_%d" % (i + 1))
                    pos (left - 12, 70)
                    xysize (108, 164)
                    background None
                    hover_background Solid("#ffffff19")
                    action (Return("window") if i == 4 else SetScreenVariable("hint", "這扇窗在兩版都找得到。"))
    text (hint or ("點選只有原圖才有的窗。" if view == "both" else "切換兩個版本，再按「疊圖」比對窗格。")) pos (83, 552) size 22

label iwt_lookup:
    $ iwt_arrive("lookup")
    $ save_name = "黃昏 ／ 圖紙檢索"
    $ iwt_problem = ""
    label .retry:
    call screen iwt_search(iwt_problem)
    $ iwt_problem = iwt_match(_return, iwt_clues)
    if iwt_problem:
        jump .retry
    $ save_name = "黃昏 ／ 檢索結果"
    $ iwt_timepoint("成功查圖")
label iwt_resume_result:
    call screen iwt_sheet_result
    $ iwt_clues = iwt_record(iwt_clues, "revisions")
    jump iwt_night
