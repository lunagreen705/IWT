# 由 tools/test_engine.py 複製到暫存專案。使用空白存檔目錄。
testcase iwt_navigation:
    assert screen "main_menu" timeout 3.0
    screenshot "title"
    click "離開遊戲"
    assert screen "confirm" timeout 3.0
    click "取消"
    click "讀取進度"
    pause 0.1
    screenshot "empty"
    assert screen "load" and eval (not FileLoadable(1, page=1)) timeout 3.0
    click "返回"
    click "系統設定"
    screenshot "prefs"
    click "即時"
    click "純字色"
    click "開"
    assert eval (preferences.text_cps == 0 and persistent.iwt_reduced and not persistent.iwt_geometry) timeout 3.0
    click "返回"
    click "新遊戲"
    assert screen "iwt_read" timeout 3.0
    assert eval (not iwt_traces and not iwt_clues and iwt_event == "op01_terminal") timeout 3.0
    screenshot "terminal"
    advance until eval (iwt_event == "op01_error09") timeout 15.0
    assert eval (save_name == "開場 08 ／ 04-B")
    screenshot "error"
    click "存檔"
    click id "slot_1"
    assert eval FileLoadable(1, page=1) timeout 3.0
    screenshot "slots"
    click id "slot_1"
    assert screen "confirm" timeout 3.0
    click "取消"
    assert screen "save" timeout 3.0
    click "返回"
    assert not screen "save" timeout 3.0
    move pos (582, 395)
    advance until eval (iwt_event == "op02_room") timeout 15.0
    keysym "game_menu"
    assert screen "iwt_pause" timeout 3.0
    click "系統設定"
    click "標準"
    click "點線面"
    click "關"
    click "返回"
    click "選單"
    click "讀取進度"
    pause 0.3
    click id "slot_1"
    click "確認"
    assert screen "iwt_read" timeout 3.0
    assert eval (iwt_event == "op01_error09" and preferences.text_cps == 14 and persistent.iwt_geometry and not persistent.iwt_reduced) timeout 3.0
    click "選單"
    click "回主選單"
    click "取消"
    click "回主選單"
    click "確認"
    assert screen "main_menu" timeout 3.0

testcase iwt_green:
    click "獨立試演"
    click "圖紙對照"
    assert screen "iwt_desk" timeout 3.0
    screenshot "desk"
    click "等一下"
    click "抄下圖號"
    assert screen "iwt_search" timeout 3.0
    assert eval (iwt_traces == ("vera",) and iwt_clues == ("W-17",))
    click "檢索"
    assert eval (iwt_problem == "請輸入圖號。") timeout 3.0
    assert screen "iwt_search" timeout 3.0
    type "bad" id "query"
    assert eval (renpy.get_screen_variable("query", screen="iwt_search") == "bad") timeout 3.0
    keysym "K_RETURN" id "query"
    assert eval iwt_problem.startswith("查無") timeout 3.0
    click "帶入圖號"
    pause 0.2
    screenshot "search"
    click "檢索"
    click "調出兩版圖紙"
    assert screen "iwt_night" timeout 3.0
    screenshot "trace"
    click "再一分鐘"
    click "修訂圖"
    click "疊圖"
    click id "pane_2"
    assert screen "iwt_overlay"
    screenshot "overlay"
    click id "pane_5"
    assert screen "iwt_trial_end" timeout 3.0
    assert eval ("window" in iwt_clues)
    click "回主選單"
    assert screen "main_menu" timeout 3.0
    click "新遊戲"
    assert screen "iwt_read" timeout 3.0
    assert eval (not iwt_traces and not iwt_clues)
    run MainMenu(confirm=False, save=False)
    assert screen "main_menu" timeout 3.0

testcase iwt_sisters:
    click "獨立試演"
    screenshot "studies"
    click "維拉"
    click "姊妹同場"
    assert screen "lamp_say" timeout 3.0
    assert eval (iwt_host == 2 and lamp_step == 1)
    advance until eval (lamp_step == 7) timeout 10.0
    pause 2.8
    screenshot "sisters"
    advance until screen "main_menu" timeout 8.0
    click "獨立試演"
    click "米拉"
    click "姊妹同場"
    assert screen "lamp_say" timeout 3.0
    assert eval (iwt_host == 3)
    advance until screen "main_menu" timeout 10.0
    click "獨立試演"
    click "八種表情"
    click "疑惑"
    click "沉思"
    click "重設"
    click "回目錄"
    assert screen "main_menu" timeout 3.0

testcase iwt_opening:
    click "新遊戲"
    advance until eval (iwt_motif == "rise") timeout 22.0
    pause 2.8
    screenshot "rise"
    advance until eval (iwt_motif == "seek") timeout 18.0
    pause 5.5
    screenshot "seek"
    advance until eval (iwt_event == "op04_window") timeout 18.0
    pause 1.5
    screenshot "window"
    advance until screen "iwt_chapter_one" timeout 18.0
    click "進入試玩"
    click "等一下"
    click "抄下圖號"
    assert screen "iwt_search" timeout 4.0
    keysym "rollback"
    assert screen "iwt_desk" timeout 3.0
    assert eval (not iwt_clues and not iwt_traces)
    keysym "rollback"
    assert screen "iwt_desk" timeout 3.0
    click "先去機房"
    assert screen "iwt_search" timeout 3.0
    assert eval (not iwt_traces and iwt_clues == ("W-17",)) timeout 3.0
    # Wait for the actual checkpoint before sending keys into the restored field.
    assert eval (iwt_last_auto == "search") timeout 5.0
    type "w17" id "query"
    assert eval (renpy.get_screen_variable("query", screen="iwt_search") == "w17") timeout 3.0
    keysym "K_RETURN" id "query"
    assert screen "iwt_sheet_result" timeout 3.0
    click "調出兩版圖紙"
    assert screen "iwt_night" timeout 3.0
    assert eval (not iwt_traces and iwt_phase == "深夜")
    click "選單"
    click "儲存進度"
    click id "slot_2"
    assert eval FileLoadable(2, page=1) timeout 3.0
    click "返回"
    click "收起來"
    click "翻開筆記"
    assert screen "iwt_morning" timeout 3.0
    assert eval (not iwt_traces and "window" not in iwt_clues)
    click "回主選單"
    click "讀取進度"
    click id "slot_2"
    assert screen "iwt_night" timeout 3.0
    assert eval (not iwt_traces and iwt_clues == ("W-17", "revisions") and iwt_phase == "深夜")
    click "等一下"
    click "疊圖"
    click id "pane_5"
    click "回主選單"
    assert screen "main_menu" timeout 5.0

