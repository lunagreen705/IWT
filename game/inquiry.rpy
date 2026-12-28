# 三區取自 world-and-cast。排程只含 W-17 已有節點，不推論角色行蹤。
init python:
    iwt_places = (
        ("上位核心區", ("教務大廳", "沙龍", "光學製圖室")),
        ("邊緣舊校區", ("舊書庫", "檔案室", "閣樓")),
        ("地下維運層", ("鍋爐房", "氣送管中轉間", "校準室")),
    )
    iwt_schedule = {
        "day": ("白天", "舊書庫", "借閱索引", "iwt_day", ()),
        "lookup": ("黃昏", "中央教務終端", "圖紙檢索", "iwt_lookup", ("W-17",)),
        "night": ("深夜", "舊翼", "圖紙對照", "iwt_night", ("W-17","revisions")),
    }
    iwt_evidence = {
        "W-17": ("借閱索引", "W-17    舊翼西側立面圖"),
        "revisions": ("調閱紀錄", "同一圖號有原圖和修訂圖。"),
        "window": ("疊圖結果", "舊圖上，多了一扇窗。"),
    }
    iwt_search_index = {"W-17": ("W17", "W-17", "舊翼西側立面圖", "西側立面圖")}

    def iwt_record(items, evidence):
        if evidence not in iwt_evidence:
            raise ValueError("未知線索 " + evidence)
        return items if evidence in items else items + (evidence,)

    def iwt_arrive(node):
        phase, site, _, _, needed = iwt_schedule[node]
        if not all(k in iwt_clues for k in needed):
            raise ValueError("未達節點條件 " + node)
        store.iwt_phase, store.iwt_location = phase, site

    def iwt_lookup_ids(query, known):
        import unicodedata
        key = "".join(unicodedata.normalize("NFKC", query).upper().split())
        return tuple(k for k, aliases in iwt_search_index.items() if k in known and key in aliases)

    def iwt_route_actions(node, heard):
        return [SetVariable("iwt_route_seed", (node, heard)), Start("iwt_inquiry_study")]

default iwt_route_seed = ("day", False)

label iwt_inquiry_study:
    $ iwt_begin("demo")
    $ iwt_clues = iwt_schedule[iwt_route_seed[0]][4]
    $ iwt_traces = ("vera",) if iwt_route_seed[1] and iwt_route_seed[0] != "day" else ()
    scene iwt dark
    jump expression iwt_schedule[iwt_route_seed[0]][3]

screen iwt_dispatch():
    tag menu
    default area = 1
    default node = "day"
    default heard = False
    $ shift, site, topic, target, needed = iwt_schedule[node]
    use iwt_panel("學院與時段", "ROUTE    /    W-17")
    text "學院三區" size 32 pos (83,112)
    text "時段試演" size 32 pos (672,112)
    add Solid("#3b4850") pos (630,116) xysize (1,456)
    vbox:
        pos (83,189)
        spacing 14
        for i, (district, places) in enumerate(iwt_places):
            textbutton district style "iwt_option" id ("district_%d" % i) action SetScreenVariable("area",i)
    text "　／　".join(iwt_places[area][1]) pos (85,423) size 22 xmaximum 518
    text "地點供查閱。未編寫的事件不開放進入。" pos (85,522) style "iwt_note"
    hbox:
        pos (672,191)
        spacing 10
        for key, entry in iwt_schedule.items():
            textbutton entry[0] style "iwt_small" xsize 163 id ("shift_" + key) action SetScreenVariable("node", key)
    text (site + "    /    " + topic) pos (673,283) size 25
    if node != "day":
        text "白天的選擇" style "iwt_note" pos (675,357)
        hbox:
            pos (672,395)
            spacing 10
            textbutton "先去機房" style "iwt_small" action SetScreenVariable("heard", False)
            textbutton "留下聽維拉說" style "iwt_small" action SetScreenVariable("heard", True)
    textbutton "進入這個時段" style "iwt_option" id "trial_launch" pos (672,510) action iwt_route_actions(node, heard)
    key "game_menu" action ShowMenu("iwt_studies")
    text "獨立試演    /    不會寫入主線存檔" style "iwt_note" pos (81,662)
    textbutton "回目錄" style "iwt_small" pos (1041,652) action ShowMenu("iwt_studies")

screen iwt_notebook():
    tag menu
    use iwt_panel("本局線索", "INDEX    /    " + iwt_phase)
    text "調閱紀錄" size 34 pos (90,126)
    if not iwt_clues:
        text "還沒有抄下索引。" pos (90,257) color "#aeb9bb"
    vbox:
        pos (90,229)
        spacing 19
        for key in iwt_clues:
            if key in iwt_evidence:
                add Solid("#405053") xysize (1090,1)
                hbox:
                    spacing 30
                    text iwt_evidence[key][0] color "#a2c4c9" xsize 215 size 23
                    text iwt_evidence[key][1] size 26 xmaximum 800
    text "只顯示這一局查到的資料。回退時會一併還原。" style "iwt_note" pos (91,550)
    use iwt_back
