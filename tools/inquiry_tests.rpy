testcase iwt_dossier:
    click "獨立試演"
    click "學院與時段"
    assert screen "iwt_dispatch" timeout 3.0
    click id "district_2"
    assert eval (renpy.get_screen_variable("area",screen="iwt_dispatch") == 2)
    click id "shift_lookup"
    click "留下聽維拉說"
    screenshot "routes"
    click id "trial_launch"
    assert screen "iwt_search" timeout 4.0
    assert eval (not _autosave and iwt_mode == "demo" and iwt_traces == ("vera",) and iwt_clues == ("W-17",))
    assert eval (not iwt_lookup_ids("W-17", ()) and iwt_lookup_ids(" ｗ－１７ ",iwt_clues) == ("W-17",))
    click "帶入圖名"
    click "本局線索"
    assert screen "iwt_notebook" timeout 3.0
    click "返回"
    assert eval (renpy.get_screen_variable("query",screen="iwt_search") == "舊翼西側立面圖")
    click "檢索"
    click "調出兩版圖紙"
    assert eval (iwt_location == "舊翼" and iwt_phase == "深夜" and iwt_clues == ("W-17","revisions"))
    click "再一分鐘"
    click "疊圖"
    click id "pane_5"
    click "本局線索"
    assert eval (iwt_clues == ("W-17","revisions","window"))
    screenshot "notebook"
    click "返回"
    click "回主選單"
    click "獨立試演"
    click "學院與時段"
    click id "shift_night"
    click id "trial_launch"
    assert screen "iwt_night" timeout 4.0
    assert eval (not iwt_traces and iwt_clues == ("W-17","revisions"))
    click "收起來"
    click "回主選單"
    assert screen "main_menu" timeout 3.0
