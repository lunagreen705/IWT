define lamp_font = "fonts/NotoSansMonoCJKtc-Regular.otf"

init python:
    # 每張原稿各有三格。座標為頭像的左上角和正方形邊長。
    lamp_art = {
        "sister": ("art/book.png", ((54, 57, 397), (583, 58, 397), (1109, 59, 397))),
        "classmate": ("art/scarf.png", ((74, 39, 355), (596, 37, 355), (1114, 41, 355))),
    }

    def lamp_portrait(key, pose):
        source, coords = lamp_art[key]
        x, y, side = coords[pose]
        tile = Transform(source, crop=(x, y, side, side))
        return Transform(tile, xysize=(134, 134), matrixcolor=SaturationMatrix(0.0))

    def lamp_actor(key, pose):
        source = lamp_art[key][0]
        tile = Transform(source, crop=(512 * pose, 0, 512, 1024))
        return Transform(tile, xysize=(350, 700) if key == "classmate" else (307, 614))

screen lamp_sisters():
    # 讓兩人側看的視線朝向彼此。
    add lamp_actor("classmate", classmate_pose) xpos 436 xanchor 0.5 ypos 8
    add lamp_actor("sister", sister_pose) xpos 836 xanchor 0.5 ypos 79

screen lamp_say(who, what):
    use lamp_sisters
    $ actor = "classmate" if who == classmate_name else "sister"
    $ active_pose = classmate_pose if actor == "classmate" else sister_pose
    window:
        id "window"
        pos (0, 532)
        xysize (1280, 188)
        padding (0, 0)
        margin (0, 0)
        background Solid("#060707")
        fixed:
            add Solid("#e1e1e1") pos (0, 0) xysize (1280, 2)
            add Solid("#a0a0a0") pos (0, 5) xysize (1280, 1)
            add Solid("#c2c2c2") pos (36, 24) xysize (142, 142)
            add Solid("#080808") pos (37, 25) xysize (140, 140)
            add lamp_portrait(actor, active_pose) pos (40, 28)
            add Solid("#e6e6e5") pos (208, 24) xysize (94, 36)
            text who:
                id "who"
                font lamp_font
                size 24
                color "#080808"
                outlines []
                align (0.0, 0.0)
                pos (231, 24)
            add Solid("#777777") pos (322, 42) xysize (795, 1)
            text ("%02d / 07" % lamp_step):
                pos (1140, 24)
                font lamp_font
                size 23
                color "#e1e1e1"
                outlines []
            text ">":
                pos (208, 78)
                font lamp_font
                size 32
                color "#aaaaaa"
                outlines []
            text what:
                id "what"
                pos (246, 78)
                xmaximum 971
                font lamp_font
                size 32
                slow_cps 14
                color "#ffffff"
                outlines []
                line_spacing 1
                language "unicode"

screen lamp_finish():
    modal True
    use lamp_sisters
    add Solid("#060707") pos (0, 532) xysize (1280, 188)
    add Solid("#dddddd") pos (0, 532) xysize (1280, 2)
    hbox:
        align (0.5, 0.90)
        spacing 32
        for caption, result in (("重讀", "again"), ("離開", "exit")):
            textbutton caption:
                padding (48, 12)
                text_font lamp_font
                text_size 29
                text_color "#f4f4f4"
                text_hover_color "#040404"
                background Solid("#222222")
                hover_background Solid("#eaeaea")
                action Return(result)
