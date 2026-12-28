# Run in a second process with the three saves from engine_tests.rpy.
testcase iwt_reopen:
    click "讀取進度"
    assert eval (FileLoadable(1, page=1) and FileLoadable(2, page=1)) timeout 3.0
    click id "slot_1"
    assert screen "iwt_read" timeout 3.0
    assert eval (iwt_event == "op01_error09" and save_name == "開場 08 ／ 04-B")
    click "選單"
    click "讀取進度"
    click id "slot_2"
    click "確認"
    assert screen "iwt_night" timeout 3.0
    assert eval (iwt_phase == "深夜" and iwt_clues == ("W-17", "revisions") and not iwt_traces)
    click "收起來"
    click "回主選單"
    assert screen "main_menu" timeout 4.0
    click "讀取進度"
    click id "slot_3"
    assert screen "iwt_night" timeout 3.0
    assert eval (iwt_traces == ("vera","mila","laurent","gideon","aurelia"))
    assert text "我們一起看完吧" timeout 3.0
    click "收起來"
    click "翻開筆記"
    assert screen "iwt_morning" timeout 3.0
    assert eval (len(iwt_traces) == 5 and "window" not in iwt_clues)
    click "回主選單"
    assert screen "main_menu" timeout 4.0
