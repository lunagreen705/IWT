# Load only into an isolated rehearsal test copy, after packaging.
testcase duo_review:
    parameter route = [0,1]
    assert screen "main_menu" timeout 10.0
    click "系統設定"
    click "即時"
    click "返回"
    click "新遊戲"
    advance until screen "ni_goals" timeout 15.0
    screenshot ("ni_goals_"+str(route))
    click id "ni_goal_2"
    assert screen "duo_say" timeout 6.0
    advance until screen "ni_goals" timeout 15.0
    assert eval (ni_order == (2,) and renpy.get_widget("ni_goals","ni_goal_2") is None)
    keysym "K_F5"
    assert eval (iwt_duo_latest("quick") is not None) timeout 5.0
    click id "ni_goal_3"
    assert screen "duo_say" timeout 6.0
    keysym "K_F9"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "ni_goals" timeout 5.0
    assert eval (ni_order == (2,))
    click id "ni_goal_0"
    assert screen "duo_say" timeout 6.0
    advance until screen "ni_goals" timeout 15.0
    click id "ni_goal_3"
    assert screen "duo_say" timeout 6.0
    advance until screen "ni_goals" timeout 15.0
    click id "ni_goal_1"
    assert screen "duo_say" timeout 6.0
    assert eval (ni_order == (2,0,3,1))
    advance until eval (renpy.get_screen_variable("what",screen="duo_say") == "那麼，輪到我了。") timeout 10.0
    advance until screen "duo_verse" timeout 120.0
    assert eval (duo_verse_id==0)
    pause 2.7
    screenshot ("verse_"+str(route))
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==0 and duo_ch==1)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"1")
    screenshot ("tea_"+str(route))
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==1 and duo_ch==2)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"2")
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==2 and duo_ch==3)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"3")
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==3 and duo_ch==6)
    click id ("p1_choice_"+str(route))
    advance until screen "ni_register" timeout 20.0
    screenshot ("ni_map_"+str(route))
    click id "ni_swap"
    assert eval ni_old timeout 5.0
    click id "p1_rollback"
    assert eval (not ni_old and ni_pose==(60,-30,12)) timeout 5.0
    drag pos (700,285) to pos (640,315) steps 10
    assert eval (abs(ni_pose[0])<=4 and abs(ni_pose[1])<=4) timeout 5.0
    keysym "K_q"
    assert eval (ni_pose[2]==9) timeout 3.0
    keysym "K_F5"
    pause 0.5
    keysym "K_e"
    assert eval (ni_pose[2]==12) timeout 3.0
    keysym "K_F9"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "ni_register" timeout 5.0
    assert eval (ni_pose[2]==9 and abs(ni_pose[0])<=4 and abs(ni_pose[1])<=4)
    keysym "K_q"
    assert eval (ni_pose[2]==6) timeout 3.0
    keysym "K_q"
    assert eval (ni_pose[2]==3) timeout 3.0
    keysym "K_q"
    assert eval (ni_pose[2]==0) timeout 3.0
    screenshot ("ni_aligned_"+str(route))
    click id "ni_lock"
    assert screen "duo_say" timeout 5.0
    assert eval (ni_registered and flag_w17_align_retry == bool(route))
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==4 and duo_ch==6)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"5")
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==5 and duo_ch==9)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"6")
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==6 and duo_ch==10)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"7")
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==7 and duo_ch==11)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"8")
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==8 and duo_ch==15)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"9")
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==9 and duo_ch==16)
    assert eval (len(renpy.get_screen_variable("items",screen="iwt_part1_choices"))==3 and len(iwt_part1_stains)==5 and len(iwt_part1_reverse_marks)==4)
    screenshot ("three_"+str(route))
    keysym "K_F5"
    pause 0.6
    keysym "K_3"
    assert eval ("C16" in duo_tags) timeout 5.0
    keysym "K_F9"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 5.0
    assert eval (len(duo_tags)==9 and flag_ch06_w17_vow==bool(route))
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"16")
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==10 and duo_ch==17)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"17")
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==11 and duo_ch==18)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"18")
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==12 and duo_ch==19)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"19")
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==13 and duo_ch==20)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"20")
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==14 and duo_ch==22)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"22")
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==15 and duo_ch==23)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"23")
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==16 and duo_ch==25)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"25")
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==17 and duo_ch==26)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"26")
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==18 and duo_ch==27)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"27")
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==19 and duo_ch==28)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"28")
    if eval (route==1):
        assert eval (duo_event==3407)
        advance until eval (duo_event==3408) timeout 10.0
    assert eval (duo_layer is None and duo_scape.endswith(("caught.webp" if route else "pin_knee.webp")))
    screenshot ("hair_"+str(route))
    advance until eval (duo_event==3412) timeout 20.0
    assert eval ((duo_scape,duo_layer)==duo_common)
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==20 and duo_ch==29)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"29")
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==21 and duo_ch==30)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"30")
    advance until eval (duo_event==3717) timeout 80.0
    assert eval (len(duo_tags)==22 and duo_ch==30 and duo_verse_id==59)
    screenshot ("end_"+str(route))
    advance until screen "main_menu" timeout 10.0

