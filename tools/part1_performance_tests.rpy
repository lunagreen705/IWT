# Native entry-point check for actual first-part W-17 pair and both authored A/B routes.
testcase iwt_part1_performance_w17:
    parameter branch = [0, 1]
    assert screen "main_menu" timeout 5.0
    click "系統設定"
    click "即時"
    click "返回"
    click id "p1_main_start"
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (iwt_part1_dos and iwt_part1_frame is None)
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_0"
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_0"
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_0"
    advance until eval (iwt_part1_blueprints == "dual") timeout 100.0
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (iwt_part1_sheet_pair() is not None and iwt_part1_frame == "aurelia_orange")
    screenshot ("part1_w17_dual_" + str(branch))
    advance until screen "iwt_part1_choices" timeout 100.0
    click id ("p1_choice_" + str(branch))
    advance until eval (iwt_part1_effect == "gold_align") timeout 100.0
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (flag_w17_align_correct == (branch == 0) and flag_w17_align_retry == (branch == 1))
    assert eval (iwt_part1_blueprints == "dual")
    screenshot ("part1_w17_align_" + str(branch))
    advance until eval (iwt_part1_blueprints == "highlight") timeout 100.0
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (iwt_part1_sheet_pair() is not None and iwt_part1_effect is None)
    screenshot ("part1_w17_highlight_" + str(branch))
    run MainMenu(confirm=False, save=False)
    assert screen "main_menu" timeout 5.0

