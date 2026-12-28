# 僅複製到暫存專案。內建 test 固定虛擬解析度，另用一般啟動測物理視窗。
label splashscreen:
    $ iwt_begin("demo")
    scene iwt dark
    python:
        for dimensions, screen_name in (((896, 504), "preferences"), ((672, 504), "iwt_overlay")):
            renpy.set_physical_size(dimensions)
            renpy.show_screen(screen_name)
            renpy.pause(0.6, hard=True)
            actual = renpy.get_physical_size()
            print("IWT | physical |", dimensions, actual, flush=True)
            if actual != dimensions or not renpy.get_screen(screen_name):
                renpy.quit(status=1)
            renpy.screenshot(str(config.basedir) + "/" + screen_name + ".png")
            renpy.hide_screen(screen_name)
        renpy.show_screen("preferences")
        for choice in ("fullscreen", "window"):
            renpy.run(Preference("display", choice))
            renpy.pause(0.8, hard=True)
            print("IWT | display |", choice, preferences.fullscreen, renpy.get_physical_size(), flush=True)
            if preferences.fullscreen != (choice == "fullscreen"):
                renpy.quit(status=1)
    $ renpy.quit()
    return
