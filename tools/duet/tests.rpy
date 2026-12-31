# Load only into an isolated rehearsal test copy, after packaging.
testcase duo_review:
    parameter route = [0,1]
    assert screen "main_menu" timeout 10.0
    click "系統設定"
    click "即時"
    click "返回"
    click id "p1_main_start"
    advance until screen "ni_goals" timeout 15.0
    screenshot ("ni_goals_"+str(route))
    click id "ni_goal_2"
    assert screen "duo_say" timeout 6.0
    advance until screen "ni_goals" timeout 15.0
    assert eval (ni_order == (2,) and renpy.get_widget("ni_goals","ni_goal_2") is None)
    keysym "K_F5"
    assert eval iwt_part1_loadable(iwt_part1_slot("quick")) timeout 5.0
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
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==0 and duo_ch==1)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"1")
    screenshot ("tea_"+str(route))
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==1 and duo_ch==2)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"2")
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==2 and duo_ch==3)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"3")
    click id "p1_skip"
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
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==4 and duo_ch==6)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"5")
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==5 and duo_ch==9)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"6")
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==6 and duo_ch==10)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"7")
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==7 and duo_ch==11)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"8")
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==8 and duo_ch==15)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"9")
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==9 and duo_ch==16)
    assert eval (len(renpy.get_screen_variable("items",screen="iwt_part1_choices"))==3 and len(iwt_part1_stains)==5 and len(iwt_part1_reverse_marks)==4)
    screenshot ("three_"+str(route))
    keysym "K_F5"
    pause 0.6
    keysym "K_c"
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
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==10 and duo_ch==17)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"17")
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==11 and duo_ch==18)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"18")
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==12 and duo_ch==19)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"19")
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==13 and duo_ch==20)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"20")
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==14 and duo_ch==22)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"22")
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==15 and duo_ch==23)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"23")
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==16 and duo_ch==25)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"25")
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==17 and duo_ch==26)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"26")
    click id "p1_skip"
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==18 and duo_ch==27)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"27")
    click id "p1_skip"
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
    assert screen "iwt_part1_choices" timeout 85.0
    assert eval (len(duo_tags)==20 and duo_ch==29)
    click id ("p1_choice_"+str(route))
    assert screen "duo_say" timeout 6.0
    assert eval (duo_tags[-1]=="AB"[route]+"29")
    click id "p1_skip"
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