testcase duo_reopen:
    assert screen "main_menu" timeout 10.0
    click id "p1_main_load"
    assert screen "iwt_part1_load" timeout 5.0
    click id "p1_quick_load"
    assert screen "iwt_part1_choices" timeout 5.0
    assert eval (ni_order==(2,0,3,1) and ni_registered and duo_ch==16 and len(duo_tags)==9)
    keysym "K_3"
    assert screen "duo_say" timeout 5.0
    assert eval ("C16" in duo_tags)
    click id "p1_rollback"
    assert screen "iwt_part1_choices" timeout 5.0
    assert eval (len(duo_tags)==9)
    run MainMenu(confirm=False, save=False)

testcase duo_movies:
    parameter chapter = [15,28,29]
    assert screen "main_menu" timeout 12.0
    run Start("duo_cut_"+str(chapter))
    pause 2.0
    assert eval renpy.music.is_playing(channel="movie") timeout 5.0
    screenshot ("movie_"+str(chapter))
    assert screen "duo_verse" timeout 40.0
    assert eval (duo_verse_id==chapter*2-1)
    pause 3.0
    screenshot ("after_"+str(chapter))
    run MainMenu(confirm=False, save=False)

testcase duo_static:
    parameter chapter = [15,28,29]
    assert screen "main_menu" timeout 12.0
    run SetField(persistent,"iwt_reduced",True)
    run Start("duo_cut_"+str(chapter))
    assert screen "duo_slide" timeout 8.0
    assert eval (not renpy.music.is_playing(channel="movie"))
    screenshot ("quiet_"+str(chapter))
    advance until screen "duo_verse" timeout 35.0
    assert eval (duo_verse_id==chapter*2-1 and persistent.iwt_reduced)
    assert eval (not renpy.music.is_playing(channel="movie"))
    run SetField(persistent,"iwt_reduced",False)
    run MainMenu(confirm=False, save=False)

testcase duo_interrupt:
    parameter chapter = [15,28,29]
    assert screen "main_menu" timeout 12.0
    run Start("duo_cut_"+str(chapter))
    assert eval renpy.music.is_playing(channel="movie") timeout 8.0
    pause 0.6
    keysym "K_RETURN"
    assert screen "duo_verse" timeout 6.0
    assert eval (duo_verse_id==chapter*2-1)
    run MainMenu(confirm=False, save=False)

# Run on the clean manual slot of the isolated test root after duo_review.
testcase duo_manual:
    assert screen "main_menu" timeout 12.0
    click id "p1_main_load"
    click id "p1_quick_load"
    assert screen "iwt_part1_choices" timeout 8.0
    click id "p1_choice_2"
    advance until eval (duo_event==2237) timeout 12.0
    assert eval ("C16" in duo_tags and len(duo_tags)==10)
    click id "p1_save"
    assert screen "iwt_part1_save" timeout 6.0
    click id "p1_slot_1"
    assert eval iwt_part1_loadable(iwt_part1_slot("manual",1)) timeout 5.0
    screenshot "manual"
    click "返回"
    run MainMenu(confirm=False,save=False)
    assert screen "main_menu" timeout 10.0
    click id "p1_main_load"
    click id "p1_slot_1"
    assert screen "duo_say" timeout 8.0
    assert eval (duo_event==2237 and "C16" in duo_tags and len(duo_tags)==10 and ni_registered)
    assert eval (not renpy.music.is_playing(channel="sound"))
    run MainMenu(confirm=False,save=False)