testcase iwt_original:
    click "獨立試演"
    click "原版"
    click "姊妹同場"
    assert screen "lamp_say" timeout 3.0
    assert eval (iwt_host == 0)
    advance until screen "main_menu" timeout 10.0
    click "獨立試演"
    click "開場獨白"
    assert screen "iwt_read" timeout 3.0
    assert eval (iwt_mode == "demo")
    click "選單"
    assert screen "iwt_pause" timeout 3.0
    click "回主選單"
    assert screen "main_menu" timeout 5.0

# One natural route per person, including the alternate way to hear Vera.
testcase iwt_single_trace:
    parameter person = ["vera", "mila", "laurent", "gideon", "aurelia"]
    click "獨立試演"
    click "借閱卡背面"
    assert screen "iwt_card_index" timeout 3.0
    assert eval (not iwt_traces and iwt_mode == "demo")
    click id ("card_" + person)
    assert screen "iwt_memory" timeout 3.0
    assert eval (iwt_current_card == person and not iwt_traces)
    click id "imitate"
    assert screen "iwt_night" timeout 3.0
    assert eval (iwt_traces == (person,))
    assert text (iwt_stay_lines[person])
    screenshot ("night_" + person)
    click id "stay"
    assert screen "iwt_overlay" timeout 3.0
    click "疊圖"
    click id "pane_5"
    click "翻開筆記"
    assert screen "iwt_morning" timeout 3.0
    assert eval (renpy.get_displayable("iwt_morning", "note_" + person).get_all_text() == iwt_cards[person]["note"])
    click "回主選單"
    assert screen "main_menu" timeout 4.0

testcase iwt_layers:
    click "新遊戲"
    advance until screen "iwt_chapter_one" timeout 48.0
    click "進入試玩"
    click "等一下"
    click "抄下圖號"
    click "帶入圖號"
    click "檢索"
    click "調出兩版圖紙"
    assert text "再一分鐘就好" timeout 3.0
    assert eval (iwt_last_auto == "night") timeout 5.0
    click "翻看借閱卡"
    click "放回借閱卡"
    assert screen "iwt_night" timeout 3.0
    assert eval (iwt_traces == ("vera",))
    click "翻看借閱卡"
    click id "card_mila"
    assert eval (iwt_current_card == "mila") timeout 3.0
    click id "put_back"
    assert screen "iwt_night" timeout 3.0
    assert eval (iwt_traces == ("vera",))
    click "翻看借閱卡"
    click id "card_mila"
    click id "imitate"
    assert text "你也想知道下一頁" timeout 3.0
    assert eval (iwt_traces == ("vera","mila"))
    keysym "rollback"
    assert screen "iwt_memory" timeout 3.0
    assert eval (iwt_traces == ("vera",) and iwt_current_card == "mila")
    click id "imitate"
    click "翻看借閱卡"
    click id "card_laurent"
    click id "imitate"
    assert text "請容我再查一筆" timeout 3.0
    click "翻看借閱卡"
    click id "card_gideon"
    click id "imitate"
    assert text "數字對不上" timeout 3.0
    click "翻看借閱卡"
    screenshot "cards"
    click id "card_aurelia"
    screenshot "recall"
    click id "imitate"
    assert text "我們一起看完吧" timeout 3.0
    assert eval (iwt_traces == ("vera","mila","laurent","gideon","aurelia"))
    screenshot "five"
    click "選單"
    click "儲存進度"
    click id "slot_3"
    assert eval FileLoadable(3, page=1) timeout 3.0
    pause 0.25
    click "返回"
    click "翻看借閱卡"
    click id "card_mila"
    click id "imitate"
    assert text "你也想知道下一頁" timeout 3.0
    assert eval (iwt_traces == ("vera","laurent","gideon","aurelia","mila"))
    screenshot "five_mila"
    keysym "rollback"
    assert screen "iwt_memory" timeout 3.0
    assert eval (iwt_traces == ("vera","mila","laurent","gideon","aurelia"))
    click id "put_back"
    assert text "我們一起看完吧" timeout 3.0
    click id "stay"
    click "疊圖"
    screenshot "five_overlay"
    click id "pane_5"
    assert eval ("window" in iwt_clues) timeout 3.0
    click "翻開筆記"
    assert screen "iwt_morning" timeout 3.0
    assert eval (iwt_phase == "翌晨" and len(iwt_traces) == 5)
    assert eval (all(renpy.get_displayable("iwt_morning","note_" + k).get_all_text() == iwt_cards[k]["note"] for k in iwt_traces))
    screenshot "notebook"
    click "回主選單"
    click "新遊戲"
    assert screen "iwt_read" timeout 3.0
    assert eval (not iwt_traces and not iwt_clues and iwt_current_card is None)
    run MainMenu(confirm=False, save=False)
    assert screen "main_menu" timeout 3.0
