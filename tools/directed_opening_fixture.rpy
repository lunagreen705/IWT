testcase opening_direction:
    assert screen "main_menu" timeout 4.0
    click id "ed_main_start"
    assert screen "iwt_directed_say" timeout 4.0
    run Preference("text speed", 0)
    run SetField(persistent, "iwt_directed_reduced", True)
    assert eval (iwt_directed_page == ("opening_04b", 0) and iwt_directed_loops["ambience"]["asset"] == "amb_crt")
    advance until eval (iwt_directed_page == ("opening_04b", 19)) timeout 15.0
    assert eval (iwt_directed_comp == "shot_20" and iwt_directed_loops["ambience"]["asset"] == "amb_boiler")
    advance until eval (iwt_directed_page == ("opening_04b", 37)) timeout 15.0
    assert eval (iwt_directed_comp == "shot_38" and iwt_directed_loops["music"]["asset"] == "bgm_old_wing")
    advance until eval (iwt_directed_page == ("opening_04b", 53)) timeout 15.0
    assert eval (iwt_directed_comp == "shot_54" and not iwt_directed_loops)
    advance until eval (iwt_directed_page == ("opening_04b", 54)) timeout 7.0
    assert eval (iwt_directed_comp == "shot_55" and not iwt_directed_loops)
    advance until eval (iwt_directed_page == ("opening_04b", 67)) timeout 15.0
    assert eval (iwt_directed_comp == "shot_68" and iwt_directed_loops["ambience"]["asset"] == "amb_boiler")
    advance until eval (iwt_directed_page == ("opening_04b", 69)) timeout 7.0
    assert eval (iwt_directed_comp == "shot_70")
    advance until eval (iwt_directed_page == ("opening_04b", 71)) timeout 7.0
    assert screen "iwt_directed_say"
