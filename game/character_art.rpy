# B62 production sprite engine. A03/A04 same-family replacement.
# No new art, no cross-version face transplant, no story or save-state changes.
init -1 python:
    from functools import lru_cache as iwt_character_cache

    def iwt_character_path(asset):
        path = iwt_catalog.get(asset)
        return path if path and renpy.loadable(path) else None

    def iwt_character_frames(actor):
        return iwt_character_registry.get(actor, {}).get("frames", {})

    def iwt_character_ready(actor, frame):
        f = iwt_character_frames(actor).get(frame)
        if not f or not iwt_character_path(f["portrait"]):
            return False
        if f["only_head"]:
            return True
        if f["body"]:
            return bool(iwt_character_path(f["body"]))
        return bool(iwt_character_path(f["patch"]) and iwt_character_ready(actor, f["parent"]))

    def iwt_character_resolve(actor, frame="base"):
        # A missing optional pose returns its own family base, never old art.
        if iwt_character_ready(actor, frame):
            return frame
        return "base" if iwt_character_ready(actor, "base") else None

    def iwt_character_patch_parts(rect):
        # Four disjoint strips EXCLUDE the patch area, even when patch alpha is 0.
        x, y, w, h = rect
        parts = [(0,0,1024,y), (0,y,x,h),
                 (x+w,y,1024-x-w,h), (0,y+h,1024,1536-y-h)]
        return tuple(r for r in parts if r[2] and r[3])

    @iwt_character_cache(maxsize=24)
    def iwt_character_raw(actor, frame):
        f = iwt_character_frames(actor)[frame]
        if f["only_head"]:
            return Null(width=1024, height=1536)
        if f["body"]:
            return iwt_character_path(f["body"])
        parent = iwt_character_raw(actor, f["parent"])
        rect = f["rect"]
        layers = []
        for x,y,w,h in iwt_character_patch_parts(rect):
            layers.extend(((x,y), Transform(parent, crop=(x,y,w,h))))
        layers.extend(((rect[0],rect[1]), iwt_character_path(f["patch"])))
        return LiveComposite((1024,1536), *layers)

    def iwt_character_portrait(actor, frame="base", size=134):
        key = iwt_character_resolve(actor,frame)
        if key is None:
            return Null(width=size,height=size)
        path = iwt_character_path(iwt_character_frames(actor)[key]["portrait"])
        return Transform(path, xysize=(size,size), matrixcolor=SaturationMatrix(0.0))

    def iwt_character_staged(actor, frame="base", height=700):
        key = iwt_character_resolve(actor,frame)
        width = int(round(height*1024/1536.))
        if key is None or iwt_character_frames(actor)[key]["only_head"]:
            return Null(width=width,height=height)
        # No stretch to old 1:2 atlas. Fixed aspect and height across each family.
        return Transform(iwt_character_raw(actor,key), xysize=(width,height))

    def iwt_character_crop(actor, frame, shot, width=690, height=405):
        key = iwt_character_resolve(actor, frame)
        if key is None or iwt_character_frames(actor)[key]["only_head"]:
            return None
        f = iwt_character_frames(actor)[key]
        h = (1536,1150,815,520)[max(0,min(3,int(shot)))]
        w = min(1024, int(width*h/height))
        x = max(0,min(1024-w,int(f["head"][0]+f["head"][2]/2-w/2)))
        return (x,0,w,h)

    def iwt_character_preview(actor, frame, shot):
        key = iwt_character_resolve(actor, frame)
        if key is None:
            return Null(width=1,height=1)
        if iwt_character_frames(actor)[key]["only_head"]:
            return iwt_character_portrait(actor,key,250)
        x,y,w,h = iwt_character_crop(actor,key,shot)
        tile=Transform(iwt_character_raw(actor,key), crop=(x,y,w,h))
        return Transform(tile, xysize=(int(round(w*405/float(h))),405))

# Native author-only comparison using EXACTLY the same displayable as game.
screen iwt_character_art_study():
    tag menu
    default actor = "vera"
    default frame = "base"
    default shot = 0
    use iwt_panel("角色立繪試看", "B62    /    A03 + A04")
    hbox:
        pos (75,99)
        spacing 10
        for key, person in iwt_character_registry.items():
            textbutton person["name"] id ("char_actor_"+key) style "iwt_small" xsize 177 selected (actor==key) action [SetScreenVariable("actor",key), SetScreenVariable("frame","base")]
    add Solid("#142024") pos (78,162) xysize (700,432)
    if actor == "nora":
        add iwt_character_portrait(actor,frame,250) xcenter 428 ypos 247
    else:
        add iwt_character_preview(actor,frame,shot) xcenter 428 ypos 175
    text "同組切換 · 腳底與原畫布固定" style "iwt_note" pos (815,166)
    vbox:
        pos (815,205)
        spacing 8
        for key, item in iwt_character_frames(actor).items():
            textbutton item["title"] id ("char_frame_"+key) style "iwt_small" xsize 385 selected (frame==key) action SetScreenVariable("frame",key)
    if actor != "nora":
        hbox:
            pos (78,602)
            spacing 8
            for i, name in enumerate(("全身","中景","半身","近景裁切")):
                textbutton name id ("char_shot_"+str(i)) style "iwt_small" selected (shot==i) xsize 168 action SetScreenVariable("shot",i)
    else:
        text "埃斯特：正篇只顯示灰階頭像，不使用全身立繪。" style "iwt_note" pos (78,610)
    if iwt_character_resolve(actor,frame) != frame:
        text "缺件：同組母圖或空白保護" style "iwt_note" pos (815,527)
    add Solid("#c5c9c7") pos (815,555) xysize (136,136)
    add iwt_character_portrait(actor,frame) pos (816,556)
    textbutton "回目錄" id "char_back" style "iwt_small" pos (1041,652) action ShowMenu("iwt_studies")
    key "game_menu" action ShowMenu("iwt_studies")