# Isolated regression suites; never run these new checks in the old release.
testcase duo_dos_a11y:
    parameter reduced = [False,True]
    assert screen "main_menu" timeout 10.0
    run SetField(persistent,"iwt_reduced",reduced)
    run SetField(persistent,"iwt_geometry",True)
    run SetField(persistent,"iwt_part1_large",False)
    click "系統設定"
    click "即時"
    click "返回"
    click "新遊戲"
    assert screen "duo_say" timeout 10.0
    assert eval (duo_event==3 and renpy.get_screen_variable("terminal",screen="duo_say"))
    assert eval (renpy.get_widget("duo_say","duo_dos_prompt") is None)
    advance until screen "ni_goals" timeout 15.0
    click id "ni_goal_0"
    advance until screen "ni_goals" timeout 15.0
    click id "ni_goal_1"
    advance until screen "ni_goals" timeout 15.0
    click id "ni_goal_2"
    advance until screen "ni_goals" timeout 15.0
    click id "ni_goal_3"
    advance until eval (duo_event==34) timeout 40.0
    assert eval (renpy.get_screen_variable("what",screen="duo_say")=="錯誤代碼 09")
    advance until eval (duo_event==55) timeout 30.0
    assert eval (renpy.get_widget("duo_say","duo_dos_frame") is not None and renpy.get_widget("duo_say","duo_dos_inner_frame") is not None and renpy.get_widget("duo_say","duo_dos_prompt") is not None)
    advance until eval (duo_event==64) timeout 15.0
    assert eval (duo_dos_text_kind()=="rise" and renpy.get_screen_variable("line_ink",screen="duo_say")=="#FFE383")
    assert eval (renpy.get_screen_variable("geometry",screen="duo_say")== (not reduced))
    keysym "K_F5"
    assert eval (iwt_duo_latest("quick") is not None) timeout 5.0
    advance until eval (duo_event==65) timeout 10.0
    assert eval (duo_dos_text_kind() is None and renpy.get_screen_variable("line_ink",screen="duo_say")=="#EDF1F3")
    click id "p1_rollback"
    assert eval (duo_event==64 and duo_dos_text_kind()=="rise") timeout 5.0
    # Move dismissal off the still-focused rollback button.
    click pos (600,300)
    advance until eval (duo_event==65) timeout 10.0
    keysym "K_F9"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert eval (duo_event==64 and duo_dos_text_kind()=="rise") timeout 5.0
    advance until eval (duo_event==95) timeout 50.0
    assert eval (duo_dos_text_kind()=="seek" and renpy.get_screen_variable("line_ink",screen="duo_say")=="#A3E5C1")
    advance until eval (duo_event==96) timeout 10.0
    assert eval (duo_dos_text_kind() is None and renpy.get_screen_variable("line_ink",screen="duo_say")=="#EDF1F3")
    advance until eval (duo_event==106) timeout 20.0
    keysym "K_h"
    assert eval (renpy.get_widget("duo_say","duo_art_return") is not None and not preferences.afm_enable and duo_event==106)
    click id "duo_art_return"
    assert eval (duo_event==106 and renpy.get_widget("duo_say","duo_dos_frame") is not None)
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 90.0
    assert eval iwt_part1_loadable(iwt_part1_slot("choice",1)) timeout 5.0
    keysym "K_a"
    assert screen "iwt_part1_choices"
    assert eval (not renpy.is_skipping() and "iwt_part1_fast_skip_previous" not in renpy.session and duo_dos_text_kind() is None)
    run MainMenu(confirm=False,save=False)

