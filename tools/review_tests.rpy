# Runs after iwt_opening has completed a main trial ending and made the saves.
testcase iwt_review:
    click "回顧"
    assert screen "iwt_memories" timeout 3.0
    assert eval ({"opening","window_card","trial","end_closed","end_window"}.issubset(persistent.iwt_seen))
    assert eval (all(key in iwt_catalog and renpy.loadable(iwt_catalog[key]) for key in iwt_collection("cg_") + iwt_collection("bgm_")))
    click id "review_art"
    pause 0.2
    screenshot "book"
    click id "review_music"
    assert eval (not renpy.music.is_playing("music"))
    click id "review_results"
    screenshot "results"
    click id "review_story"
    click id "replay_trial"
    assert screen "iwt_desk" timeout 4.0
    assert eval (not _autosave and iwt_mode == "demo" and not iwt_traces)
    click "先去機房"
    click "帶入圖號"
    click "檢索"
    click "調出兩版圖紙"
    click "收起來"
    click "回主選單"
    click "回顧"
    click id "replay_open"
    assert eval (iwt_page == 1 and not _autosave and iwt_mode == "demo") timeout 4.0
    run MainMenu(confirm=False, save=False)
    assert screen "main_menu" timeout 4.0
