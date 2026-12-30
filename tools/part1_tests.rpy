# Native first-part regression: generated from the actual menu flags.
testcase iwt_part1_a:
    assert screen "main_menu" timeout 5.0
    click "系統設定"
    click "即時"
    click "返回"
    click id "p1_main_start"
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (iwt_mode == "part1" and not _autosave and iwt_part1_view.startswith("01"))
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_0"
    assert eval (flag_ch01_tea_bold and not flag_ch01_hair_tease) timeout 5.0
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_0"
    assert eval (flag_ch01_toast_w17 and not flag_ch01_doubt_w17) timeout 5.0
    advance until eval (iwt_part1_stage == (("vera", "left"),)) timeout 100.0
    assert screen "iwt_part1_say" timeout 5.0
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_0"
    assert eval (flag_ch02_bun_vera and not flag_ch02_herb_vera) timeout 5.0
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_0"
    assert eval (flag_w17_align_correct and not flag_w17_align_retry) timeout 5.0
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_0"
    assert eval (flag_ch03_promise_tea and not flag_ch03_slow_pace) timeout 5.0
    advance until eval (iwt_part1_stage == (("gideon", "center"),)) timeout 100.0
    assert screen "iwt_part1_say" timeout 5.0
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_0"
    assert eval (flag_ch04_coffee_gideon and not flag_ch04_thanks_gideon) timeout 5.0
    advance until eval (iwt_part1_stage == (("mila", "center"), ("vera", "left"))) timeout 100.0
    assert screen "iwt_part1_say" timeout 5.0
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_0"
    assert eval (flag_ch04_tease_mira and not flag_ch04_shield_vera) timeout 5.0
    advance until eval (iwt_part1_stage == (("laurent", "center"),)) timeout 100.0
    assert screen "iwt_part1_say" timeout 5.0
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_0"
    assert eval (flag_ch05_call_laurent and not flag_ch05_keep_bookmark) timeout 5.0
    advance until eval (iwt_part1_stage == (("mila", "right"),)) timeout 100.0
    assert screen "iwt_part1_say" timeout 5.0
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_0"
    assert eval (flag_ch06_button_vow and not flag_ch06_w17_vow) timeout 5.0
    advance until eval (iwt_part1_view == "無旁白鏡頭") timeout 100.0
    assert eval (iwt_part1_stains == ("orange", "green", "amber", "red", "blue"))
    assert screen "iwt_part1_say" timeout 5.0
    advance until screen "main_menu" timeout 100.0

testcase iwt_part1_b:
    assert screen "main_menu" timeout 5.0
    click "系統設定"
    click "即時"
    click "返回"
    click id "p1_main_start"
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (iwt_mode == "part1" and not _autosave and iwt_part1_view.startswith("01"))
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_1"
    assert eval (flag_ch01_hair_tease and not flag_ch01_tea_bold) timeout 5.0
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_1"
    assert eval (flag_ch01_doubt_w17 and not flag_ch01_toast_w17) timeout 5.0
    advance until eval (iwt_part1_stage == (("vera", "left"),)) timeout 100.0
    assert screen "iwt_part1_say" timeout 5.0
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_1"
    assert eval (flag_ch02_herb_vera and not flag_ch02_bun_vera) timeout 5.0
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_1"
    assert eval (flag_w17_align_retry and not flag_w17_align_correct) timeout 5.0
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_1"
    assert eval (flag_ch03_slow_pace and not flag_ch03_promise_tea) timeout 5.0
    advance until eval (iwt_part1_stage == (("gideon", "center"),)) timeout 100.0
    assert screen "iwt_part1_say" timeout 5.0
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_1"
    assert eval (flag_ch04_thanks_gideon and not flag_ch04_coffee_gideon) timeout 5.0
    advance until eval (iwt_part1_stage == (("mila", "center"), ("vera", "left"))) timeout 100.0
    assert screen "iwt_part1_say" timeout 5.0
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_1"
    assert eval (flag_ch04_shield_vera and not flag_ch04_tease_mira) timeout 5.0
    advance until eval (iwt_part1_stage == (("laurent", "center"),)) timeout 100.0
    assert screen "iwt_part1_say" timeout 5.0
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_1"
    assert eval (flag_ch05_keep_bookmark and not flag_ch05_call_laurent) timeout 5.0
    advance until eval (iwt_part1_stage == (("mila", "right"),)) timeout 100.0
    assert screen "iwt_part1_say" timeout 5.0
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_1"
    assert eval (flag_ch06_w17_vow and not flag_ch06_button_vow) timeout 5.0
    advance until eval (iwt_part1_view == "無旁白鏡頭") timeout 100.0
    assert eval (iwt_part1_stains == ("orange", "green", "amber", "red", "blue"))
    assert screen "iwt_part1_say" timeout 5.0
    advance until screen "main_menu" timeout 100.0


