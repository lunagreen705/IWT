# 獨立比較，不將試演狀態寫入劇情。台詞與動作沿用 web/cast.js。
init python:
    iwt_profiles = (
        ("nora", "埃斯特", "E.WEISS", "#d7dfdf", "留下綠線", "冷光穿過無色的窗格，落在石地上。", "換回埃斯特，維拉的綠線還在。"),
        ("vera", "維拉", "V.STEIN", "#50da98", "換米拉說話", "我在等回信。", "姊，這本妳怎麼又借了一次？"),
        ("mila", "米拉", "M.STEIN", "#f04454", "觸碰紅框", "對方卸下心防。她臉上的笑紋絲不動。", ""),
        ("laurent", "洛朗", "T.LAURENT", "#80bbff", "告辭倒數", "聊得正投契，他低頭看了一眼懷錶。", ""),
        ("gideon", "基甸", "G.VOSS", "#ffe362", "說出真相", "他靠著管線，指間轉著一枚測壓針。", "他說中了。重影收攏，折線驟停。"),
        ("aurelia", "奧蕾莉亞", "A.WEBER", "#c387ff", "試看覆寫", "我也想和妳待在一起。", "我只想和妳待在一起。"),
    )

    def iwt_window_sheet():
        # 網頁圖僅在完整倉庫內試看。打包工具不帶入該圖。
        import os
        path = os.path.join(config.basedir, "art", "dos-cast.svg")
        if os.path.isfile(path):
            with open(path, "rb") as stream:
                return im.Data(stream.read(), "dos-cast.svg")
        return None

    iwt_cast_sheet = iwt_window_sheet()

    def iwt_cast_icon(index):
        actor=iwt_profiles[index][0]
        if iwt_character_ready(actor,"base"):
            return iwt_character_portrait(actor,"base",143)
        if iwt_cast_sheet:
            crop = (636 if index % 2 else 34, 96 + (index // 2) * 230, 120, 192)
            return Transform(iwt_cast_sheet, crop=crop)
        shade = iwt_profiles[index][3]
        return Transform(iwt_card(), matrixcolor=ColorizeMatrix("#080c10", shade), xysize=(143, 165))

    class IWTFrame(renpy.Displayable):
        def __init__(self, host, active, quiet):
            super().__init__()
            self.host, self.active, self.quiet = host, active, quiet

        def render(self, width, height, st, at):
            import math
            w, h = 1120, 176
            result = renpy.Render(w, h)
            pen = result.canvas()
            who, on = self.host, self.active
            t = 0 if self.quiet else st
            colour = iwt_profiles[who][3]
            pen.rect("#aebdc1", (1, 1, w-2, h-2), 2)
            if who == 1 or (who == 0 and on):
                pen.rect("#39b87e", (0, h-6, w, 5))
            if who == 2:
                shift = round(2 * math.sin(t*40)) if on else 0
                pen.rect("#8e2033", (3+shift, 3-shift, w-6, h-6), 6)
                pen.rect("#ff7255" if on else "#c33848", (13-shift, 13+shift, w-26, h-26), 2)
                for x in (13, w-13):
                    for y in (13, h-13):
                        for length, tone in ((11, "#a02839"), (6, "#21090e"), (3, colour)):
                            pen.rect(tone, (x-length, y-length, length*2, length*2))
            if who == 3:
                for x, y, sign in ((w-2, 2, -1), (2, h-2, 1)):
                    def point(r, j):
                        angle = math.pi * j / 48
                        return (x + sign*round(r*math.cos(angle)), y - sign*round(r*math.sin(angle)))
                    for radius in (40, 63):
                        pen.lines("#528dda", False, [point(radius, j) for j in range(25)], 2)
                    for j in range(2, 24, 2):
                        pen.line(colour, point(47,j), point(58 if j % 6 == 0 else 53,j), 2)
            if who == 4:
                for path in (((740,2),(790,2),(832,31),(815,2),(1072,2),(1117,43),(1117,2)),
                             ((1,129),(1,172),(118,172),(165,148),(148,172),(861,172),(902,144),(883,172),(1118,172))):
                    if not on:
                        pen.lines("#aa8445", False, [(x+3, y+round(3*math.sin(19*t))+(7 if y<60 else -7)) for x,y in path], 3)
                    pen.lines(colour, False, path, 5 if on else 3)
            if who == 5:
                for x in range(6,w,15):
                    for y in (1,h-19):
                        pen.rect("#a175cf", (x,y,1,18))
                for y in range(5,h,15):
                    for x in (1,w-19):
                        pen.rect("#cb813c", (x,y,18,1))
                pen.rect(colour, (11,11,w-22,h-22), 1)
                for x in (15,w-15):
                    for y in (15,h-15):
                        pen.rect("#ff943e", (x-15,y-1,30,2))
                        pen.rect("#ff943e", (x-1,y-15,2,30))
            x, y = w-78, h-48
            if who <= 1:
                length = 45 if who else 21
                if self.quiet or t % (1.6 if who else 1.2) < (1.1 if who else 0.9):
                    pen.rect(colour, (x-length,y,length,4))
            elif who == 2:
                pen.rect(colour, (x-20,y-20,20,20))
            elif who == 3:
                jump = 0 if self.quiet else max(0, 5-int((t % 1.0)*38))
                for r in (12,6):
                    pen.circle(colour, (x-10,y-10-jump), r, 2)
            elif who == 4:
                y += 0 if on else round(4*math.sin(26*t))
                pen.polygon(colour, [(x-13,y-24),(x,y),(x-26,y)])
            else:
                pen.rect("#ff9839", (x-18,y-25,9,29))
                pen.rect(colour, (x-9,y-25,9,29))
            if not self.quiet and (who in (0,1,3) or (who == 2 and on) or (who == 4 and not on)):
                renpy.redraw(self, 0.04 if who >= 2 else 0.1)
            return result

screen iwt_cast():
    tag menu
    default host = 0
    default moment = False
    default seconds = 7
    default voices = False
    default traces = ()
    default voice = "nora"
    $ profile = iwt_profiles[host]
    $ speaker = iwt_profiles[2] if host == 1 and moment else profile
    $ reset = [SetScreenVariable("moment", False), SetScreenVariable("seconds", 7)]
    $ turn = [SetScreenVariable("moment", not moment), SetScreenVariable("seconds", 7)]
    use iwt_panel("口氣試句" if voices else "主場與彩窗", "STUDY    /    01 — 06")
    key "K_r" action reset + [SetScreenVariable("traces", ()), SetScreenVariable("voice", "nora")]
    for idx, item in enumerate(iwt_profiles):
        $ chosen = voice == item[0] if voices else host == idx
        $ learned = iwt_learn(traces, item[0]) if idx else traces
        $ pick = [SetScreenVariable("traces", learned), SetScreenVariable("voice", item[0])] if voices else reset + [SetScreenVariable("host", idx)]
        key ("K_" + str(idx + 1)) action pick
        button:
            id ("cast_%d" % (idx+1))
            pos (76 + 190*idx, 98)
            xysize (178, 246)
            background Solid("#101619" if chosen else "#0b1013")
            hover_background Solid("#222b30")
            action pick
            add Transform(iwt_cast_icon(idx), alpha=(1.0 if chosen else 0.66)) xalign 0.5 ycenter 101
            text ("%02d  %s" % (idx+1, item[1])) xalign 0.5 ypos 200 size 20 color (item[3] if chosen else "#b1bfc4")
            if chosen or (voices and item[0] in traces):
                add Solid(item[3]) align (0.5, 1.0) xysize (143, 4 if chosen else 1)
    add Solid("#090c10") pos (80,365) xysize (1120,176)
    add IWTFrame(0 if voices else host, "vera" in traces if voices else moment, persistent.iwt_reduced) pos (80,365)
    if voices:
        text "01   E.WEISS    /    留下" size 21 pos (127,395)
        text iwt_stay_line(traces, voice) size 30 pos (129,452)
        text "點選角色比較同一選項。僅試讀，不會改變進度。" style "iwt_note" pos (82,576)
    else:
        key "K_t" action turn
        text speaker[2] size 22 pos (126,396)
        if host == 3 and moment:
            text ("00:00:%02d" % seconds) color profile[3] pos (928,396)
            if seconds:
                timer 1.0 repeat True action SetScreenVariable("seconds", seconds-1)
            else:
                timer 0.7 action reset
        if host == 2 and moment:
            timer 0.95 action reset
        if host == 5 and moment and not persistent.iwt_reduced:
            text "{s}我也想和妳待在一起。{/s}" pos (130,452) color "#f5904d" size 28
            text profile[6] pos (493,452) color profile[3] size 28
        else:
            text (profile[6] if moment and profile[6] else profile[5]) size 28 pos (130,452) xmaximum 896
        textbutton profile[4] id "cast_turn" style "iwt_small" pos (80,564) action turn
        text ("覆寫提案・示例文字" if host == 5 else "1～6 選主場    T 轉折    R 重設") style "iwt_note" pos (275,575)
    textbutton ("主場試演" if voices else "口氣試句") id "cast_mode" style "iwt_small" pos (841,564) action reset + [ToggleScreenVariable("voices")]
    textbutton "重設" style "iwt_small" pos (1026,564) selected False action reset + [SetScreenVariable("traces", ()), SetScreenVariable("voice", "nora")]
    key "game_menu" action ShowMenu("iwt_studies")
    text ("角色頭像已接入" if all(iwt_character_ready(a[0],"base") for a in iwt_profiles) else ("六窗為試演稿" if iwt_cast_sheet else "以無色窗示意主場色")) style "iwt_note" pos (81,662)
    textbutton "回目錄" style "iwt_small" pos (1041,652) action ShowMenu("iwt_studies")
