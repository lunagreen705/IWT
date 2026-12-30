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
    advance until eval (iwt_part1_opening_page == 0 and renpy.get_screen("iwt_part1_say") is not None and "晚安，裡面的未知住戶" in renpy.get_screen_variable("what", screen="iwt_part1_say")) timeout 60.0
    assert eval (renpy.get_screen_variable("who", screen="iwt_part1_say") == "埃斯特" and iwt_part1_dos_line_color() == "#EDF1F3")
    assert eval (renpy.get_widget("iwt_part1_say", "p1_dos_portrait") is not None and iwt_part1_speaker_code("埃斯特") == "01 / E.WEISS")
    assert eval renpy.get_widget("iwt_part1_say", "what").slow timeout 2.0
    click pos (600, 450)
    assert eval ("晚安，裡面的未知住戶" in renpy.get_screen_variable("what", screen="iwt_part1_say") and not renpy.get_widget("iwt_part1_say", "what").slow) timeout 3.0
    pause 0.3
    screenshot "part1_dos_ordinary_dialogue"
    click pos (600, 450)
    assert eval renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("這顯然是一個極度糟糕") timeout 8.0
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

# Actual authored entry, never a manually injected scene. Each environmental
# layer and spiritual single-beat is checked on its precise text and scene.
testcase iwt_part1_environment_vfx:
    assert screen "main_menu" timeout 5.0
    click "系統設定"
    click "即時"
    click "返回"
    run SetField(persistent, "iwt_geometry", True)
    run SetField(persistent, "iwt_reduced", False)
    run SetField(persistent, "iwt_part1_large", False)
    click id "p1_main_start"
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (iwt_part1_opening_page == 1 and iwt_part1_effective_stage_fx() == ("off", 0.0) and not iwt_part1_stage_fx_visible(356, opening=True))
    move pos (600, 395)
    advance until eval (iwt_part1_opening_page == 38) timeout 75.0
    assert eval (renpy.get_screen_variable("what", screen="iwt_part1_say") == "話說回來，要在這座規矩森嚴的寄宿學院裡找那樣的人，比想像中容易得多。")
    assert eval (iwt_part1_stage_fx == ("grain", 0.12) and iwt_part1_stage_fx_visible(356, opening=True))
    pause 0.8
    screenshot "part1_env_grain"
    move pos (600, 395)
    advance until eval (iwt_part1_opening_page == 47) timeout 30.0
    assert eval (iwt_part1_stage_fx == ("grain", 0.12) and iwt_part1_text_fx_kind == "seek" and not iwt_part1_stage_fx_visible(356, opening=True))
    move pos (600, 395)
    advance until eval (iwt_part1_opening_page == 54) timeout 30.0
    assert eval (renpy.get_screen_variable("what", screen="iwt_part1_say") == "我站在這扇空窗底下。")
    assert eval (iwt_part1_stage_fx == ("window_light", 0.22) and iwt_part1_stage_fx_visible(356, opening=True) and iwt_part1_beat_fx == ("off", 0.0))
    pause 0.8
    screenshot "part1_env_window_light"
    move pos (600, 395)
    advance until eval (iwt_part1_opening_page == 68) timeout 40.0
    assert eval (iwt_part1_effective_stage_fx() == ("off", 0.0) and not iwt_part1_stage_fx_visible(356, opening=True))
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 30.0
    assert eval (iwt_part1_stage_fx == ("off", 0.0) and not flag_ch01_tea_bold and not flag_ch01_hair_tease)
    click id "p1_choice_0"
    assert eval flag_ch01_tea_bold timeout 5.0
    run Preference("text speed", 14)
    move pos (600, 395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("到了四樓，奧蕾莉亞朝門外那根老鐵栓")) timeout 50.0
    assert eval (iwt_part1_scene_symbol == "bg_old_attic_night_lamp" and iwt_part1_stage_fx == ("rain", 0.22) and iwt_part1_stage_fx_visible(356))
    assert eval (iwt_part1_text_fx_kind is None and renpy.get_widget("iwt_part1_say", "what").slow) timeout 3.0
    click pos (600, 450)
    assert eval (renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("到了四樓，奧蕾莉亞朝門外那根老鐵栓") and not renpy.get_widget("iwt_part1_say", "what").slow) timeout 3.0
    pause 0.7
    screenshot "part1_env_rain"
    click id "p1_art_only"
    assert eval (iwt_part1_stage_fx == ("rain",0.22) and not iwt_part1_stage_fx_visible(356, art_only=True))
    click id "p1_art_return"
    assert eval (iwt_part1_stage_fx == ("rain",0.22) and iwt_part1_stage_fx_visible(356)) timeout 5.0
    keysym "K_F5"
    assert eval iwt_part1_loadable(iwt_part1_slot("quick")) timeout 5.0
    run SetField(persistent, "iwt_reduced", True)
    assert eval (iwt_part1_stage_fx_quiet() and iwt_part1_stage_fx_phase("rain") == 0.0 and iwt_part1_stage_fx == ("rain", 0.22) and iwt_part1_stage_fx_visible(356)) timeout 5.0
    pause 0.4
    screenshot "part1_env_reduced"
    click pos (600, 450)
    assert eval (renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("閣樓比樓下長廊更冷") and iwt_part1_stage_fx == ("rain", 0.22) and not renpy.get_widget("iwt_part1_say", "what").slow) timeout 5.0
    click pos (600, 450)
    assert eval (renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("奧蕾莉亞熟門熟路") and iwt_part1_stage_fx == ("rain", 0.22) and not renpy.get_widget("iwt_part1_say", "what").slow) timeout 5.0
    run SetField(persistent, "iwt_reduced", False)
    run Preference("text speed", 0)
    keysym "K_F9"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("到了四樓，奧蕾莉亞朝門外那根老鐵栓") and iwt_part1_stage_fx == ("rain", 0.22))
    assert eval (iwt_part1_stage_fx_quiet() and iwt_part1_stage_fx_phase("rain") == 0.0)
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 30.0
    assert eval (iwt_part1_stage_fx == ("rain", 0.22) and not flag_ch01_toast_w17 and not flag_ch01_doubt_w17)
    click id "p1_choice_0"
    move pos (600, 395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("不知不覺間，鐵皮屋簷上的雨聲漸漸稀疏了。")) timeout 40.0
    assert eval (iwt_part1_stage_fx == ("off", 0.0) and not iwt_part1_stage_fx_visible(356))
    pause 0.4
    screenshot "part1_env_clear"
    click id "p1_rollback"
    assert eval (iwt_part1_stage_fx == ("rain", 0.22)) timeout 5.0
    move pos (600, 395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("不知不覺間，鐵皮屋簷上的雨聲漸漸稀疏了。")) timeout 40.0
    assert eval (iwt_part1_stage_fx == ("off", 0.0) and flag_ch01_toast_w17 and not flag_ch01_doubt_w17)
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 30.0
    assert eval (iwt_part1_effective_stage_fx() == ("off", 0.0) and not iwt_part1_stage_fx_visible(356))
    click id "p1_choice_0"
    move pos (600, 395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("週三的午後下了一陣急雨")) timeout 100.0
    assert eval (iwt_part1_scene_symbol == "bg_old_attic_dusk_sun" and iwt_part1_stage_fx == ("paper_dust", 0.25) and iwt_part1_stage_fx_visible(356))
    pause 0.8
    screenshot "part1_env_paper_dust"
    move pos (600, 395)
    advance until eval (iwt_part1_blueprints == "dual") timeout 40.0
    assert eval (iwt_part1_stage_fx == ("off", 0.0) and not iwt_part1_stage_fx_visible(356) and iwt_part1_sheet_pair() is not None)
    move pos (600, 395)
    advance until screen "iwt_part1_choices" timeout 50.0
    click id "p1_choice_0"
    move pos (600, 395)
    advance until eval (iwt_part1_effect == "gold_align") timeout 40.0
    assert eval (flag_w17_align_correct and not iwt_part1_stage_fx_visible(356) and iwt_part1_sheet_pair() is not None)
    move pos (600, 395)
    advance until eval (iwt_part1_blueprints == "highlight") timeout 40.0
    assert eval (iwt_part1_sheet_pair() is not None and iwt_part1_effective_stage_fx() == ("off", 0.0))
    move pos (600, 395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("我把最後一小塊肉桂捲塞進嘴裡")) timeout 40.0
    assert eval (iwt_part1_blueprints is None and iwt_part1_sheet_pair() is None and iwt_part1_effective_stage_fx() == ("off", 0.0))
    click id "p1_rollback"
    assert eval (iwt_part1_blueprints == "highlight" and iwt_part1_sheet_pair() is not None) timeout 5.0
    move pos (600, 395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("我把最後一小塊肉桂捲塞進嘴裡")) timeout 40.0
    assert eval (iwt_part1_blueprints is None and iwt_part1_sheet_pair() is None)
    # Marked Ch5 B33 warmth: a single beat, independent of relationship flags.
    move pos (600, 395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and "大概不會吧。妳每天窩在" in (renpy.get_screen_variable("what", screen="iwt_part1_say") or "")) timeout 60.0
    assert eval (iwt_part1_effective_stage_fx() == ("off", 0.0) and iwt_part1_text_fx_kind is None and iwt_part1_frame == "aurelia_orange")
    move pos (600, 395)
    advance until eval (iwt_part1_beat_fx == ("aurelia_outward", 0.20)) timeout 100.0
    assert eval ("甚至會偷偷希望這扇 W-17 不要太早被我們找到呢" in renpy.get_screen_variable("what", screen="iwt_part1_say") and iwt_part1_text_fx_kind == "amber")
    assert eval (iwt_part1_stage_fx_visible(356) and iwt_part1_frame == "aurelia_orange" and not iwt_traces and not iwt_clues and not flag_ch03_promise_tea and not flag_ch03_slow_pace)
    pause 0.7
    screenshot "part1_env_outward"
    keysym "K_F5"
    assert eval iwt_part1_loadable(iwt_part1_slot("quick")) timeout 5.0
    move pos (600, 395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and "派來拖延調查進度" in (renpy.get_screen_variable("what", screen="iwt_part1_say") or "")) timeout 10.0
    assert eval (iwt_part1_beat_fx == ("off", 0.0) and iwt_part1_text_fx_kind is None and iwt_part1_frame == "aurelia_orange")
    keysym "K_F9"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (iwt_part1_beat_fx == ("aurelia_outward", 0.20) and iwt_part1_text_fx_kind == "amber" and iwt_part1_stage_fx_quiet() and iwt_part1_stage_fx_phase("aurelia_outward") == 0.0 and not iwt_traces and not iwt_clues)
    move pos (600, 395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and "派來拖延調查進度" in (renpy.get_screen_variable("what", screen="iwt_part1_say") or "")) timeout 20.0
    assert eval (iwt_part1_effective_stage_fx() == ("off", 0.0) and iwt_part1_text_fx_kind is None)
    click id "p1_rollback"
    assert eval (iwt_part1_beat_fx == ("aurelia_outward", 0.20) and iwt_part1_text_fx_kind == "amber" and not iwt_traces) timeout 5.0
    move pos (600, 395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and "派來拖延調查進度" in (renpy.get_screen_variable("what", screen="iwt_part1_say") or "")) timeout 20.0
    assert eval (iwt_part1_effective_stage_fx() == ("off", 0.0) and iwt_part1_text_fx_kind is None)
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 30.0
    click id "p1_choice_0"
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 30.0
    click id "p1_choice_0"
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 30.0
    click id "p1_choice_0"
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 30.0
    click id "p1_choice_0"
    assert eval (iwt_part1_stains == ("orange","green","amber","red","blue"))
    # Explicit cold-purple text reply at Ch13 B11. Missing BG must stay dark,
    # and no spirit or atmosphere layer is authorized for this sentence.
    move pos (600, 395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("屋裡靜了一拍。奧蕾莉亞握著鋼筆")) timeout 120.0
    assert eval (iwt_part1_text_fx_kind is None and iwt_part1_effective_stage_fx() == ("off", 0.0) and iwt_part1_frame == "mila")
    move pos (600, 395)
    advance until eval (iwt_part1_text_fx_kind == "violet") timeout 30.0
    assert eval ("勞史坦因學妹費心了" in renpy.get_screen_variable("what", screen="iwt_part1_say") and iwt_part1_dos_line_color() == "#C387FF")
    assert eval (iwt_part1_effective_stage_fx() == ("off", 0.0) and not iwt_part1_stage_fx_visible(356) and iwt_part1_frame == "mila")
    pause 0.5
    screenshot "part1_env_violet"
    move pos (600, 395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and "那學姊可得格外小心火燭呢" in (renpy.get_screen_variable("what", screen="iwt_part1_say") or "")) timeout 30.0
    assert eval (iwt_part1_text_fx_kind is None and iwt_part1_dos_line_color() == "#EDF1F3" and iwt_part1_frame == "mila")
    # The protagonist's hand and promise: transparent/white reciprocal feeling,
    # only the explicit gesture, no new permanent trace or branch decision.
    move pos (600, 395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("我翻過手，摸到她的指尖")) timeout 100.0
    assert eval (iwt_part1_effective_stage_fx() == ("off", 0.0) and iwt_part1_text_fx_kind is None and iwt_part1_frame == "aurelia_orange")
    move pos (600, 395)
    advance until eval (iwt_part1_beat_fx == ("nora_reciprocal", 0.15)) timeout 30.0
    assert eval ("怕什麼啊，學姊" in renpy.get_screen_variable("what", screen="iwt_part1_say") and iwt_part1_text_fx_kind is None and iwt_part1_dos_line_color() == "#EDF1F3")
    assert eval (iwt_part1_stage_fx_visible(356) and not iwt_traces and not iwt_clues and not flag_ch06_button_vow and not flag_ch06_w17_vow)
    pause 0.7
    screenshot "part1_env_reciprocal"
    move pos (600, 395)
    advance until screen "iwt_part1_choices" timeout 30.0
    assert eval (iwt_part1_beat_fx == ("off", 0.0) and not flag_ch06_button_vow and not flag_ch06_w17_vow)
    click id "p1_choice_0"
    move pos (600, 395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("一隻白皙修長的手伸進月光裡")) timeout 80.0
    assert eval (iwt_part1_effective_stage_fx() == ("off", 0.0) and iwt_part1_view == "無旁白鏡頭" and not iwt_traces)
    move pos (600, 395)
    advance until eval (iwt_part1_beat_fx == ("aurelia_inward", 0.22)) timeout 30.0
    assert eval ("將白襯衫最頂端那顆母貝扣扣回喉頭" in renpy.get_screen_variable("what", screen="iwt_part1_say") and renpy.get_screen_variable("who", screen="iwt_part1_say") is None)
    assert eval (iwt_part1_stage_fx_visible(356) and iwt_part1_view == "無旁白鏡頭" and iwt_part1_text_fx_kind is None and not iwt_traces and not iwt_clues)
    pause 0.7
    screenshot "part1_env_inward"
    move pos (600, 395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("深駝色大衣的背影步出閣樓")) timeout 30.0
    assert eval (iwt_part1_effective_stage_fx() == ("off", 0.0) and iwt_part1_view == "無旁白鏡頭" and not iwt_traces and not iwt_clues and flag_ch06_button_vow and not flag_ch06_w17_vow)
    pause 0.4
    screenshot "part1_env_spirit_clear"
    move pos (600, 395)
    advance until screen "main_menu" timeout 70.0