# Native DOS 0.10 acceptance: real menu, real authored pages and choice.
# Test settings are session-only; independent save path is assigned by both launchers.
testcase iwt_part1_dos_vfx:
    assert screen "main_menu" timeout 5.0
    click "系統設定"
    click "即時"
    click "返回"
    run Preference("text speed", 14)
    assert eval preferences.text_cps == 14
    run Preference("all mute", "disable")
    run SetField(persistent, "iwt_geometry", True)
    run SetField(persistent, "iwt_reduced", False)
    run SetField(persistent, "iwt_part1_large", False)
    click id "p1_main_start"
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (iwt_part1_opening_page == 1 and iwt_part1_text_fx_kind is None and iwt_part1_dos)
    assert eval (renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("> 國立高等工業預科學院"))
    assert eval renpy.get_widget("iwt_part1_say", "what").slow timeout 2.0
    click pos (600, 395)
    assert eval (iwt_part1_opening_page == 1 and not renpy.get_widget("iwt_part1_say", "what").slow) timeout 3.0
    keysym "K_m"
    assert eval (iwt_part1_opening_page == 1 and all(preferences.get_mute(m) for m in ("music", "sfx", "iwt_amb"))) timeout 3.0
    keysym "K_m"
    assert eval (iwt_part1_opening_page == 1 and not any(preferences.get_mute(m) for m in ("music", "sfx", "iwt_amb"))) timeout 3.0
    pause 0.8
    screenshot "part1_dos_terminal"
    keysym "K_ESCAPE"
    assert screen "iwt_pause" timeout 5.0
    click "操作說明"
    assert screen "iwt_help" timeout 5.0
    pause 0.4
    screenshot "part1_dos_help"
    assert eval (("Space / 點擊", "逐字顯示中先補完，再點擊續讀。") in renpy.get_screen_variable("shortcuts", screen="iwt_help"))
    assert eval (("A/B / 1/2", "選擇時，A、B 或 1、2 均可作答；不會自動代選。") in renpy.get_screen_variable("shortcuts", screen="iwt_help"))
    click "返回"
    assert screen "iwt_part1_say" timeout 5.0
    assert eval iwt_part1_opening_page == 1
    move pos (600, 395)
    advance until eval (iwt_part1_opening_page == 2) timeout 20.0
    assert eval (renpy.get_screen_variable("what", screen="iwt_part1_say") == "游標在螢幕上跳舞著。")
    assert eval any(h.what == "> 國立高等工業預科學院｜中央教務終端 04-B\n> 項目：寄宿生學期分流志願填報\n> 請依標準清單輸入您的預計去向：_" for h in _history_list)
    run Preference("text speed", 0)
    move pos (600, 395)
    advance until eval (iwt_part1_opening_page == 8) timeout 20.0
    assert eval (renpy.get_screen_variable("what", screen="iwt_part1_say") == "> 錯誤代碼 09：輸入內容超出適宜範圍。" and iwt_part1_text_fx_kind is None)
    move pos (600, 395)
    advance until eval (iwt_part1_opening_page == 27) timeout 40.0
    run Preference("text speed", 14)
    move pos (600, 395)
    advance until eval (iwt_part1_opening_page == 28) timeout 20.0
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (iwt_part1_text_fx_kind == "rise" and iwt_part1_dos_line_color() == "#FFE383" and renpy.filter_text_tags(renpy.get_screen_variable("what", screen="iwt_part1_say"), allow=[]) == "但我卻如此欣喜。")
    assert eval (renpy.get_widget("iwt_part1_say", "p1_fx_rise") is not None)
    assert eval (renpy.get_widget("iwt_part1_say", "what").slow and not iwt_part1_fx_settled) timeout 2.0
    click pos (600, 395)
    assert eval (iwt_part1_opening_page == 28 and iwt_part1_fx_settled and not renpy.get_widget("iwt_part1_say", "what").slow) timeout 3.0
    run Preference("text speed", 0)
    pause 0.4
    screenshot "part1_dos_rise"
    keysym "K_F5"
    assert eval iwt_part1_loadable(iwt_part1_slot("quick")) timeout 5.0
    move pos (600, 395)
    advance until eval (iwt_part1_opening_page == 29) timeout 20.0
    assert eval (iwt_part1_text_fx_kind is None and iwt_part1_dos_line_color() == "#EDF1F3" and renpy.get_widget("iwt_part1_say", "p1_fx_rise") is None)
    click id "p1_rollback"
    assert eval (iwt_part1_opening_page == 28 and iwt_part1_text_fx_kind == "rise") timeout 5.0
    move pos (600, 395)
    advance until eval (iwt_part1_opening_page == 29) timeout 20.0
    keysym "K_F9"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (iwt_part1_opening_page == 28 and iwt_part1_text_fx_kind == "rise")
    move pos (600, 395)
    advance until eval (iwt_part1_opening_page == 47) timeout 40.0
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (iwt_part1_text_fx_kind == "seek" and iwt_part1_dos_line_color() == "#A3E5C1" and renpy.filter_text_tags(renpy.get_screen_variable("what", screen="iwt_part1_say"), allow=[]) == "好奇好奇好奇好奇，為什麼有些人能把自我的世界，從裡面變出多少我從沒見過的風景。")
    assert eval (renpy.get_widget("iwt_part1_say", "p1_fx_seek") is not None)
    pause 2.5
    screenshot "part1_dos_seek"
    run SetField(persistent, "iwt_reduced", True)
    assert eval (renpy.get_widget("iwt_part1_say", "p1_fx_seek") is None and iwt_part1_text_fx_kind == "seek" and iwt_part1_dos_line_color() == "#A3E5C1") timeout 5.0
    click id "p1_size"
    assert eval persistent.iwt_part1_large timeout 5.0
    pause 0.4
    screenshot "part1_dos_seek_reduced"
    click id "p1_size"
    run SetField(persistent, "iwt_reduced", False)
    run SetField(persistent, "iwt_geometry", False)
    assert eval (renpy.get_widget("iwt_part1_say", "p1_fx_seek") is None and iwt_part1_text_fx_kind == "seek" and iwt_part1_dos_line_color() == "#A3E5C1") timeout 5.0
    run SetField(persistent, "iwt_geometry", True)
    move pos (600, 395)
    advance until eval (iwt_part1_opening_page == 48) timeout 20.0
    assert eval (iwt_part1_text_fx_kind is None and renpy.get_widget("iwt_part1_say", "p1_fx_seek") is None)
    assert eval any(h.what == "好奇好奇好奇好奇，為什麼有些人能把自我的世界，從裡面變出多少我從沒見過的風景。" for h in _history_list)
    move pos (600, 395)
    advance until eval (iwt_part1_opening_page == 72) timeout 40.0
    assert eval (renpy.get_screen_variable("what", screen="iwt_part1_say") == "那麼今天晚上，會先踩到哪位親愛的地雷呢？")
    # Real non-opening DOS dialogue at normal speed. The first click reveals
    # the same line, the second advances; reduced-motion mode immediately
    # reveals the following ordinary line, never suppressing the prose.
    run Preference("text speed", 14)
    move pos (600, 395)
    advance until eval (iwt_part1_opening_page == 0 and renpy.get_screen("iwt_part1_say") is not None and "晚安，裡面的未知生物" in renpy.get_screen_variable("what", screen="iwt_part1_say")) timeout 60.0
    assert eval (renpy.get_screen_variable("who", screen="iwt_part1_say") == "埃斯特" and iwt_part1_dos_line_color() == "#EDF1F3")
    assert eval (renpy.get_widget("iwt_part1_say", "p1_dos_portrait") is not None and iwt_part1_speaker_code("埃斯特") == "01 / E.WEISS")
    assert eval renpy.get_widget("iwt_part1_say", "what").slow timeout 2.0
    click pos (600, 450)
    assert eval ("晚安，裡面的未知生物" in renpy.get_screen_variable("what", screen="iwt_part1_say") and not renpy.get_widget("iwt_part1_say", "what").slow) timeout 3.0
    pause 0.3
    screenshot "part1_dos_ordinary_dialogue"
    click pos (600, 450)
    assert eval renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("這顯然是一個糟糕的開場白") timeout 8.0
    run SetField(persistent, "iwt_reduced", True)
    move pos (600, 395)
    advance until eval (renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("風衣外袋裡的銅質膠囊率先叛逃")) timeout 20.0
    assert eval (not renpy.get_widget("iwt_part1_say", "what").slow and not iwt_part1_text_fx_kind)
    run SetField(persistent, "iwt_reduced", False)
    run Preference("text speed", 0)
    move pos (600, 395)
    advance until eval (iwt_part1_text_fx_kind == "amber") timeout 75.0
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (iwt_part1_opening_page == 0 and iwt_part1_dos_line_color() == "#FFC078" and renpy.get_screen_variable("who", screen="iwt_part1_say") == "奧蕾莉亞")
    assert eval ("違禁紅茶" in renpy.get_screen_variable("what", screen="iwt_part1_say") and renpy.get_widget("iwt_part1_say", "p1_dos_amber_border") is not None)
    pause 1.5
    screenshot "part1_dos_amber"
    advance until screen "iwt_part1_choices" timeout 20.0
    assert eval (iwt_part1_text_fx_kind is None and iwt_part1_dos_line_color() == "#EDF1F3" and not flag_ch01_tea_bold and not flag_ch01_hair_tease)
    pause 0.4
    screenshot "part1_dos_reset"
    keysym "K_m"
    assert eval (all(preferences.get_mute(m) for m in ("music", "sfx", "iwt_amb")) and not flag_ch01_tea_bold and not flag_ch01_hair_tease) timeout 3.0
    keysym "K_m"
    keysym "K_a"
    assert eval (flag_ch01_tea_bold and not flag_ch01_hair_tease and not preferences.afm_enable) timeout 5.0
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 30.0
    assert eval (iwt_part1_text_fx_kind is None and not flag_ch01_toast_w17 and not flag_ch01_doubt_w17 and not preferences.skip_unseen)
    keysym "K_b"
    assert eval (flag_ch01_doubt_w17 and not flag_ch01_toast_w17) timeout 5.0
    run SetField(persistent, "iwt_reduced", False)
    run SetField(persistent, "iwt_part1_large", False)
    run MainMenu(confirm=False, save=False)
    assert screen "main_menu" timeout 5.0
