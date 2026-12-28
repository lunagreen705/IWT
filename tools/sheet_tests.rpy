# B17 只放在暫存專案。四種檔案組合共用同一組操作和點選範圍。
testcase iwt_sheet_panes:
    click "獨立試演"
    click "借閱卡背面"
    click id "card_mila"
    click id "imitate"
    click "翻看借閱卡"
    click id "card_laurent"
    click id "imitate"
    assert text "如果您不趕時間" timeout 3.0
    assert eval (iwt_traces == ("mila", "laurent"))
    move pos (40, 40)
    screenshot "night_mila_laurent"
    click id "stay"
    assert screen "iwt_overlay" timeout 3.0
    assert eval (tuple(bool(iwt_media("sheet_w17_" + k)) for k in ("old", "new")) == iwt_sheet_expected)

    for view, caption in (("old", "原圖"), ("new", "修訂圖"), ("both", "疊圖")):
        if eval (view != "old"):
            click text caption
        move pos (40, 40)
        assert eval (renpy.get_screen_variable("view", screen="iwt_overlay") == view)
        assert eval (all((renpy.get_displayable("iwt_overlay", "pane_%d" % i) is not None) == (view == "both") for i in range(1, 8)))
        screenshot ("sheet_" + view)
        assert eval iwt_check_sheet(view)

    # 工作台左上 (83, 210)。依交件圖例點選窗心，另核對整個焦點矩形。
    for pane in (1, 2, 3, 4, 6, 7):
        $ x = 210 + (pane - 1) * 144
        move pos (x, 362)
        assert eval (renpy.focus_coordinates() == (x - 54, 280, 108, 164))
        assert eval (renpy.get_displayable("iwt_overlay", "pane_%d" % pane).is_focused())
        click pos (x, 362)
        assert screen "iwt_overlay"
        assert eval (renpy.get_screen_variable("hint", screen="iwt_overlay") == "這扇窗在兩版都找得到。") timeout 2.0
        assert eval (iwt_clues == ("W-17", "revisions"))
        # 每格都須獨立觸發提示，不能沿用上一格的文字。
        click "疊圖"
        assert eval (not renpy.get_screen_variable("hint", screen="iwt_overlay"))

    move pos (642, 362)
    keysym "K_RIGHT"
    assert eval (renpy.focus_coordinates() == (732, 280, 108, 164))
    assert eval (renpy.get_displayable("iwt_overlay", "pane_5").is_focused())
    click pos (786, 362)
    assert screen "iwt_trial_end" timeout 3.0
    assert eval renpy.get_screen_variable("finished", screen="iwt_trial_end")
    assert eval (iwt_clues == ("W-17", "revisions", "window"))
    click "翻開筆記"
    assert screen "iwt_morning" timeout 3.0
    assert eval (iwt_phase == "翌晨" and iwt_traces == ("mila", "laurent"))
    click "回主選單"
    assert screen "main_menu" timeout 3.0

testcase iwt_sheet_close:
    click "獨立試演"
    click "學院與時段"
    click id "shift_night"
    click id "trial_launch"
    assert screen "iwt_night" timeout 3.0
    click "收起來"
    assert screen "iwt_trial_end" timeout 3.0
    assert eval (not renpy.get_screen_variable("finished", screen="iwt_trial_end"))
    click "翻開筆記"
    assert screen "iwt_morning" timeout 3.0
    assert eval (iwt_phase == "翌晨" and not iwt_traces and iwt_clues == ("W-17", "revisions"))
    click "回主選單"
    assert screen "main_menu" timeout 3.0
