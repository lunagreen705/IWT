# I Wonder, Too ｜ 我也想知道
# 主線與獨立試演。0.1～0.4 舊試作已保留在 Git 歷史，現行存檔位置不變。
define config.name = "我也想知道 ／ I Wonder, Too"
define config.version = "0.11-study"
define config.screen_width = 1280
define config.screen_height = 720
define config.save_directory = "IWT-Archive-08"
default preferences.text_cps = 14
default lamp_step = 1
default classmate_pose = 0
default sister_pose = 0

define iwt_voice = Character(None, screen="iwt_read", ctc=ConditionSwitch("iwt_page == 1 and not persistent.iwt_reduced", "iwt_cursor", "True", Null()))
define classmate_name = "維拉"
define sister_name = "米拉"

transform iwt_stein_blink:
    alpha 1.0
    linear 0.75 alpha 0.24
    linear 0.75 alpha 1.0
    repeat

# 文字顯示完畢才交給引擎顯示翻頁游標。
define iwt_green_mark = Transform(Solid("#60db9f"), xysize=(43, 4))
define iwt_green_turn = ConditionSwitch("persistent.iwt_reduced", iwt_green_mark, "True", At(iwt_green_mark, iwt_stein_blink))
define iwt_red_turn = Transform(Solid("#ee3f50"), xysize=(20, 20))
define iwt_stein_turn = ConditionSwitch("iwt_host == 2", iwt_green_turn, "iwt_host == 3", iwt_red_turn, "True", Null())
define classmate = Character(classmate_name, screen="lamp_say", show_actor_id=2, ctc=iwt_stein_turn)
define sister = Character(sister_name, screen="lamp_say", show_actor_id=3, ctc=iwt_stein_turn)
image lamp classroom = Transform(iwt_media("bg_classroom") or Solid("#080909"), xysize=(1280, 720))
image iwt dark = Solid("#080909")

label start:
    $ iwt_begin("story")
    $ iwt_host = 0
    $ iwt_clues, iwt_traces = (), ()
    scene iwt dark
    jump iwt_opening

label iwt_read_study:
    $ iwt_begin("demo")
    scene iwt dark
    jump iwt_opening

label iwt_camera_study:
    $ iwt_begin("demo")
    $ iwt_preview = True
    scene iwt dark
    jump iwt_opening

label iwt_duo:
    $ iwt_begin("demo")
    $ save_name = "試演 ／ 頁邊"
    call margins from iwt_duo_end
    return

label iwt_faces:
    $ iwt_begin("demo")
    call screen iwt_expressions
    return

label iwt_search_study:
    $ iwt_begin("demo")
    scene iwt dark
    jump iwt_day

screen iwt_read(who, what):
    $ motif = iwt_motif if persistent.iwt_geometry and not persistent.iwt_reduced else None
    $ terminal = iwt_motif == "terminal"
    $ positioned = motif in ("seek", "rise")
    $ left, top = (137, 274) if motif == "seek" else ((132, 375) if motif == "rise" else (128, 207))
    if terminal:
        $ left, top = 84, 62
    else:
        text ("IWT   /   OPENING   01     " + iwt_location) font lamp_font size 23 color "#b7bcbf" pos (84, 51)
        add Solid("#606467") pos (84, 100) xysize (1112, 1)
        text ">" font lamp_font size 30 color "#a1a9a6" pos (82, top + (22 if positioned else 2))
    if positioned:
        use iwt_ink(motif)
    window:
        id "window"
        pos (left, top)
        xysize (1040, 310)
        padding (0, 0)
        margin (0, 0)
        background None
        text what:
            id "what"
            font lamp_font
            size (54 if motif == "rise" else 32)
            xmaximum 1030
            line_spacing (0 if positioned else 12)
            color iwt_ink_colors.get(iwt_motif, "#ffffff")
            slow_cps (0 if persistent.iwt_reduced else preferences.text_cps)
            language "unicode"
            outlines []
    if iwt_page in (8, 20, 38, 54, 68):
        use iwt_auto_point(iwt_page)
    use iwt_read_controls

screen iwt_chapter_one():
    modal True
    use iwt_storage_keys
    use iwt_auto_point("chapter")
    add Solid("#080909")
    add iwt_card() xalign 0.5 ypos 31
    text "第一章" font lamp_font size 34 color "#eeeeee" xalign 0.5 ypos 496
    if iwt_mode == "story":
        key "game_menu" action ShowMenu("iwt_pause")
        textbutton "選單" pos (1041, 32) style "iwt_small" action ShowMenu("iwt_pause")
        text "接下來是獨立的玩法試段。" xalign 0.5 ypos 560 style "iwt_note"
        hbox:
            xalign 0.5
            ypos 618
            spacing 16
            textbutton "進入試玩" style "iwt_small" action Return("day")
            textbutton "回主選單" style "iwt_small" action Return("end")
    else:
        textbutton "回主選單" xalign 0.5 ypos 605 style "iwt_small" action Return("end")
        key "dismiss" action Return("end")

label margins:
    scene lamp classroom
    show screen lamp_sisters
    # 句次、姊姊表情、妹妹表情。0 為平常，1 為遮掩，2 為笑。
    $ lamp_step, classmate_pose, sister_pose = 1, 0, 0
    sister "姊，這本妳怎麼又借了一次？"

    $ lamp_step, classmate_pose, sister_pose = 2, 2, 0
    classmate "我在等回信。"

    $ lamp_step, classmate_pose, sister_pose = 3, 0, 0
    sister "……在書裡？"

    $ lamp_step, classmate_pose, sister_pose = 4, 0, 1
    classmate "有人在這裡寫了「胡說」。我就在旁邊問，哪裡胡說？"

    $ lamp_step, classmate_pose, sister_pose = 5, 1, 1
    sister "妳把書倒過來看。"

    $ lamp_step, classmate_pose, sister_pose = 6, 1, 0
    classmate "……寫這麼小，誰看得見啊？"

    $ lamp_step, classmate_pose, sister_pose = 7, 2, 2
    sister "{color=#FFCA80}那妳下次多留一點空白給我嘛。{/color}"
    return
