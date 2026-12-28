init python:
    iwt_plates = {
        "op02_room": "bg_04b_room",
        "op03_corridor": "bg_corridor",
        "op04_window": "cg_clear_window",
        "op05_return": "bg_corridor",
    }

    def iwt_plate(event):
        asset = iwt_plates.get(event)
        if asset:
            path = "/".join(("art", "stage", asset + ".png"))
            if renpy.loadable(path):
                return path
        return None

    def iwt_enter(event):
        store.iwt_event = event
        if event in iwt_plates and not iwt_plate(event):
            renpy.log("IWT | fallback | " + iwt_plates[event])
        iwt_audio(event)

screen iwt_backdrop(event):
    $ plate = iwt_plate(event)
    if plate:
        add plate xysize (1280, 720)
        add Solid("#040708b2")
    elif event == "op04_window":
        add Transform("art/ink/clear-window.png", alpha=0.23, zoom=1.15) align (0.5, 0.42)
    elif event in ("op01_terminal", "op01_error09"):
        add Solid("#000000")

screen iwt_read_controls():
    text "點擊或按空白鍵繼續" style "iwt_note" pos (84, 632)
    hbox:
        pos (638, 619)
        spacing 16
        textbutton "回退" style "iwt_small" action Rollback()
        if iwt_mode == "story":
            textbutton "存檔" style "iwt_small" action ShowMenu("save")
        else:
            textbutton "回主選單" style "iwt_small" action MainMenu(confirm=False, save=False)
        textbutton "選單" style "iwt_small" action ShowMenu("iwt_pause")