# All remaining modes and the explicit recipient visual witnesses are tested
# through actual menus and authored lines. Snow is an isolated non-canon study,
# not a fabricated event in the autumn first part. A fresh path has no witness.
testcase iwt_part1_extended_vfx:
    assert screen "main_menu" timeout 5.0
    click "獨立試演"
    assert screen "iwt_studies" timeout 5.0
    click id "p1_vfx_study"
    assert screen "iwt_part1_vfx_study" timeout 5.0
    assert eval (renpy.get_screen_variable("study_mode", screen="iwt_part1_vfx_study") == "snow" and renpy.get_screen_variable("study_traces", screen="iwt_part1_vfx_study") == ())
    assert eval (renpy.get_widget("iwt_part1_vfx_study", "p1_vfx_preview") is not None and not iwt_traces and not iwt_clues)
    pause 0.5
    screenshot "part1_extended_snow_study"
    assert eval (renpy.get_screen_variable("study_contrast", screen="iwt_part1_vfx_study") and renpy.get_screen_variable("study_strength",screen="iwt_part1_vfx_study") == .35)
    click id "p1_vfx_contrast"
    assert eval (not renpy.get_screen_variable("study_contrast", screen="iwt_part1_vfx_study") and renpy.get_widget("iwt_part1_vfx_study", "p1_vfx_preview") is not None)
    click id "p1_vfx_contrast"
    assert eval renpy.get_screen_variable("study_contrast", screen="iwt_part1_vfx_study")
    for mode in ("rain", "snow", "grain", "anomaly", "paper_dust", "window_light", "nora_observe", "nora_reciprocal", "aurelia_outward", "aurelia_inward", "nora_reverse"):
        click id ("p1_vfx_mode_" + mode)
        assert eval (renpy.get_screen_variable("study_mode", screen="iwt_part1_vfx_study") == mode)
        assert eval (renpy.get_widget("iwt_part1_vfx_study", "p1_vfx_preview") is not None)
    click id "p1_vfx_mode_trace_echo"
    assert eval (renpy.get_screen_variable("study_traces", screen="iwt_part1_vfx_study") == () and renpy.get_widget("iwt_part1_vfx_study", "p1_vfx_preview") is None)
    click id "p1_vfx_actor_aurelia"
    assert eval (renpy.get_screen_variable("study_traces", screen="iwt_part1_vfx_study") == ("aurelia",) and renpy.get_widget("iwt_part1_vfx_study", "p1_vfx_preview") is not None)
    pause 0.4
    screenshot "part1_extended_study_echo"
    click id "p1_vfx_actor_aurelia"
    assert eval (renpy.get_screen_variable("study_traces", screen="iwt_part1_vfx_study") == () and renpy.get_widget("iwt_part1_vfx_study", "p1_vfx_preview") is None)
    click id "p1_vfx_actor_vera"
    assert eval (renpy.get_screen_variable("study_traces", screen="iwt_part1_vfx_study") == ("vera",) and not iwt_traces and not iwt_clues)
    click id "p1_vfx_mode_nora_reverse"
    assert eval (renpy.get_widget("iwt_part1_vfx_study","p1_vfx_actor_nora") is None and not iwt_part1_study_visible("nora_reverse",(),"nora"))
    click id "p1_vfx_actor_laurent"
    assert eval (renpy.get_screen_variable("study_target", screen="iwt_part1_vfx_study") == "laurent" and not iwt_traces and not iwt_clues)
    click id "p1_vfx_motion"
    assert eval renpy.get_screen_variable("study_motion", screen="iwt_part1_vfx_study")
    click id "p1_vfx_motion"
    assert eval (not renpy.get_screen_variable("study_motion", screen="iwt_part1_vfx_study"))
    click id "p1_vfx_study_back"
    assert screen "iwt_studies" timeout 5.0
    click "返回"
    assert screen "main_menu" timeout 5.0
    click "系統設定"
    click "即時"
    click "返回"
    run SetField(persistent, "iwt_geometry", True)
    run SetField(persistent, "iwt_reduced", False)
    run SetField(persistent, "iwt_part1_large", False)
    click id "p1_main_start"
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (iwt_part1_opening_page == 1 and iwt_part1_effective_stage_fx() == ("off",0.0) and iwt_part1_visited_echo == () and iwt_part1_reverse_marks == () and iwt_part1_reverse_target is None and not iwt_traces)
    move pos (600,395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("那枚從頭頂掉下來的銅質膠囊比預料中沉手")) timeout 100.0
    assert eval (iwt_part1_effective_stage_fx() == ("off",0.0) and iwt_part1_visited_echo == () and iwt_part1_reverse_marks == ())
    move pos (600,395)
    advance until eval (iwt_part1_beat_fx == ("nora_observe",0.20)) timeout 30.0
    assert eval ("無可挽回的邏輯漏洞" in renpy.get_screen_variable("what", screen="iwt_part1_say") and iwt_part1_scene_symbol == "bg_old_archive_door_night" and iwt_part1_stage_fx_visible(356))
    assert eval (iwt_part1_dos_line_color() == "#EDF1F3" and iwt_part1_trace_targets == () and iwt_part1_visited_echo == () and iwt_part1_reverse_marks == () and not iwt_traces)
    pause 0.6
    screenshot "part1_extended_observe"
    move pos (600,395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("我在深色橡木門前停下腳步")) timeout 25.0
    assert eval (iwt_part1_effective_stage_fx() == ("off",0.0) and not iwt_part1_stage_fx_visible(356))
    move pos (600,395)
    advance until eval (iwt_part1_text_fx_kind == "amber") timeout 80.0
    assert eval ("違禁紅茶" in renpy.get_screen_variable("what", screen="iwt_part1_say") and iwt_part1_visited_echo == () and iwt_part1_trace_targets == () and not iwt_traces)
    move pos (600,395)
    advance until screen "iwt_part1_choices" timeout 20.0
    assert eval (iwt_part1_visited_echo == (("aurelia","first_tea_invite"),) and iwt_part1_reverse_marks == () and not iwt_traces)
    click id "p1_rollback"
    assert eval (iwt_part1_text_fx_kind == "amber" and iwt_part1_visited_echo == ()) timeout 5.0
    move pos (600,395)
    advance until screen "iwt_part1_choices" timeout 20.0
    assert eval (iwt_part1_visited_echo == (("aurelia","first_tea_invite"),) and not iwt_traces)
    click id "p1_choice_0"
    move pos (600,395)
    advance until eval (iwt_part1_reverse_target == "aurelia") timeout 100.0
    assert eval (iwt_part1_reverse_event == "attic_tea_response" and "這禮拜三下午我沒排實驗課" in renpy.get_screen_variable("what", screen="iwt_part1_say"))
    assert eval (iwt_part1_effective_stage_fx() == ("nora_reverse",0.18) and iwt_part1_reverse_ui_visible() and iwt_part1_stage_fx_visible(356) and iwt_part1_reverse_marks == () and not iwt_traces)
    assert eval (renpy.get_screen_variable("who", screen="iwt_part1_say") == "奧蕾莉亞" and iwt_part1_dos_line_color() == "#EDF1F3" and renpy.get_widget("iwt_part1_say","p1_reverse_target_code") is not None)
    pause 0.6
    screenshot "part1_extended_aurelia_attic"
    run SetField(persistent, "iwt_reduced", True)
    assert eval (iwt_part1_stage_fx_quiet() and iwt_part1_stage_fx_phase("nora_reverse") == 0.0 and iwt_part1_reverse_ui_visible() and iwt_part1_reverse_marks == () and not renpy.get_widget("iwt_part1_say", "what").slow) timeout 5.0
    run SetField(persistent, "iwt_reduced", False)
    run Preference("text speed", 0)
    move pos (600,395)
    advance until screen "iwt_part1_choices" timeout 30.0
    assert eval (iwt_part1_reverse_target is None and not iwt_part1_reverse_ui_visible() and iwt_part1_reverse_marks == (("aurelia","attic_tea_response"),) and not flag_ch01_toast_w17 and not flag_ch01_doubt_w17)
    click id "p1_rollback"
    assert eval (iwt_part1_reverse_event == "attic_tea_response" and iwt_part1_reverse_marks == ()) timeout 5.0
    move pos (600,395)
    advance until screen "iwt_part1_choices" timeout 20.0
    assert eval (iwt_part1_reverse_marks == (("aurelia","attic_tea_response"),) and not iwt_traces)
    click id "p1_choice_0"
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 30.0
    click id "p1_choice_0"
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 30.0
    click id "p1_choice_0"
    move pos (600,395)
    advance until eval (iwt_part1_beat_fx == ("trace_echo",0.30)) timeout 60.0
    assert eval ("或者前天晚上沒在檔案室門口差點撞斷妳的測角尺" in renpy.get_screen_variable("what", screen="iwt_part1_say") and iwt_part1_trace_targets == ("aurelia",) and iwt_part1_stage_fx_visible(356))
    assert eval (iwt_part1_visited_echo == (("aurelia","first_tea_invite"),) and iwt_part1_reverse_marks == (("aurelia","attic_tea_response"),) and not iwt_traces and not iwt_clues and iwt_part1_dos_line_color() == "#EDF1F3")
    pause 0.6
    screenshot "part1_extended_trace_echo"
    move pos (600,395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("話一出口，我才後知後覺")) timeout 30.0
    assert eval (iwt_part1_trace_targets == () and iwt_part1_effective_stage_fx() == ("off",0.0) and not iwt_traces)
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 30.0
    click id "p1_choice_0"
    move pos (600,395)
    advance until eval (iwt_part1_reverse_target == "vera") timeout 100.0
    assert eval (iwt_part1_reverse_event == "safe_to_speak" and iwt_part1_view.startswith("01") and renpy.get_screen_variable("who", screen="iwt_part1_say") == "維拉" and "那我不重抄了" in renpy.get_screen_variable("what", screen="iwt_part1_say"))
    assert eval (iwt_part1_reverse_ui_visible() and not iwt_part1_stage_fx_visible(356) and iwt_part1_bg is None and iwt_part1_dos_line_color() == "#EDF1F3" and iwt_part1_reverse_marks == (("aurelia","attic_tea_response"),))
    pause 0.5
    screenshot "part1_extended_vera"
    move pos (600,395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("維拉整理合訂本書脊的動作")) timeout 30.0
    assert eval (iwt_part1_reverse_target is None and not iwt_part1_reverse_ui_visible() and iwt_part1_reverse_marks == (("aurelia","attic_tea_response"),("vera","safe_to_speak")) and not iwt_traces)
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 30.0
    click id "p1_choice_0"
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 30.0
    click id "p1_choice_0"
    move pos (600,395)
    advance until eval (iwt_part1_effect == "clock_shift") timeout 100.0
    assert eval ("［記憶檢索異常］區段" in renpy.get_screen_variable("what", screen="iwt_part1_say") and iwt_part1_effective_stage_fx() == ("off",0.0))
    move pos (600,395)
    advance until eval (iwt_part1_beat_fx == ("anomaly",0.15)) timeout 60.0
    assert eval ("中間那一整個下午呢" in renpy.get_screen_variable("what", screen="iwt_part1_say") and iwt_part1_bg is None and iwt_part1_effect is None and iwt_part1_dos_line_color() == "#EDF1F3")
    assert eval (iwt_part1_trace_targets == () and iwt_part1_reverse_target is None and not iwt_traces and not iwt_clues)
    assert eval (iwt_part1_anomaly_ui_visible() and not iwt_part1_stage_fx_visible(356) and renpy.get_widget("iwt_part1_say","p1_anomaly_ui") is not None)
    pause 0.6
    screenshot "part1_extended_anomaly"
    run SetField(persistent, "iwt_reduced", True)
    assert eval (iwt_part1_stage_fx_quiet() and iwt_part1_stage_fx_phase("anomaly") == 0.0 and iwt_part1_anomaly_ui_visible() and not renpy.get_widget("iwt_part1_say", "what").slow) timeout 5.0
    run SetField(persistent, "iwt_reduced", False)
    run Preference("text speed", 0)
    move pos (600,395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and "沒關係。妳那天忙著看玻璃" in renpy.get_screen_variable("what", screen="iwt_part1_say")) timeout 30.0
    assert eval (iwt_part1_effective_stage_fx() == ("off",0.0) and iwt_part1_effect is None and not iwt_part1_anomaly_ui_visible())
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 30.0
    click id "p1_choice_0"
    move pos (600,395)
    advance until eval (iwt_part1_reverse_target == "laurent") timeout 90.0
    assert eval (iwt_part1_reverse_event == "exchange_choice" and iwt_part1_view.startswith("04") and "兩個「4」都沒封口" in renpy.get_screen_variable("what", screen="iwt_part1_say"))
    assert eval (iwt_part1_reverse_ui_visible() and not iwt_part1_stage_fx_visible(356) and iwt_part1_bg is None and iwt_part1_dos_line_color() == "#EDF1F3" and iwt_part1_reverse_marks == (("aurelia","attic_tea_response"),("vera","safe_to_speak")))
    pause 0.5
    screenshot "part1_extended_laurent"
    move pos (600,395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("隔壁教室的鐘擺又走了七下")) timeout 30.0
    assert eval (iwt_part1_reverse_target is None and not iwt_part1_reverse_ui_visible() and iwt_part1_reverse_marks == (("aurelia","attic_tea_response"),("vera","safe_to_speak"),("laurent","exchange_choice")) and not iwt_traces)
    move pos (600,395)
    advance until screen "iwt_part1_choices" timeout 100.0
    assert eval (not flag_ch06_button_vow and not flag_ch06_w17_vow and iwt_part1_reverse_target is None)
    click id "p1_choice_0"
    assert eval (iwt_part1_reverse_target == "aurelia" and iwt_part1_reverse_event == "review_vow_button" and flag_ch06_button_vow and not flag_ch06_w17_vow) timeout 5.0
    assert eval ("不准隨便把話收回去喔" in renpy.get_screen_variable("what", screen="iwt_part1_say") and iwt_part1_reverse_ui_visible() and iwt_part1_stage_fx_visible(356) and not iwt_traces and len(iwt_part1_reverse_marks) == 3)
    pause 0.5
    screenshot "part1_extended_recipient_a"
    move pos (600,395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("我們分掉壺裡最後一點紅茶")) timeout 30.0
    assert eval (iwt_part1_reverse_target is None and iwt_part1_reverse_marks[-1] == ("aurelia","review_vow_button") and len(iwt_part1_reverse_marks)==4 and not iwt_part1_reverse_ui_visible())
    click id "p1_rollback"
    assert eval (iwt_part1_reverse_event == "review_vow_button" and len(iwt_part1_reverse_marks) == 3) timeout 5.0
    click id "p1_rollback"
    assert screen "iwt_part1_choices" timeout 5.0
    assert eval (iwt_part1_reverse_target is None and len(iwt_part1_reverse_marks)==3 and not flag_ch06_button_vow and not flag_ch06_w17_vow)
    click id "p1_choice_1"
    assert eval (iwt_part1_reverse_target == "aurelia" and iwt_part1_reverse_event == "review_vow_w17" and flag_ch06_w17_vow and not flag_ch06_button_vow) timeout 5.0
    assert eval ("都聽妳的" in renpy.get_screen_variable("what", screen="iwt_part1_say") and iwt_part1_reverse_ui_visible() and iwt_part1_stage_fx_visible(356) and not iwt_traces and len(iwt_part1_reverse_marks) == 3)
    pause 0.5
    screenshot "part1_extended_recipient"
    click id "p1_save"
    assert screen "iwt_part1_save" timeout 5.0
    assert eval (not iwt_part1_loadable(iwt_part1_slot("manual",6)))
    click id "p1_slot_6"
    assert eval iwt_part1_loadable(iwt_part1_slot("manual",6)) timeout 5.0
    click "返回"
    assert screen "iwt_part1_say" timeout 5.0
    move pos (600,395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("我們分掉壺裡最後一點紅茶")) timeout 30.0
    assert eval (iwt_part1_reverse_target is None and not iwt_part1_reverse_ui_visible() and iwt_part1_reverse_marks == (("aurelia","attic_tea_response"),("vera","safe_to_speak"),("laurent","exchange_choice"),("aurelia","review_vow_w17")) and flag_ch06_w17_vow and not flag_ch06_button_vow and not iwt_traces and not iwt_clues)
    pause 0.5
    screenshot "part1_extended_recipient_reset"
    move pos (600,395)
    advance until screen "main_menu" timeout 90.0

