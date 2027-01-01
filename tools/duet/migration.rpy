testcase save_from_stable:
    assert screen "main_menu" timeout 30.0
    click id "p1_main_start"
    advance until screen "ni_goals" timeout 30.0
    click id "ni_goal_2"
    assert screen "duo_say" timeout 20.0
    advance until screen "ni_goals" timeout 30.0
    keysym "K_F5"
    assert eval (any("-quick-" in x for x in renpy.list_slots())) timeout 10.0

testcase load_in_ost:
    assert screen "main_menu" timeout 30.0
    click id "p1_main_load"
    assert screen "iwt_part1_load" timeout 8.0
    click id "p1_quick_load"
    assert screen "ni_goals" timeout 15.0
    assert eval (ni_order == (2,))
    assert eval (any(renpy.music.get_loop(b)==["duet/ost/02.ogg"] for b in duo_buses)) timeout 8.0
    assert eval (renpy.music.get_loop("iwt_room")==["duet/sound/cue2.ogg"]) timeout 8.0
