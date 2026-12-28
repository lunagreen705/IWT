# 聲音由 iwt_enter 觸發。場景是 master 層的單一組合圖，文字與選單留在 screens。
transform iwt_push:
    align (0.64, 0.50)
    zoom 1.0
    ease 5.0 zoom 1.03

transform iwt_blink:
    alpha 1.0
    pause 0.55
    alpha 0.0
    pause 0.45
    repeat

image iwt_cursor = At(Text("_", font=lamp_font, size=32, color="#ffffff"), iwt_blink)

init python:
    iwt_plates = {
        "op02_room": "bg_04b_room",
        "op03_corridor": "bg_corridor",
        "op04_window": "cg_clear_window",
        "op05_return": "bg_corridor",
    }

    # 04-B 獨立鏡次。頁次、素材 ID、場景不透明度、淡接秒數、推鏡。
    iwt_shots = {
        20: ("bg_04b_room", 0.46, 0.45, False),
        21: ("bg_corridor", 0.49, 0.40, False),
        22: ("bg_boiler_view", 0.41, 0.42, False),
        38: ("bg_corridor", 0.49, 0.48, True),
        54: ("bg_arch", 0.49, 0.55, False),
        55: ("cg_clear_window", 0.35, 0.85, False),
        68: ("bg_arch", 0.49, 0.62, False),
        70: ("bg_threshold", 0.51, 0.44, False),
    }

    def iwt_shot(page, event, preview):
        if preview:
            start = max((p for p in iwt_shots if p <= page), default=0)
            if start:
                return start, iwt_shots[start]
        if event in iwt_plates:
            start = {"op02_room":20, "op03_corridor":38, "op04_window":54, "op05_return":68}[event]
            return start, (iwt_plates[event], 0.30, iwt_shots[start][2], start == 38)
        return 1, (None, 1.0, 0.0, False)

    def iwt_set_page(page, restore=False):
        store.iwt_page = page
        start, (asset, opacity, fade, push) = iwt_shot(page, iwt_event, iwt_preview)
        if not restore and page != start:
            return
        moving = not (restore or persistent.iwt_reduced or renpy.is_skipping() or renpy.in_rollback())
        layers = [Solid("#000000" if not asset else "#080909")]
        if asset:
            art = iwt_media(asset, preview=iwt_preview)
            if art:
                picture = Transform(art, xysize=(1280, 720), alpha=opacity)
                if push and moving:
                    picture = At(picture, iwt_push)
                layers.append(picture)
            elif asset == "cg_clear_window":
                layers.append(Transform(iwt_card(), alpha=0.23, zoom=1.15, align=(0.5, 0.42)))
        renpy.show("iwt_env", what=Fixed(*layers, xysize=(1280, 720)))
        if moving and fade:
            renpy.transition(Dissolve(fade), layer="master")

    def iwt_enter(event):
        store.iwt_event = event
        iwt_audio(event)
        iwt_remember_event(event)