# New process, same isolated extended-vfx save directory only. The visual
# recipient cue and exact pre-completion record restore, not a permanent trait.
testcase iwt_part1_extended_vfx_reopen:
    assert screen "main_menu" timeout 5.0
    click id "p1_main_load"
    assert screen "iwt_part1_load" timeout 5.0
    click id "p1_slot_6"
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (iwt_part1_reverse_target == "aurelia" and iwt_part1_reverse_event == "review_vow_w17" and iwt_part1_reverse_ui_visible() and iwt_part1_stage_fx_quiet() and flag_ch06_w17_vow and not flag_ch06_button_vow)
    assert eval (iwt_part1_reverse_marks == (("aurelia","attic_tea_response"),("vera","safe_to_speak"),("laurent","exchange_choice")) and iwt_part1_visited_echo == (("aurelia","first_tea_invite"),) and not iwt_traces and not iwt_clues)
    pause 0.5
    screenshot "part1_extended_reopen"
    move pos (600,395)
    advance until eval (renpy.get_screen("iwt_part1_say") is not None and renpy.get_screen_variable("what", screen="iwt_part1_say").startswith("我們分掉壺裡最後一點紅茶")) timeout 30.0
    assert eval (iwt_part1_reverse_target is None and not iwt_part1_reverse_ui_visible() and iwt_part1_reverse_marks == (("aurelia","attic_tea_response"),("vera","safe_to_speak"),("laurent","exchange_choice"),("aurelia","review_vow_w17")) and flag_ch06_w17_vow and not flag_ch06_button_vow and not iwt_traces and not iwt_clues)
    run MainMenu(confirm=False,save=False)
    assert screen "main_menu" timeout 5.0
