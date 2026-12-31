# 同一儲存空間。保留 0.8 的手動槽位，快速與自動各用自己的環狀佇列。
init python:
    def iwt_begin(mode):
        store.iwt_mode = mode
        store.iwt_current_card = None
        store.iwt_day_waited = None
        store._autosave = (mode == "story")
        store.iwt_epoch = renpy.get_game_runtime()
        store.iwt_times = ()
        store.iwt_last_auto = None
        store.iwt_page = 0
        store.iwt_preview = False
        preferences.afm_enable = False
        preferences.skip_unseen = False

    def iwt_timepoint(stage):
        # Ren'Py 計時只算劇情互動，不含選單。不可用來替代真人盲測。
        elapsed = max(0, int(renpy.get_game_runtime() - iwt_epoch))
        if stage not in dict(iwt_times):
            store.iwt_times = iwt_times + ((stage, elapsed),)

    def iwt_duration(seconds):
        return "%02d:%02d" % divmod(int(seconds), 60)

    def iwt_checkpoint(mark):
        if (iwt_mode != "story" or not _autosave or iwt_last_auto == mark
                or renpy.is_skipping() or renpy.in_rollback() or main_menu):
            return
        store.iwt_last_auto = mark
        renpy.force_autosave(take_screenshot=True, block=True)

    def iwt_add_metadata(data):
        data["iwt_format"] = iwt_save_format
        data["iwt_page"] = iwt_page
        data["iwt_phase"] = iwt_phase
        if iwt_mode == "part1":
            data["iwt_part1_format"] = 1
            data["iwt_part1_revision"] = iwt_part1_save_revision

    config.save_json_callbacks.append(iwt_add_metadata)

    def iwt_compatible(info):
        if not info or "iwt_part1_format" in info:
            return False
        if "iwt_format" in info:
            return info["iwt_format"] == 1
        return info.get("_version") == "0.8-study"

    def iwt_import_08(n):
        # 僅由 0.8 手動欄的明確讀取動作執行。沿用引擎對存檔的來源檢查。
        try:
            data = renpy.get_save_data("1-%d" % n)
        except Exception as exc:
            renpy.log("IWT | legacy | " + str(exc))
            renpy.notify("無法讀取舊存檔，原檔已保留。")
            return
        if not data:
            return
        title = data.get("save_name", "")
        anchor = iwt_resume_label(title)
        if not anchor or data.get("iwt_mode", "story") != "story":
            renpy.notify("無法辨認舊版閱讀位置，原檔已保留。")
            return
        iwt_begin("story")
        store.iwt_host = 0
        store.save_name = title
        store.iwt_anchor = anchor
        store.iwt_traces = tuple(data.get("iwt_traces", ()))
        store.iwt_clues = tuple(data.get("iwt_clues", ()))
        store.iwt_location = data.get("iwt_location", "04-B")
        store.iwt_event = data.get("iwt_event", None)
        store.iwt_phase = data.get("iwt_phase", "開場")
        store.iwt_motif = data.get("iwt_motif", None)
        store.iwt_problem = data.get("iwt_problem", "")
        store._history_list = []
        renpy.jump_out_of_context("iwt_upgraded")

    def iwt_load_action(n, page, info):
        if page == 1 and info and info.get("_version") == "0.8-study":
            upgrade = Function(iwt_import_08, n)
            return upgrade if main_menu else Confirm(layout.LOADING, upgrade)
        return FileLoad(n, page=page)

    def iwt_quick_loadable():
        return FileLoadable(1, page="quick") and iwt_compatible(FileJson(1, page="quick"))

    def iwt_restore():
        store._autosave = iwt_mode == "story"
        preferences.afm_enable = False
        preferences.skip_unseen = False
        if iwt_mode == "part1":
            # Prototype restore callback must never replace the Part 1 soundscape.
            store.iwt_audio_pending = False
            store.iwt_part1_restore_pending = True
            return
        if iwt_event:
            page = int(save_name.split()[1]) if save_name.startswith("開場 ") else iwt_page
            iwt_set_page(page, restore=True)
        store.iwt_audio_pending = True

    # 舊包重新編譯後，敘述位置 ID 可能變化。只允許回到已知頁面。
    def iwt_resume_label(title):
        if title.startswith("開場 "):
            parts = title.split()
            if len(parts) > 1 and parts[1].isdigit() and 1 <= int(parts[1]) <= 72:
                return "iwt_page_%02d" % int(parts[1])
        return {
            "第一章 ／ 扉頁": "iwt_resume_chapter",
            "白天 ／ 借閱索引": "iwt_day",
            "白天 ／ 維拉": "iwt_resume_vera",
            "黃昏 ／ 圖紙檢索": "iwt_lookup",
            "黃昏 ／ 檢索結果": "iwt_resume_result",
            "深夜 ／ 舊翼": "iwt_night",
            "深夜 ／ 圖紙對照": "iwt_resume_overlay",
            "深夜 ／ 借閱卡背面": "iwt_recall",
            "深夜 ／ 回想": "iwt_resume_memory",
            "翌晨 ／ 隨身筆記": "iwt_morning",
            "試玩結束": "iwt_resume_end",
        }.get(title)

