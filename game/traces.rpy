# W-17 借閱卡供遊戲。正式初遇順序與本篇染色時機由作者決定。
init python:
    # 只記遇到的痕跡。多個痕跡並存時，由編劇為該句明確指定口氣。
    iwt_stay_lines = {
        "nora": "等一下。我還想看下一頁。",
        "vera": "我知道很晚了。再一分鐘就好。",
        "mila": "你也想知道下一頁寫了什麼吧？",
        "laurent": "如果您不趕時間，請容我再查一筆。",
        "gideon": "數字對不上。查完再走。",
        "aurelia": "還差一筆。我們一起看完吧。",
    }

    def iwt_learn(traces, name):
        if name not in iwt_stay_lines or name == "nora":
            raise ValueError("未知的留痕：" + name)
        return traces if name in traces else traces + (name,)

    def iwt_stay_line(traces, voice=None):
        if voice is None:
            voice = traces[0] if len(traces) == 1 else "nora"
        return iwt_stay_lines[voice if voice in traces else "nora"]

    iwt_cards = {
        "vera": {
            "name": "維拉", "code": "V.STEIN", "object": "銀杏書籤",
            "quote": "「再一分鐘就好。」",
            "memory": "她把書籤塞在我手底下。\n奇怪，明明想繼續看的人是我。\n倒是她替我求起情來了。",
            "gesture": "換我替她按住這一頁。",
            "note": "翻頁前，我等了一下，讓旁邊的人看完。",
        },
        "mila": {
            "name": "米拉", "code": "M.STEIN", "object": "倒過來的問號",
            "quote": "「妳猜我剛才讀到了什麼？」",
            "memory": "米拉拿手蓋住最後一行，笑得很無辜。\n我說我沒興趣。\n可惜我的脖子伸得有點長。",
            "gesture": "換我蓋住答案，問她猜不猜。",
            "note": "我用手心蓋住答案，等人家忍不住問。",
        },
        "laurent": {
            "name": "洛朗", "code": "T.LAURENT", "object": "錶蓋的圓印",
            "quote": "「如果您不趕時間。」",
            "memory": "洛朗把懷錶翻了個面，等我說完。\n他真的很會替人留時間。\n尤其，當趕時間的人是他的時候。",
            "gesture": "我也把錶面朝下，聽他慢慢說。",
            "note": "有人來問路。我把懷錶翻了個面。",
        },
        "gideon": {
            "name": "基甸", "code": "G.VOSS", "object": "測壓針的刮痕",
            "quote": "「妳數過，還是妳信它？」",
            "memory": "基甸用針尖敲了敲清單。\n我很想說他這人真討厭。\n可惡，鉚釘真的少了一顆。",
            "gesture": "遮住合計欄，自己再數一遍。",
            "note": "清單寫著十二。我把那一欄摺起來重數。",
        },
        "aurelia": {
            "name": "奧蕾莉亞", "code": "A.WEBER", "object": "半枚透鏡印",
            "quote": "「妳按住這一頭。我們一起看。」",
            "memory": "她把圖紙推到桌子正中間。\n我挨了過去。\n她把圖紙收回去了一點點。",
            "gesture": "再挨近一點，和她共用一枚透鏡。",
            "note": "我只攤開一本筆記，卻拉了兩把椅子。",
        },
    }

    def iwt_revisit(traces, key):
        # 同一張卡只留一份，最近主動模仿的習慣排在最後。
        return iwt_learn(tuple(t for t in traces if t != key), key)

    def iwt_night_line(traces):
        # 這一幕明確指定口氣。其他場次仍用 iwt_stay_line 的中性預設。
        return iwt_stay_line(traces, traces[-1] if traces else "nora")

screen iwt_trial_header(title, code):
    use iwt_panel(title, code)
    use iwt_storage_keys
    if iwt_traces:
        add IwtTraceFrame(iwt_traces)
    text "獨立試段    /    舊翼索引" style "iwt_note" pos (66, 662)
    textbutton "本局線索" style "iwt_small" pos (661,652) action ShowMenu("iwt_notebook")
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

# 卡片背面是試演中的回想。讀到一句話不會立刻染色。
screen iwt_card_index():
    use iwt_trial_header("深夜    /    借閱卡背面", "W-17    /    VERSO")
    use iwt_trace_window
    text "借閱卡背面" size 39 pos (85, 107)
    text "有些痕跡，倒過來才認得出來。" size 22 pos (86, 178) color "#b9c5c6"
    vbox:
        pos (85, 233)
        spacing 9
        for key, card in iwt_cards.items():
            button:
                id ("card_" + key)
                style "iwt_option"
                xsize 553
                action Return(key)
                fixed:
                    xysize (517, 52)
                    text card["object"] style "iwt_option_text" xpos 1
                    text card["name"] style "iwt_option_text" xalign 1.0
    textbutton "放回借閱卡" style "iwt_small" pos (85, 557) action Return("back")

screen iwt_memory(key):
    $ card = iwt_cards[key]
    use iwt_trial_header("借閱卡背面    /    " + card["name"], card["code"])
    use iwt_trace_window
    text card["object"] size 36 pos (85, 124)
    add Solid("#465053") pos (86, 200) xysize (555, 1)
    text card["quote"] size 29 pos (75, 232)
    text card["memory"] size 24 line_spacing 10 pos (85, 305) xmaximum 580
    textbutton card["gesture"] id "imitate" style "iwt_option" xsize 553 pos (85, 466) action Return("imitate")
    textbutton "把卡片翻回正面。" id "put_back" style "iwt_option" xsize 553 pos (85, 534) action Return("pass")