# Separate first-part saves. The prototype quick slot must remain unchanged.
# First run writes both A and B route positions; the second process reopens B.
testcase iwt_part1_save_route:
    assert screen "main_menu" timeout 5.0
    click "系統設定"
    click "即時"
    click "返回"
    click "新遊戲"
    assert eval (iwt_mode == "story" and iwt_page == 1) timeout 5.0
    move pos (582, 395)
    advance until eval (iwt_page == 2) timeout 15.0
    keysym "K_F5"
    assert eval (FileJson(1, "iwt_page", page="quick") == 2) timeout 5.0
    run MainMenu(confirm=False, save=False)
    assert screen "main_menu" timeout 5.0
    click id "p1_main_start"
    assert eval (iwt_mode == "part1" and not _autosave)
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_0"
    assert eval (flag_ch01_tea_bold and not flag_ch01_hair_tease) timeout 5.0
    click id "p1_history"
    assert screen "history" timeout 5.0
    assert eval (len(_history_list) > 0)
    click "返回"
    keysym "K_F5"
    assert eval iwt_part1_loadable(iwt_part1_slot("quick")) timeout 5.0
    assert eval (FileJson(iwt_part1_slot("quick"), "iwt_part1_revision", slot=True) == iwt_part1_save_revision)
    assert eval (FileJson(1, "iwt_page", page="quick") == 2)
    click id "p1_rollback"
    assert screen "iwt_part1_choices" timeout 5.0
    assert eval (not flag_ch01_tea_bold and not flag_ch01_hair_tease)
    click id "p1_choice_1"
    assert eval (flag_ch01_hair_tease and not flag_ch01_tea_bold) timeout 5.0
    advance until screen "iwt_part1_choices" timeout 100.0
    click id "p1_choice_0"
    assert eval flag_ch01_toast_w17 timeout 5.0
    advance until eval (iwt_part1_stage == (("vera", "left"),)) timeout 100.0
    click id "p1_save"
    assert screen "iwt_part1_save" timeout 5.0
    click id "p1_slot_1"
    assert eval iwt_part1_loadable(iwt_part1_slot("manual", 1)) timeout 5.0
    assert eval (not iwt_compatible(FileJson(iwt_part1_slot("manual", 1), slot=True)))
    click "返回"
    keysym "K_F9"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert eval (iwt_mode == "part1" and flag_ch01_tea_bold and not flag_ch01_hair_tease and not flag_ch01_toast_w17) timeout 5.0
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (FileJson(1, "iwt_page", page="quick") == 2)
    run MainMenu(confirm=False, save=False)
    assert screen "main_menu" timeout 5.0

testcase iwt_part1_reopen_route:
    assert screen "main_menu" timeout 5.0
    click id "p1_main_load"
    assert screen "iwt_part1_load" timeout 5.0
    click id "p1_slot_1"
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (iwt_mode == "part1" and not _autosave and flag_ch01_hair_tease and not flag_ch01_tea_bold and flag_ch01_toast_w17) timeout 5.0
    assert eval (iwt_part1_stage == (("vera", "left"),))
    click id "p1_history"
    assert screen "history" timeout 5.0
    assert eval (len(_history_list) > 0)
    click "返回"
    run MainMenu(confirm=False, save=False)
    assert screen "main_menu" timeout 5.0

# Release-candidate entry and player-visible reading controls. Private QA only.
testcase iwt_part1_ui_rc:
    assert screen "main_menu" timeout 5.0
    screenshot "part1_rc_menu"
    click "系統設定"
    click "即時"
    click "返回"
    click id "p1_main_start"
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (iwt_mode == "part1" and not _autosave)
    run SetField(persistent, "iwt_part1_large", False)
    screenshot "part1_rc_dialogue"
    click id "p1_size"
    assert eval persistent.iwt_part1_large timeout 4.0
    screenshot "part1_rc_large_dialogue"
    click id "p1_history"
    assert screen "history" timeout 5.0
    click "返回"
    keysym "K_ESCAPE"
    assert screen "iwt_pause" timeout 5.0
    click id "p1_pause_size"
    assert eval (not persistent.iwt_part1_large) timeout 4.0
    click "繼續閱讀"
    assert screen "iwt_part1_say" timeout 5.0
    advance until eval (iwt_part1_scene_symbol == "bg_old_wing_archive_hall") timeout 100.0
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (iwt_media("bg_old_wing_archive_hall") is not None and iwt_part1_bg == "bg_old_wing_archive_hall")
    screenshot "part1_rc_approved_background"
    click id "p1_art_only"
    screenshot "part1_rc_background_without_text"
    click id "p1_art_return"
    assert screen "iwt_part1_say" timeout 5.0
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 30.0
    assert eval (not flag_ch01_hair_tease and not flag_ch01_tea_bold and not preferences.skip_unseen)
    screenshot "part1_rc_choices"
    keysym "K_2"
    assert eval (flag_ch01_hair_tease and not flag_ch01_tea_bold) timeout 5.0
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 30.0
    click id "p1_choice_0"
    advance until eval (iwt_part1_scene_symbol == "bg_archive_classroom_morning" and "vera" in iwt_part1_scene_speakers) timeout 100.0
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (("vera", "left") in iwt_part1_visible_cast(iwt_part1_scene_symbol, iwt_part1_view, iwt_part1_stage, iwt_part1_scene_speakers, iwt_part1_special_actor))
    assert eval (iwt_character_ready("vera", "base") and iwt_part1_half_body("vera", 309) is not None)
    assert eval (iwt_part1_bg == "bg_classroom" and iwt_media("bg_classroom") is not None)
    screenshot "part1_rc_approved_upper_body"
    click id "p1_size"
    assert eval persistent.iwt_part1_large
    screenshot "part1_rc_approved_upper_body_large"
    run SetField(persistent, "iwt_part1_large", False)
    run MainMenu(confirm=False, save=False)
    assert screen "main_menu" timeout 5.0
