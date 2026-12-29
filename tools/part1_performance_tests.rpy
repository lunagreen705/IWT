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