init python:
    def duo_qa_audio_trace():
        calls = []
        old_play, old_stop = renpy.music.play, renpy.music.stop
        old_quiet = store.duo_audio_quiet
        old_scape, old_layer, old_tint = duo_scape, duo_layer, duo_tint
        try:
            renpy.music.play = lambda path, **kw: calls.append(("play", path, kw))
            renpy.music.stop = lambda **kw: calls.append(("stop", None, kw))
            store.duo_audio_quiet = lambda: False
            duo_cue(2, ["sound/cue2.ogg"])
            duo_cue(33, ["sound/cue33.ogg"])
            assert any(op=="play" and p=="duet/sound/cue2.ogg" and k.get("channel")=="iwt_room" and k.get("loop") is True for op,p,k in calls), calls
            assert any(op=="play" and p=="duet/sound/cue33.ogg" and k.get("channel")=="sound" and k.get("loop") is False for op,p,k in calls), calls
            calls[:] = []
            duo_cue(54,["sound/cue54.ogg"])
            assert any(op=="stop" and k.get("channel")=="iwt_room" for op,p,k in calls), calls
            assert any(op=="play" and p=="duet/sound/cue54.ogg" and k.get("channel")=="sound" for op,p,k in calls), calls
            calls[:] = []
            duo_cue(129,["sound/cue129.ogg"])
            duo_cue(161,["sound/cue161.ogg"])
            assert any(op=="play" and k.get("channel")=="iwt_room" for op,p,k in calls), calls
            assert any(op=="play" and k.get("channel")=="sound" for op,p,k in calls), calls
            calls[:] = []
            duo_clear()
            assert any(op=="stop" and k.get("channel")=="iwt_room" for op,p,k in calls), calls
            assert not any(op=="stop" and k.get("channel")=="sound" for op,p,k in calls), calls
            store.duo_audio_quiet = lambda: True
            calls[:] = []
            duo_cue(129,["sound/cue129.ogg"])
            duo_cue(161,["sound/cue161.ogg"])
            assert not any(op=="play" for op,p,k in calls), calls
            calls[:] = []
            duo_audio_stop()
            assert {k.get("channel") for op,p,k in calls if op=="stop"} >= {"iwt_room","sound","iwt_detail"}, calls
            return True
        finally:
            renpy.music.play, renpy.music.stop = old_play, old_stop
            store.duo_audio_quiet = old_quiet
            store.duo_scape, store.duo_layer, store.duo_tint = old_scape, old_layer, old_tint

testcase duo_audio_contract:
    assert screen "main_menu" timeout 10.0
    assert eval duo_qa_audio_trace()
    assert eval (duo_room_at(53) and not duo_room_at(54) and not duo_room_at(1125))
    assert eval (duo_room_at(335) and not duo_room_at(336) and not duo_room_at(720))
    assert eval (duo_room_at(2923).endswith("b30_river.ogg") and not duo_room_at(2941))
    assert eval (iwt_part1_layout("短句",False,True)[0] == 446 and iwt_part1_layout("長句"*200,True,True)[4])
    assert eval (duo_visible_scape(176,"duet/reference/art/a11/game/art/cg/cg_ch01_aurelia_catch.png").endswith("cg_ch01_aurelia_catch.png"))
    assert eval (duo_visible_scape(177,"duet/reference/art/a11/game/art/cg/cg_ch01_aurelia_catch.png") is None)
    assert eval (duo_visible_scape(220,"duet/reference/art/a11/game/art/cg/cg_ch01_aurelia_catch.png") is None)
    assert eval (duo_visible_scape(1662,"duet/reference/art/a11/game/art/cg/cg_ch11_laurent_hat_brim.png")=="duet/images/greenhouse.webp")
    assert eval (duo_visible_scape(1934,"duet/images/nape.webp")=="duet/images/nape.webp")
    assert eval (duo_visible_scape(1936,"duet/images/nape.webp")=="duet/images/barber.webp")
    assert eval (duo_visible_scape(1941,"duet/images/nape.webp") is None and duo_visible_scape(1941,"duet/images/barber.webp") is None)
    assert eval (duo_visible_scape(1943,"duet/images/gate.webp")=="duet/images/gate.webp")
    assert eval (duo_stage_fx(106,"duet/reference/game/art/stage/bg_gothic_clear_window.webp")[0]=="window_light")
    assert eval (duo_stage_fx(405,"duet/reference/game/art/stage/bg_old_attic_night_lamp.png")[0]=="rain")
    assert eval (duo_stage_fx(119,"duet/reference/game/art/stage/bg_gothic_clear_window.webp")[0]=="off")

