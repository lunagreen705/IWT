# 在獨立存檔目錄中驗讀取、紀錄及操作。勿拷至發行目錄。
# 快轉須在其他閱讀測試留下已讀紀錄之前執行。
testcase iwt_pacing:
    click "新遊戲"
    assert eval (iwt_page == 1) timeout 4.0
    run Preference("auto-forward time", 2)
    keysym "K_a"
    assert eval preferences.afm_enable timeout 2.0
    assert eval (iwt_page == 2) timeout 8.0
    keysym "K_a"
    run Preference("auto-forward time", 14)
    assert eval (not preferences.afm_enable)
    move pos (582, 395)
    advance until eval (iwt_page == 5) timeout 8.0
    keysym "K_F5"
    assert eval (FileJson(1, "iwt_page", page="quick") == 5) timeout 3.0
    advance until eval (iwt_page == 10) timeout 12.0
    keysym "K_F9"
    click "確認"
    assert eval (iwt_page == 5) timeout 3.0
    pause 0.3
    click "快轉"
    assert eval (iwt_page >= 10) timeout 6.0
    pause 1.0
    assert eval (iwt_page in (10, 11) and not renpy.is_skipping())
    run MainMenu(confirm=False, save=False)
    assert screen "main_menu" timeout 4.0

testcase iwt_reader:
    click "新遊戲"
    assert eval (iwt_page == 1 and _autosave) timeout 4.0
    assert eval (not preferences.skip_unseen and not preferences.afm_enable)
    pause 0.3
    click id "reader_auto"
    assert eval preferences.afm_enable timeout 2.0
    pause 0.3
    click id "reader_auto"
    assert eval (not preferences.afm_enable)
    move pos (582, 395)
    advance until eval (iwt_page == 4) timeout 10.0
    click id "reader_log"
    assert screen "history" timeout 3.0
    assert eval (len(_history_list) >= 3)
    screenshot "history"
    click "返回"
    pause 0.3
    click "隱藏"
    assert eval _windows_hidden timeout 3.0
    keysym "K_h"
    assert screen "iwt_read" timeout 3.0
    assert eval (iwt_page == 4 and not _windows_hidden)
    keysym "K_F5"
    assert eval FileLoadable(1, page="quick") timeout 4.0
    assert eval (FileJson(1, "iwt_page", page="quick") == 4)
    move pos (582, 395)
    advance until eval (iwt_page == 8) timeout 10.0
    keysym "K_F9"
    assert screen "confirm" timeout 2.0
    click "確認"
    assert eval (iwt_page == 4) timeout 4.0
    assert screen "iwt_read" timeout 3.0
    click "選單"
    click "讀取進度"
    click "快速"
    pause 0.3
    screenshot "quick"
    click id "delete_1"
    assert screen "confirm" timeout 2.0
    click "取消"
    assert eval FileLoadable(1, page="quick")
    click id "delete_1"
    click "確認"
    assert eval (not FileLoadable(1, page="quick")) timeout 3.0
    click "返回"
    run MainMenu(confirm=False, save=False)
    assert screen "main_menu" timeout 4.0

testcase iwt_archive:
    click "新遊戲"
    move pos (582, 395)
    advance until eval (iwt_page == 20) timeout 25.0
    pause 0.7
    assert eval FileLoadable(1, page="auto") timeout 5.0
    click "選單"
    click "讀取進度"
    pause 0.3
    click "自動"
    pause 0.3
    screenshot "auto"
    click id "slot_1"
    click "確認"
    assert screen "iwt_read" timeout 4.0
    assert eval (iwt_page == 20 and iwt_event == "op02_room")
    run MainMenu(confirm=False, save=False)
    click "獨立試演"
    click "圖紙對照"
    assert screen "iwt_desk" timeout 3.0
    assert eval (not _autosave and iwt_mode == "demo")
    click "等一下"
    click "抄下圖號"
    click "帶入圖號"
    click "檢索"
    click "調出兩版圖紙"
    click "再一分鐘"
    click "疊圖"
    click id "pane_5"
    click "試玩紀錄"
    assert screen "iwt_timing" timeout 3.0
    assert eval (tuple(dict(iwt_times)) == ("成功查圖", "試玩結束") and "window" in iwt_clues)
    screenshot "timing"
    click "返回"
    click "回主選單"
    assert screen "main_menu" timeout 3.0
