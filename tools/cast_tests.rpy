testcase iwt_cast_views:
    click "獨立試演"
    click "六人主場與口氣"
    assert screen "iwt_cast" timeout 3.0
    click id "cast_turn"
    pause 0.3
    screenshot "nora"
    click id "cast_2"
    click id "cast_turn"
    assert eval (renpy.get_screen_variable("speaker",screen="iwt_cast")[0] == "mila")
    screenshot "vera"
    click id "cast_3"
    keysym "K_t"
    pause 0.2
    screenshot "mila"
    pause 1.0
    assert eval (not renpy.get_screen_variable("moment",screen="iwt_cast"))
    keysym "K_4"
    click id "cast_turn"
    pause 1.3
    assert eval (renpy.get_screen_variable("seconds",screen="iwt_cast") == 6)
    screenshot "laurent"
    click id "cast_5"
    click id "cast_turn"
    assert eval renpy.get_screen_variable("moment",screen="iwt_cast")
    screenshot "gideon"
    click id "cast_6"
    assert eval (not renpy.get_screen_variable("moment",screen="iwt_cast"))
    click id "cast_turn"
    screenshot "aurelia"
    click id "cast_mode"
    click id "cast_2"
    click id "cast_3"
    click id "cast_2"
    assert eval (renpy.get_screen_variable("traces",screen="iwt_cast") == ("vera","mila"))
    assert eval (renpy.get_screen_variable("voice",screen="iwt_cast") == "vera")
    assert eval (iwt_stay_line(("mila","vera"),"vera") == iwt_stay_line(("vera",)))
    assert eval (iwt_stay_line(("mila","vera")) == iwt_stay_line(()))
    screenshot "traces"
    keysym "K_r"
    assert eval (not renpy.get_screen_variable("traces",screen="iwt_cast"))
    click "回目錄"
    click "返回"
    click "新遊戲"
    assert eval (iwt_page == 1 and iwt_host == 0 and not iwt_traces and not iwt_clues) timeout 4.0
    run MainMenu(confirm=False, save=False)
    assert screen "main_menu" timeout 4.0