# Check the exact authored chapter 11 beats without altering story/flags.
testcase duo_memory_vfx:
    parameter reduced = [False,True]
    assert screen "main_menu" timeout 10.0
    run SetField(persistent,"iwt_reduced",reduced)
    run SetField(persistent,"iwt_part1_large",False)
    assert eval (duo_memory_fx(1628) is None and duo_memory_fx(1629)=="clock_shift" and duo_memory_fx(1630) is None)
    assert eval (duo_memory_fx(1638) is None and duo_memory_fx(1639)=="anomaly" and duo_memory_fx(1640) is None)
    assert eval (duo_memory_fx(1648) is None and duo_memory_fx(1662) is None)
    assert eval (duo_memory_fx(1629,True) is None and duo_memory_fx(1639,True) is None and duo_memory_fx(1639,False,True) is None)
    click "系統設定"
    click "即時"
    click "返回"
    click "新遊戲"
    assert screen "duo_say" timeout 10.0
    run Jump("duo_chapter_11")
    assert screen "duo_verse" timeout 10.0
    advance until eval (duo_event==1629) timeout 60.0
    assert eval (renpy.get_widget("duo_say","duo_clock_shift") is not None and renpy.get_widget("duo_say","duo_memory_anomaly") is None)
    assert eval (renpy.get_screen_variable("what",screen="duo_say").startswith("［記憶檢索異常］區段") and not duo_tags)
    keysym "K_F5"
    assert eval (iwt_duo_latest("quick") is not None) timeout 5.0
    advance until eval (duo_event==1630) timeout 10.0
    assert eval (renpy.get_widget("duo_say","duo_clock_shift") is None)
    click id "p1_rollback"
    assert eval (duo_event==1629 and renpy.get_widget("duo_say","duo_clock_shift") is not None) timeout 5.0
    click pos (600,300)
    advance until eval (duo_event==1630) timeout 10.0
    keysym "K_F9"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert eval (duo_event==1629 and renpy.get_widget("duo_say","duo_clock_shift") is not None) timeout 5.0
    advance until eval (duo_event==1639) timeout 20.0
    assert eval (renpy.get_widget("duo_say","duo_memory_anomaly") is not None and renpy.get_widget("duo_say","duo_clock_shift") is None)
    assert eval (renpy.get_screen_variable("what",screen="duo_say")=="那一整個下午呢？" and renpy.get_screen_variable("line_ink",screen="duo_say")=="#EDF1F3" and not duo_tags)
    keysym "K_h"
    assert eval (renpy.get_widget("duo_say","duo_memory_anomaly") is None and renpy.get_widget("duo_say","duo_art_return") is not None)
    click id "duo_art_return"
    assert eval (duo_event==1639 and renpy.get_widget("duo_say","duo_memory_anomaly") is not None)
    keysym "K_F5"
    assert eval (iwt_duo_latest("quick") is not None) timeout 5.0
    # Dismiss at the plate, not the previously focused art-return button.
    click pos (600,300)
    advance until eval (duo_event==1640) timeout 10.0
    assert eval (renpy.get_widget("duo_say","duo_memory_anomaly") is None)
    keysym "K_F9"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert eval (duo_event==1639 and renpy.get_widget("duo_say","duo_memory_anomaly") is not None) timeout 5.0
    advance until eval (duo_event==1649) timeout 20.0
    assert eval (renpy.get_widget("duo_say","duo_memory_anomaly") is None and renpy.get_widget("duo_say","duo_clock_shift") is None and "silver_watch_" in duo_layer)
    run MainMenu(confirm=False,save=False)

testcase duo_dos_cast:
    assert screen "main_menu" timeout 10.0
    assert eval (len(iwt_duo_staging(1510, (), "01 埃斯特・魏斯", "維拉", None)) == 3)
    assert eval (sum(1 for body,x,dim in iwt_duo_staging(1510, (), "01 埃斯特・魏斯", "維拉", None) if dim)==2)
    assert eval (not iwt_duo_staging(167, (), "01 埃斯特・魏斯", None, None))
    assert eval (not iwt_duo_staging(194, (), "奧蕾莉亞・韋伯", None, None))
    assert eval (not iwt_duo_staging(194, (), "01 埃斯特・魏斯", None, "special"))
    run SetField(persistent,"iwt_reduced",True)
    click "新遊戲"
    assert screen "duo_say" timeout 10.0
    run Jump("duo_chapter_01")
    advance until eval (duo_event==130) timeout 35.0
    assert eval iwt_part1_loadable(iwt_part1_slot("chapter",1)) timeout 5.0
    advance until eval (duo_event==194) timeout 75.0
    assert eval (len(iwt_duo_staging(duo_event, duo_tags, iwt_part1_view, None, duo_layer))==1)
    assert eval (renpy.get_widget("duo_say", "duo_dos_frame") is not None)
    assert eval iwt_part1_loadable(iwt_part1_slot("chapter",1)) timeout 5.0
    click id "p1_skip"
    assert screen "confirm" timeout 5.0
    click "取消"
    assert eval (duo_event==194 and not renpy.is_skipping())
    click id "p1_save"
    assert screen "iwt_part1_save" timeout 5.0
    click id "p1_page_10"
    assert eval (renpy.get_widget("iwt_part1_save","p1_slot_60") is not None)
    click "返回"
    run MainMenu(confirm=False,save=False)
    assert eval (renpy.get_widget("main_menu","p1_continue") is not None) timeout 5.0

