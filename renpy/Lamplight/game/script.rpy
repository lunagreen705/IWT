# 《留燈》是演出測試。人物、台詞及色彩均未定案。
# 直接從 Ren'Py 啟動這個獨立專案即可。

define config.name = "Lamplight"
define config.version = "0.1"
define config.screen_width = 1280
define config.screen_height = 720
define config.save_directory = "Lamplight-VN-ArtStudy-01"
default preferences.text_cps = 14
default lamp_face = 0
default lamp_step = 1

define student = Character("同學", screen="lamp_say")

image lamp classroom = Transform("art/classroom.png", xysize=(1280, 720))
image lamp dormitory = Transform("art/dormitory.png", xysize=(1280, 720))

# 這個短篇略過標題頁。獨立專案才需要這個標籤。
label main_menu:
    return

label start:
    call lamp_scene
    call screen lamp_finish
    if _return == "again":
        jump start
    $ renpy.quit()
    return

label lamp_scene:
    scene lamp classroom
    $ lamp_face, lamp_step = 0, 1
    student "等一下。講桌上那盞燈，能不能別關？"

    scene lamp dormitory
    $ lamp_face, lamp_step = 1, 2
    student "從我宿舍的床上，剛好能看見這扇窗。"

    $ lamp_face, lamp_step = 0, 3
    student "去年冬天，我常常讀到半夜。每次抬頭，那盞燈都還亮著。"

    # 只有劇本指定的整句變色，標點也在色彩標記內。
    $ lamp_face, lamp_step = 5, 4
    student "{color=#FFCA80}我一直以為，有人在陪我熬夜。{/color}"

    scene lamp classroom
    $ lamp_face, lamp_step = 2, 5
    student "後來才知道，教授只是老忘了關燈。"

    $ lamp_face, lamp_step = 1, 6
    student "……今天，就當我也忘了吧。"
    return