screen iwt_night():
    use iwt_auto_point("night")
    use iwt_trial_header("深夜    /    舊翼", "E.WEISS    /    01")
    use iwt_trace_window
    text "W-17    /    兩版圖紙" style "iwt_note" pos (86, 145)
    text "奧蕾莉亞把透鏡推過來。" size 30 pos (85, 225)
    text "我替她壓住捲起的紙角。" size 30 pos (85, 281)
    vbox:
        pos (86, 391)
        spacing 12
        textbutton iwt_night_line(iwt_traces) id "stay" style "iwt_option" xsize 553 action Return("stay")
        textbutton "先把圖紙收起來。" style "iwt_option" xsize 553 action Return("leave")
    textbutton "翻看借閱卡" style "iwt_small" pos (86, 544) action Return("cards")

screen iwt_trial_end(finished):
    use iwt_trial_header("遊戲結束", "END    /    W-17")
    use iwt_trace_window
    textbutton "翌晨    /    翻開筆記" style "iwt_option" pos (91, 416) action Return("notes")
    text "W-17" size 48 pos (90, 192)
    text ("舊圖上，多了一扇窗。" if finished else "兩張圖紙仍夾在一起。") pos (91, 312) size 29
    hbox:
        pos (91, 485)
        spacing 14
        textbutton "回主選單" style "iwt_option" action Return()
        textbutton "遊戲紀錄" style "iwt_small" action Show("iwt_timing")

screen iwt_timing():
    modal True
    zorder 120
    add Solid("#06090bf5")
    use iwt_panel("本次遊戲紀錄", "LOCAL    /    09")
    $ waited = iwt_day_waited if iwt_day_waited is not None else "vera" in iwt_traces
    text ("白天留下" if waited else "先去機房") pos (87, 124) size 34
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

screen iwt_morning():
    use iwt_trial_header("翌晨    /    隨身筆記", "E.WEISS    /    01")
    use iwt_trace_window
    text "早課鐘響以前" size 36 pos (85, 120)
    vbox:
        pos (85, 211)
        spacing 15
        if not iwt_traces:
            text "今天的第一頁，還是白的。" size 24
        for key in iwt_traces:
            text iwt_cards[key]["note"] id ("note_" + key) size 24
    textbutton "回主選單" style "iwt_option" pos (85, 529) action Return()

label iwt_day:
    $ iwt_arrive("day")
    $ save_name = "白天 ／ 借閱索引"
    call screen iwt_desk
    if _return != "stay":
        jump iwt_take_index
    $ save_name = "白天 ／ 維拉"
label iwt_resume_vera:
    call screen iwt_desk(heard=True)
    $ iwt_voice.add_history("adv", "維拉", "再一分鐘就好。")
    $ iwt_traces = iwt_learn(iwt_traces, "vera")
label iwt_take_index:
    $ iwt_clues = iwt_record(iwt_clues, "W-17")
    jump iwt_lookup

label iwt_trace_study:
    $ iwt_begin("demo")
    $ iwt_clues, iwt_traces = iwt_schedule["night"][4], ()
    $ iwt_arrive("night")
    $ iwt_day_waited = False
    scene iwt dark
    jump iwt_recall

label iwt_recall:
    $ save_name = "深夜 ／ 借閱卡背面"
    call screen iwt_card_index
    if _return not in iwt_cards:
        jump iwt_night
    $ iwt_current_card = _return
    $ save_name = "深夜 ／ 回想"
label iwt_resume_memory:
    if iwt_current_card not in iwt_cards:
        jump iwt_recall
    call screen iwt_memory(iwt_current_card)
    if _return == "imitate":
        $ iwt_traces = iwt_revisit(iwt_traces, iwt_current_card)
        $ iwt_voice.add_history("adv", iwt_cards[iwt_current_card]["name"], iwt_cards[iwt_current_card]["quote"])
        $ iwt_voice.add_history("adv", "埃斯特", iwt_cards[iwt_current_card]["gesture"])
    $ iwt_current_card = None
    jump iwt_night

label iwt_night:
    $ iwt_arrive("night")
    if iwt_day_waited is None:
        $ iwt_day_waited = "vera" in iwt_traces
    $ save_name = "深夜 ／ 舊翼"
    call screen iwt_night
    if _return == "cards":
        jump iwt_recall
    if _return != "stay":
        jump iwt_finish
    $ iwt_voice.add_history("adv", "埃斯特", iwt_night_line(iwt_traces))
    $ save_name = "深夜 ／ 圖紙對照"
label iwt_resume_overlay:
    call screen iwt_overlay
    $ iwt_clues = iwt_record(iwt_clues, "window")
label iwt_finish:
    $ iwt_timepoint("遊戲結束")
    $ save_name = "遊戲結束"
label iwt_resume_end:
    call screen iwt_trial_end("window" in iwt_clues)
    if _return == "notes":
        jump iwt_morning
    jump iwt_trial_complete

label iwt_morning:
    $ iwt_phase = "翌晨"
    $ save_name = "翌晨 ／ 隨身筆記"
    call screen iwt_morning
label iwt_trial_complete:
    $ iwt_finish_trial()
    return
