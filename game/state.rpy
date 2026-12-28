# 劇情資料隨存檔與回退移動。閱讀偏好獨立於各存檔。
default iwt_mode = "story"
default iwt_phase = "開場"
default iwt_clues = ()
default iwt_traces = ()
default iwt_event = None
default persistent.iwt_geometry = True
default persistent.iwt_reduced = False

define _game_menu_screen = "iwt_pause"
define config.thumbnail_width = 192
define config.thumbnail_height = 108
define config.has_autosave = False
define config.has_quicksave = False
define config.check_conflicting_properties = True
define build.name = "IWT"

# 僅發行遊戲資源，歷版、網頁、內部資料與測試都不進入桌面版。
init python:
    for folder in ("art", "docs", "renpy", "tools", "vendor", "web", "writing", "local"):
        build.classify(folder + "/**", None)
    build.classify("*.md", None)
    build.classify("game/story/**", None)
    build.classify("game/**.rpy", None)
    build.classify("game/**.rpyc", "all")

    def iwt_question(message):
        return {
            layout.OVERWRITE_SAVE: "這一格已有紀錄。要覆寫嗎？",
            layout.LOADING: "讀檔會放棄尚未儲存的進度。要繼續嗎？",
            layout.MAIN_MENU: "回主選單會放棄尚未儲存的進度。要繼續嗎？",
            layout.QUIT: "確定要關閉終端嗎？" if main_menu else "確定要離開遊戲嗎？尚未儲存的進度將會消失。",
        }.get(message, message)
