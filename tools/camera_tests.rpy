# 僅在有審圖素材的暫存專案執行。
testcase iwt_camera:
    click "獨立試演"
    click "八鏡試看"
    assert screen "iwt_read" timeout 4.0
    assert eval (iwt_preview and not _autosave and iwt_mode == "demo")
    advance until eval (iwt_page == 20) timeout 26.0
    pause 0.7
    screenshot "room"
    advance until eval (iwt_page == 21) timeout 5.0
    assert eval (iwt_event == "op02_room")
    advance until eval (iwt_page == 22) timeout 5.0
    assert eval (iwt_event == "op02_room")
    advance until eval (iwt_page == 38) timeout 22.0
    pause 0.6
    screenshot "gallery"
    advance until eval (iwt_page == 54) timeout 22.0
    assert eval (iwt_event == "op04_window")
    pause 0.8
    screenshot "arch"
    advance until eval (iwt_page == 55) timeout 5.0
    assert eval (iwt_event == "op04_window")
    pause 1.0
    screenshot "clear"
    keysym "rollback"
    assert eval (iwt_page == 54) timeout 3.0
    advance until eval (iwt_page == 68) timeout 25.0
    assert eval (iwt_event == "op05_return")
    advance until eval (iwt_page == 70) timeout 6.0
    assert eval (iwt_event == "op05_return")
    pause 0.7
    screenshot "threshold"
    advance until screen "iwt_chapter_one" timeout 8.0
    click "回主選單"
    assert screen "main_menu" timeout 4.0

testcase iwt_cut_preview:
    click "獨立試演"
    click "排演台"
    click id "anchor_54"
    click "試鏡底圖"
    assert eval (renpy.get_screen_variable("live",screen="iwt_rehearse") == (iwt_studies_art.get("bg_arch") or iwt_catalog["bg_arch"]))
    click "下一頁"
    assert eval (renpy.get_screen_variable("live",screen="iwt_rehearse") == iwt_studies_art["cg_clear_window"])
    screenshot "cue_art"
    click "回目錄"
    click "返回"
    assert screen "main_menu" timeout 3.0
    assert eval (not persistent.iwt_seen)