testcase duo_score_route:
    assert screen "main_menu" timeout 30.0
    assert eval (renpy.music.get_loop("music") == [config.main_menu_music])
    click "系統設定"
    click "即時"
    click "返回"
    click "新遊戲"
    advance until screen "ni_goals" timeout 15.0
    assert eval (renpy.music.get_loop("music") == ["duet/ost/02.ogg"])
    assert eval (renpy.music.get_loop("iwt_room") == ["duet/sound/cue2.ogg"])
    click id "ni_goal_0"
    assert screen "duo_say" timeout 30.0
    advance until screen "ni_goals" timeout 15.0
    keysym "K_F5"
    assert eval (iwt_duo_latest("quick") is not None) timeout 5.0
    click id "ni_goal_1"
    assert screen "duo_say" timeout 30.0
    advance until screen "ni_goals" timeout 15.0
    click id "ni_goal_2"
    assert screen "duo_say" timeout 30.0
    advance until screen "ni_goals" timeout 15.0
    click id "ni_goal_3"
    assert screen "duo_say" timeout 30.0
    advance until eval (duo_event == 24) timeout 18.0
    assert eval (all(not renpy.music.get_loop(b) for b in duo_buses))
    assert eval (renpy.music.get_loop("iwt_room") == ["duet/sound/cue2.ogg"])
    keysym "K_PAGEUP"
    assert eval (duo_event == 23 and renpy.music.get_loop("music") == ["duet/ost/02.ogg"]) timeout 5.0
    advance until eval (duo_event == 55) timeout 60.0
    assert eval (renpy.music.get_loop("music") == ["duet/ost/05.ogg"])
    click id "p1_skip"
    assert screen "confirm" timeout 10.0
    click "確認"
    assert screen "iwt_part1_choices" timeout 110.0
    assert eval (duo_event == 342 and any(renpy.music.get_loop(b) == ["duet/ost/06.ogg"] for b in duo_buses)) timeout 5.0
    click id "p1_choice_0"
    assert screen "duo_say" timeout 10.0
    keysym "K_F9"
    assert screen "confirm" timeout 5.0
    click "確認"
    assert eval (len(ni_order) == 1 and renpy.music.get_loop("music") == ["duet/ost/02.ogg"]) timeout 30.0
    assert eval (renpy.music.get_loop("iwt_room") == ["duet/sound/cue2.ogg"]) timeout 5.0
    run MainMenu(confirm=False,save=False)
    assert screen "main_menu" timeout 30.0

init python:
    def duo_qa_score():
        assert sorted(set(n for e,n in duo_score)) == [0] + list(range(2,23))
        assert list(duo_score) == sorted(duo_score)
        assert len({e for e,n in duo_score}) == len(duo_score)
        assert all(renpy.loadable("duet/ost/%02d.ogg" % n) for n in range(1,23))
        for start,end,key in duo_extra_rooms:
            assert duo_extra_at(start) == duo_extra_at(end-1) == duo_stage_sounds[key][1]
            assert duo_extra_at(end) != duo_extra_at(start)
        assert all(duo_score_at(e) == 0 for e in (24,54,119,164,170,2124,3442,3549,3717))
        assert [duo_score_at(e) for e in (55,143,182,188,312,3587)] == [5,4,4,10,6,22]
        return True

testcase duo_score_map:
    assert screen "main_menu" timeout 30.0
    assert eval duo_qa_score()
