default ni_old = False
default ni_order = ()
default ni_pose = (60, -30, 12)
default ni_registered = False

screen ni_goals(goals):
    modal True
    on "show" action Function(iwt_part1_stop_fast_skip, _update_screens=False)
    add Solid("#000")
    text "> 國立高等工業預科學院｜中央教務終端 04-B" pos (84, 65) size 30
    text "> 項目：寄宿生學期分流志願填報" pos (84, 115) size 30
    text "> 請依標準清單輸入您的預計去向：_" pos (84, 165) size 30
    vbox:
        pos (104, 253)
        spacing 12
        for i, goal in enumerate(goals):
            if i not in ni_order:
                key ("K_"+str(i+1)) action [Function(duo_play_detail, "confirm", _update_screens=False), Return(i)]
                textbutton (">  %d  %s" % (i+1, goal)):
                    id ("ni_goal_" + str(i))
                    action [Function(duo_play_detail, "confirm", _update_screens=False), Return(i)]
                    style "iwt_p1_choice"
                    text_size 30
    text "按編號 1–4 或點選志願" pos (104,599) size 18 color "#A9B2B9" font lamp_font
    add Solid("#090f14") pos (0,640) xysize (1280,80)
    use iwt_part1_controls(choosing=True, investigation=True)

screen ni_erase(goal):
    modal True
    default count = len(goal)
    add Solid("#000")
    text "> 國立高等工業預科學院｜中央教務終端 04-B" pos (84, 65) size 30
    text "> 項目：寄宿生學期分流志願填報" pos (84, 115) size 30
    text ("> 請依標準清單輸入您的預計去向：" + goal[:count] + "_") pos (84, 165) size 30
    if iwt_part1_motion_quiet():
        timer 0.03 action Return(True)
    else:
        timer 0.10 repeat True action If(count > 0, SetScreenVariable("count",count-1), Return(True))
    key "dismiss" action Return(True)

init python:
    def ni_drop(drags, drop):
        d = drags[0]
        return (int(d.x)-260, int(d.y)-135, ni_pose[2])

    def ni_bound(pose):
        return tuple(max(-lim, min(lim, int(value))) for value,lim in zip(pose,(120,60,18)))

screen ni_plan(ink, revised):
    add Transform("duet/plans/w17_now.png" if revised else "duet/plans/w17_old.png", xysize=(760,428)) ypos -34

screen ni_register():
    modal True
    on "show" action Function(iwt_part1_stop_fast_skip, _update_screens=False)
    $ dx, dy, angle = ni_pose
    $ aligned = abs(dx) <= 4 and abs(dy) <= 4 and angle == 0
    add Solid("#f1ebde")
    for x in range(40,1250,30):
        add Solid("#ddd9ce") pos (x,95) xysize (1,438)
    for y in range(95,534,30):
        add Solid("#ddd9ce") pos (40,y) xysize (1200,1)
    text "W-17    /    圖紙定位     ·     雙圖對照" color "#182932" pos (62,35) size 22
    text "舊圖" color "#a4431d" pos (856,36) size 22
    text "現行圖" color "#144b64" pos (943,36) size 22
    text ("Δ  %+d°" % angle) color "#182932" pos (1086,36) size 22
    fixed:
        pos (260,135)
        xysize (760,360)
        use ni_plan("#144b64" if ni_old else "#a4431d",ni_old)
    drag:
        id "ni_paper"
        drag_name ("sheet_%s_%s_%s_%s" % (ni_pose + (ni_old,)))
        pos (260+dx,135+dy)
        xysize (760,360)
        droppable False
        dragged ni_drop
        drag_offscreen False
        drag_handle (0,0,760,360)
        fixed:
            xysize (760,360)
            fixed:
                xysize (760,360)
                at Transform(rotate=angle,rotate_pad=True,align=(0.5,0.5),alpha=0.79)
                use ni_plan("#a4431d" if ni_old else "#144b64",not ni_old)
    text ("已對齊，可定位" if aligned else "請對齊兩處地標") pos (621,38) size 19 color "#182932"
    text "拖曳或方向鍵平移    ·    Q / E 旋轉    ·    煙囪與主樓梯重合後定位" color "#182932" pos (66,535) size 20
    hbox:
        pos (64,575)
        spacing 11
        for label_, hot, shift in (("左","K_LEFT",(-5,0,0)),("右","K_RIGHT",(5,0,0)),("上","K_UP",(0,-5,0)),("下","K_DOWN",(0,5,0)),("左轉","K_q",(0,0,-3)),("右轉","K_e",(0,0,3))):
            $ delta = (dx+shift[0],dy+shift[1],angle+shift[2])
            key hot action Return(delta)
            textbutton label_ id ("ni_"+hot) style "iwt_p1_tool" action Return(delta)
        textbutton ("操作舊圖" if ni_old else "操作現行圖") id "ni_swap" style "iwt_p1_tool" xsize 148 action Return("swap")
        textbutton "重置" style "iwt_p1_tool" action [Function(duo_play_detail, "back", _update_screens=False), Return((60,-30,12))]
        textbutton "定位" id "ni_lock" style "iwt_p1_tool" action Return("lock") sensitive aligned
    add Solid("#090f14") pos (0,640) xysize (1280,80)
    use iwt_part1_controls(choosing=True, investigation=True)

label ni_align:
    $ ni_pose = (60,-30,12)
    $ ni_registered = False
    $ ni_old = False
    while not ni_registered:
        call screen ni_register
        if _return == "lock":
            $ ni_pose = (0,0,0)
            $ ni_registered = True
        elif _return == "swap":
            $ ni_old = not ni_old
            $ ni_pose = tuple(-v for v in ni_pose)
        else:
            $ ni_pose = ni_bound(_return)
    return
