testcase iwt_cue_preview:
    click "獨立試演"
    click "排演台"
    assert screen "iwt_rehearse" timeout 4.0
    click id "anchor_54"
    assert eval (renpy.get_screen_variable("trigger",screen="iwt_rehearse"))
    click "下一頁"
    assert eval (not renpy.get_screen_variable("trigger",screen="iwt_rehearse"))
    screenshot "cues"
    click id "start_cue"
    assert screen "iwt_read" timeout 3.0
    assert eval (iwt_page == 55 and iwt_event == "op04_window" and not _autosave and iwt_mode == "demo")
    assert eval (not renpy.music.is_playing("sound"))
    move pos (591,351)
    advance until eval (iwt_page == 56) timeout 4.0
    assert eval (save_name.startswith("開場 56"))
    run MainMenu(confirm=False, save=False)
    assert screen "main_menu" timeout 3.0
