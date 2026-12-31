# 本機已讀紀錄。試演、重播及存檔還原不補寫完成紀錄。
default persistent.iwt_seen = ()

init python:
    def iwt_remember(*keys):
        if iwt_mode != "story":
            return
        prior = persistent.iwt_seen or ()
        added = tuple(k for k in keys if k and k not in prior)
        if added:
            persistent.iwt_seen = prior + added
            renpy.save_persistent()

    def iwt_remember_event(cue):
        art = iwt_plates.get(cue)
        bgm = iwt_cues.get(cue, (None,))[0]
        for asset in (art, bgm):
            if asset and asset.startswith(("cg_", "bgm_")) and iwt_media(asset):
                iwt_remember(asset)

    def iwt_collection(prefix):
        return tuple(k for k in persistent.iwt_seen if k.startswith(prefix) and iwt_media(k))

    def iwt_finish_trial():
        ending = "window" if "window" in iwt_clues else "closed"
        iwt_remember("trial", "end_" + ending)

    def iwt_gallery_caption(key):
        return {"window_card":"第一章扉頁", "cg_clear_window":"無色拱窗",
                "bgm_old_wing":"舊翼長廊"}.get(key, key)

screen iwt_memories():
    tag menu
    default section = "story"
    default chosen = 0
    $ seen = persistent.iwt_seen
    $ pictures = iwt_collection("cg_") + (("window_card",) if "window_card" in seen and iwt_media("window_card") else ())
    $ tracks = iwt_collection("bgm_")
    use iwt_panel("回顧", "ARCHIVE    /    IWT")
    on "hide" action Stop("music", fadeout=0.25)
    on "replaced" action Stop("music", fadeout=0.25)
    hbox:
        pos (82,105)
        spacing 14
        for key, label_text in (("story","重讀"),("art","圖鑑"),("music","音樂"),("results","遊戲紀錄")):
            textbutton label_text style "iwt_small" id ("review_" + key) selected (section == key) action [Stop("music",fadeout=0.25), SetScreenVariable("section",key), SetScreenVariable("chosen",0)]
    if section == "story":
        text "重讀已完成的段落" pos (85,214) size 31
        textbutton "04-B    /    開場" id "replay_open" pos (84,312) style "iwt_option" sensitive ("opening" in seen) action Start("iwt_read_study")
        textbutton "W-17    /    借閱索引" id "replay_trial" pos (84,388) style "iwt_option" sensitive ("trial" in seen) action Start("iwt_search_study")
        text "從新遊戲讀完段落後開啟。重讀不寫入進度。" pos (85,546) style "iwt_note"
        if "opening" in seen:
            add Transform(iwt_card(), alpha=0.75,zoom=0.9) pos (745,177)
    elif section == "results":
        text "圖紙對照" size 33 pos (86,206)
        vbox:
            pos (87,300)
            spacing 20
            for key, title in (("end_closed","收起圖紙"),("end_window","找到窗格")):
                if key in seen:
                    text title size 27
            if "trial" not in seen:
                text "尚無遊戲紀錄。" size 25
        text "只記錄試段的收尾方式，正式結局未定。" pos (85,546) style "iwt_note"
    else:
        $ chart = section == "art"
        $ entries = pictures if chart else tracks
        if not entries:
            text ("尚未解鎖圖像。" if chart else "尚無可聆聽的配樂。") align (0.5,0.5)
        else:
            $ selected_key = entries[chosen]
            text iwt_gallery_caption(selected_key) pos (86,222) size 31
            text ("%02d    /    %02d" % (chosen+1,len(entries))) pos (88,296) style "iwt_note"
            hbox:
                pos (85,375)
                spacing 12
                for offset, caption in ((-1,"上一件"),(1,"下一件")):
                    textbutton caption style "iwt_small" sensitive (len(entries)>1) action [Stop("music"),SetScreenVariable("chosen",(chosen+offset)%len(entries))]
            if chart:
                add Transform(iwt_media(selected_key),xysize=(697,412),fit="contain") xcenter 842 ycenter 389
            else:
                textbutton "播放" style "iwt_small" pos (85,455) action Play("music",iwt_media(selected_key),loop=True)
                textbutton "停止" style "iwt_small" pos (271,455) action Stop("music",fadeout=0.25)
    use iwt_back
