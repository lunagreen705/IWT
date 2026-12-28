# 試玩只驗證維拉的口氣。詞句取自 docs/play.md，選項去向不從文字推論。
init python:
    def iwt_stay_line(traces):
        if "vera" in traces:
            return "我知道很晚了。再一分鐘就好。"
        return "等一下。我還想看下一頁。"

screen iwt_trial_header(title, code):
    use iwt_panel(title, code)
    use iwt_storage_keys
    text "獨立試段    /    舊翼索引" style "iwt_note" pos (66, 662)
    textbutton "回退" style "iwt_small" pos (851, 652) action Rollback()
    textbutton "選單" style "iwt_small" pos (1041, 652) action ShowMenu("iwt_pause")
    key "game_menu" action ShowMenu("iwt_pause")

screen iwt_desk(heard=False):
    if not heard:
        use iwt_auto_point("desk")
    use iwt_trial_header("白天    /    舊書庫", "V.STEIN    /    02")
    add Transform(lamp_actor("classmate", 1 if heard else 0), zoom=0.76) xcenter 938 ypos 102
    text "借閱索引" size 40 pos (85, 123)
    text "W-17    /    舊翼西側立面圖" size 22 color "#b9c5c6" pos (87, 207)
    add Solid("#4a5659") pos (86, 265) xysize (556, 1)
    if heard:
        text "維拉翻著索引。" pos (87, 303)
        text "「再一分鐘就好。」" pos (87, 366) size 30
        textbutton "抄下圖號，去機房。" style "iwt_option" pos (87, 511) action Return("noted")
    else:
        text "維拉找到了圖號。該走了。" pos (87, 303)
        vbox:
            pos (87, 422)
            spacing 14
            textbutton iwt_stay_line(()) style "iwt_option" action Return("stay")
            textbutton "抄下圖號，先去機房。" style "iwt_option" action Return("leave")

screen iwt_night():
    use iwt_auto_point("night")
    use iwt_trial_header("深夜    /    舊翼", "N.WEISS    /    01")
    text "W-17    /    兩版圖紙" style "iwt_note" pos (86, 145)
    text "奧蕾莉亞把透鏡推過來。" size 30 pos (85, 225)
    text "我替她壓住捲起的紙角。" size 30 pos (85, 281)
    vbox:
        pos (86, 424)
        spacing 12
        textbutton iwt_stay_line(iwt_traces) style "iwt_option" action Return("stay")
        textbutton "先把圖紙收起來。" style "iwt_option" action Return("leave")
    if "vera" in iwt_traces:
        add Solid("#39b87e") pos (64, 637) xysize (1152, 4)

screen iwt_trial_end(finished):
    use iwt_trial_header("試玩結束", "END    /    W-17")
    add iwt_card() pos (739, 125)
    text "W-17" size 48 pos (90, 192)
    text ("舊圖上，多了一扇窗。" if finished else "兩張圖紙仍夾在一起。") pos (91, 312) size 29
    hbox:
        pos (91, 485)
        spacing 14
        textbutton "回主選單" style "iwt_option" action Return()
        textbutton "試玩紀錄" style "iwt_small" action Show("iwt_timing")

screen iwt_timing():
    modal True
    zorder 120
    add Solid("#06090bf5")
    use iwt_panel("本次試玩紀錄", "LOCAL    /    09")
    text ("白天留下" if "vera" in iwt_traces else "先去機房") pos (87, 124) size 34
    text ("找到窗格" if "window" in iwt_clues else "收起圖紙") pos (808, 134) color "#b7c9cb"
    vbox:
        pos (90, 223)
        spacing 19
        for label_text, seconds in iwt_times:
            hbox:
                text label_text xsize 468
                text iwt_duration(seconds) size 28 color "#e3ebea"
    text "累計閱讀與操作時間，不含選單。僅存於本局，不會上傳。" style "iwt_note" pos (88, 556)
    textbutton "返回" style "iwt_small" pos (1041, 652) action Hide("iwt_timing")
    key "game_menu" action Hide("iwt_timing")

label iwt_day:
    $ iwt_phase = "白天"
    $ save_name = "白天 ／ 借閱索引"
    call screen iwt_desk
    if _return != "stay":
        jump iwt_take_index
    $ save_name = "白天 ／ 維拉"
label iwt_resume_vera:
    call screen iwt_desk(heard=True)
    $ iwt_voice.add_history("adv", "維拉", "再一分鐘就好。")
    $ iwt_traces = ("vera",)
label iwt_take_index:
    $ iwt_clues = ("W-17",)
    jump iwt_lookup

label iwt_night:
    $ iwt_phase = "深夜"
    $ save_name = "深夜 ／ 舊翼"
    call screen iwt_night
    if _return != "stay":
        jump iwt_finish
    $ iwt_voice.add_history("adv", "諾拉", iwt_stay_line(iwt_traces))
    $ save_name = "深夜 ／ 圖紙對照"
label iwt_resume_overlay:
    call screen iwt_overlay
    $ iwt_clues += ("window",)
label iwt_finish:
    $ iwt_timepoint("試玩結束")
    $ save_name = "試玩結束"
label iwt_resume_end:
    call screen iwt_trial_end("window" in iwt_clues)
    return
