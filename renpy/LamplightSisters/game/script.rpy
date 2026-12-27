# 兩名獨立角色。姓名、年齡、台詞與事件都還沒有定案。
define config.name = "Lamplight Sisters"
define config.version = "0.4"
define config.screen_width = 1280
define config.screen_height = 720
define config.save_directory = "Lamplight-Sisters-Study-04"
default preferences.text_cps = 14
default lamp_step = 1
default classmate_pose = 0
default sister_pose = 0

# 主角的大學同學（姊姊）與同學的妹妹。
define classmate_name = "同學"
define sister_name = "妹妹"
define classmate = Character(classmate_name, screen="lamp_say")
define sister = Character(sister_name, screen="lamp_say")
image lamp classroom = Transform("art/classroom.png", xysize=(1280, 720))

label main_menu:
    return

label start:
    call margins
    call screen lamp_finish
    if _return == "again":
        jump start
    $ renpy.quit()
    return

label margins:
    scene lamp classroom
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
