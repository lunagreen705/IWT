# Native first-part regression: generated from the actual menu flags.
testcase iwt_part1_a:
    assert screen "main_menu" timeout 5.0
    click "系統設定"
    click "即時"
    click "返回"
    click "第一部試讀"
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (iwt_mode == "demo" and not _autosave and iwt_part1_view.startswith("01"))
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
    advance until eval (iwt_part1_view == "06 奧蕾莉亞・韋伯") timeout 100.0
    assert screen "iwt_part1_say" timeout 5.0
    advance until screen "main_menu" timeout 100.0

testcase iwt_part1_b:
    assert screen "main_menu" timeout 5.0
    click "系統設定"
    click "即時"
    click "返回"
    click "第一部試讀"
    assert screen "iwt_part1_say" timeout 5.0
    assert eval (iwt_mode == "demo" and not _autosave and iwt_part1_view.startswith("01"))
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
    advance until eval (iwt_part1_view == "06 奧蕾莉亞・韋伯") timeout 100.0
    assert screen "iwt_part1_say" timeout 5.0
    advance until screen "main_menu" timeout 100.0