label iwt_upgraded:
    scene iwt dark
    $ renpy.block_rollback()
    $ iwt_restore()
    jump expression iwt_anchor

label iwt_recover:
    $ renpy.execute_default_statement()
    $ main_menu = False
    $ renpy.block_rollback()
    $ iwt_anchor = iwt_resume_label(save_name)
    if iwt_anchor is None:
        $ renpy.notify("這份存檔沒有可還原的閱讀位置，原檔已保留。")
        return
    $ iwt_restore()
    jump expression iwt_anchor

screen iwt_storage_keys():
    if iwt_mode == "story":
        key "K_F5" action QuickSave("已快速存檔")
        if iwt_quick_loadable():
            key "K_F9" action QuickLoad()
        else:
            key "K_F9" action Notify("沒有可讀取的快速存檔。")

screen iwt_auto_point(mark):
    if iwt_mode == "story" and iwt_last_auto != mark:
        timer 0.25 action Function(iwt_checkpoint, mark, _update_screens=False)

screen iwt_files(saving):
    default tab = 1
    use iwt_panel("儲存進度" if saving else "讀取進度", "SAVE" if saving else "LOAD")
    text ("選擇儲存位置" if saving else "選擇讀取位置") pos (78, 100) size 30
    if not saving:
        hbox:
            pos (636, 93)
            spacing 12
            for key, caption in ((1, "手動"), ("quick", "快速"), ("auto", "自動")):
                textbutton caption style "iwt_small" selected (tab == key) action SetLocalVariable("tab", key)
    else:
        text "快速與自動存檔另頁保存" style "iwt_note" xanchor 1.0 pos (1202, 108)
    grid 2 3:
        pos (78, 159)
        spacing 16
        for n in range(1, 7):
            $ info = FileJson(n, page=tab)
            $ occupied = FileLoadable(n, page=tab)
            $ compatible = occupied and iwt_compatible(info)
            $ task = FileSave(n, page=1, action=Notify("已儲存至 %02d" % n)) if saving else iwt_load_action(n, tab, info)
            fixed:
                xysize (554, 136)
                button:
                    id ("slot_%d" % n)
                    action task
                    sensitive ((saving and (not occupied or compatible)) or compatible)
                    padding (0, 0)
                    xysize (554, 136)
                    background Solid("#151b1f")
                    hover_background Solid("#324047")
                    insensitive_background Solid("#111619")
                    add Solid("#070a0c") pos (14, 14) xysize (192, 108)
                    if occupied:
                        add FileScreenshot(n, page=tab) pos (14, 14) xysize (192, 108)
                    else:
                        text "—" color "#758186" pos (98, 50)
                    text ("%02d" % n) size 20 pos (227, 12) color "#bcc9cb"
                    if info:
                        text info.get("_version", "") size 17 color "#aeb9bb" pos (274, 15)
                    text (FileSaveName(n, empty="空白", page=tab) if compatible or not occupied else "版本不相容") size 21 pos (227, 49) xmaximum 316 substitute False
                    text FileTime(n, format="%Y-%m-%d   %H:%M", page=tab) style "iwt_note" pos (227, 94)
                if occupied and not saving:
                    textbutton "刪除":
                        id ("delete_%d" % n)
                        action FileDelete(n, page=tab)
                        pos (454, 86)
                        xysize (88, 42)
                        background Solid("#242c30")
                        hover_background Solid("#78323e")
                        text_size 19
                        text_xalign 0.5
                        text_yalign 0.5
    if not saving and not any(FileLoadable(n, page=tab) for n in range(1, 7)):
        text "這一頁還沒有存檔。" style "iwt_note" xanchor 1.0 pos (1202, 603)
    use iwt_back
