define lamp_font = "fonts/NotoSansMonoCJKtc-Regular.otf"

init python:
    # 每個圖集為 (檔名, 每格寬, 各格的頭像方框)。方框座標相對該格左上角。
    lamp_art = {
        "sister": (
            ("art/book.png",       512, ((54, 57, 397), (71, 58, 397), (85, 59, 397))),
            ("art/book_04_06.png", 512, ((58, 56, 397), (58, 57, 397), (58, 65, 397))),
            ("art/book_07_08.png", 627, ((78, 70, 486), (78, 72, 486))),
        ),
        "classmate": (
            ("art/scarf.png",       512, ((74, 39, 355), (84, 37, 355), (90, 41, 355))),
            ("art/scarf_04_06.png", 512, ((74, 39, 355), (74, 39, 355), (74, 39, 355))),
            ("art/scarf_07_08.png", 627, ((92, 47, 435), (92, 47, 435))),
        ),
    }
    lamp_expressions = ("平常", "遮掩", "微笑", "疑惑", "不滿", "難過", "驚訝", "沉思")
    # Preserved eight legacy indices for save/test compatibility.
    # Only matching A04 intentions are used; unmatched slots use the new base.
    lamp_roles = {"classmate":"vera", "sister":"mila"}
    lamp_formal_poses = {
        "classmate": ("base","scarf","relief","base","base","base","base","base"),
        "sister": ("base","book","courtesy","base","base","base","base","base"),
    }

    def lamp_formal_key(key, pose):
        if 0 <= pose < len(lamp_expressions):
            return lamp_formal_poses[key][pose]
        raise IndexError("Invalid IWT expression")

    def lamp_pose_caption(key, pose):
        result=lamp_expressions[pose]
        if pose and iwt_character_ready(lamp_roles[key],"base") and lamp_formal_key(key,pose)=="base":
            result += "（母圖）"
        return result

    def lamp_frame(key, pose):
        if 0 <= pose < len(lamp_expressions):
            for source, width, crops in lamp_art[key]:
                if pose < len(crops):
                    x, y, side = crops[pose]
                    left = width * pose
                    return (source, (left, 0, width, width * 2), (left + x, y, side, side))
                pose -= len(crops)
        raise IndexError("Invalid IWT expression")

    def lamp_portrait(key, pose):
        role = lamp_roles[key]
        if iwt_character_ready(role,"base"):
            return iwt_character_portrait(role,lamp_formal_key(key,pose))
        source, body, face = lamp_frame(key, pose)
        if not renpy.loadable(source):
            return Null(width=134, height=134)
        tile = Transform(source, crop=face)
        return Transform(tile, xysize=(134, 134), matrixcolor=SaturationMatrix(0.0))

    def lamp_actor(key, pose):
        role = lamp_roles[key]
        if iwt_character_ready(role,"base"):
            return iwt_character_staged(role,lamp_formal_key(key,pose),700 if key=="classmate" else 614)
        source, body, face = lamp_frame(key, pose)
        if not renpy.loadable(source):
            return Null()
        tile = Transform(source, crop=body)
        return Transform(tile, xysize=(350, 700) if key == "classmate" else (307, 614))

screen lamp_pair(older, younger):
    # 共用總監選定的拉遠取景。白天索引和頭像維持獨立尺寸。
    add lamp_actor("classmate", older) xpos 472 xanchor 0.5 ypos 32 zoom 0.84
    add lamp_actor("sister", younger) xpos 883 xanchor 0.5 ypos 113 zoom 0.79

screen lamp_sisters():
    use lamp_pair(classmate_pose, sister_pose)

define iwt_stein_actors = {2: ("classmate", "V.STEIN"), 3: ("sister", "M.STEIN")}

screen lamp_say(who, what, actor_id=None):
    $ actor, code = iwt_stein_actors.get(actor_id, (None, ""))
    $ active_pose = classmate_pose if actor_id == 2 else sister_pose
    default tools_open = False
    if tools_open:
        fixed:
            pos (435, 20)
            xysize (762, 42)
            use iwt_tools
    else:
        key "K_l" action ShowMenu("history")
        key "K_a" action Preference("auto-forward", "toggle")
        textbutton "工具" pos (976, 20) style "iwt_tool" action SetScreenVariable("tools_open", True)
        textbutton "選單" pos (1088, 20) style "iwt_tool" action ShowMenu("iwt_pause")
    if tools_open:
        textbutton "收起" pos (1088, 72) style "iwt_tool" action SetScreenVariable("tools_open", False)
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
            if actor:
                add lamp_portrait(actor, active_pose) pos (40, 28)
            add Solid("#e6e6e5") pos (208, 24) xysize (94, 36)
            text who:
                id "who"
                font lamp_font
                size 24
                color "#080808"
                outlines []
                pos (231, 24)
            text code:
                pos (322, 25)
                font lamp_font
                size 22
                color "#bbbbbb"
                outlines []
            add Solid("#777777") pos (438, 42) xysize (679, 1)
            text ("%02d" % lamp_step):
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
                slow_cps (0 if persistent.iwt_reduced else preferences.text_cps)
                color "#ffffff"
                outlines []
                line_spacing 1
                language "unicode"
            use iwt_stein_frame
