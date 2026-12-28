# 僅取清單核准的路徑。未交的素材繼續使用靜音或暗底。
init python:
    def iwt_media(asset, preview=False):
        path = iwt_catalog.get(asset)
        if preview and (iwt_mode == "demo" or main_menu):
            path = iwt_studies_art.get(asset, path)
        if path and renpy.loadable(path):
            return path
        if asset:
            renpy.log("IWT | fallback | " + asset)
        return None

    def iwt_preview_available():
        return all(renpy.loadable(iwt_studies_art.get(data[0]) or iwt_catalog.get(data[0]) or "_absent_")
                   for data in iwt_shots.values())

    def iwt_card():
        return iwt_media("window_card") or Null(width=400, height=460)

    def iwt_has_audio():
        return any(k.startswith(("amb_", "sfx_", "bgm_")) and renpy.loadable(p)
                   for k, p in iwt_catalog.items())
