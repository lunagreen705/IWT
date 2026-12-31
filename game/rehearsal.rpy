# 依原稿生成的頁碼索引分鏡。閱讀不寫主線進度。
default iwt_cue_seed = (1, False)

init python:
    def iwt_go_cue(page, angles):
        return [SetVariable("iwt_cue_seed", (page, angles)), Start("iwt_cue_study")]

label iwt_cue_study:
    $ iwt_begin("demo")
    $ iwt_page, iwt_preview = iwt_cue_seed
    $ iwt_location, iwt_event, iwt_motif, _excerpt = iwt_page_index[iwt_page]
    $ save_name = "分鏡 %02d ／ " % iwt_page + iwt_location
    scene iwt dark
    $ renpy.block_rollback()
    $ iwt_set_page(iwt_page, restore=True)
    $ iwt_audio(iwt_event, restore=iwt_page > 1 and iwt_page_index[iwt_page-1][1] == iwt_event)
    jump expression "iwt_page_%02d" % iwt_page

screen iwt_rehearse():
    tag menu
    default page = 1
    default angles = False
    $ place, cue, motif, sample = iwt_page_index[page]
    $ position, shot = iwt_shot(page, cue, angles)
    $ music, room, effects = iwt_cues[cue]
    $ trigger = page == 1 or iwt_page_index[page-1][1] != cue
    $ asset = shot[0] or "—"
    $ live = iwt_media(shot[0], preview=angles) if shot[0] else None
    use iwt_panel("04-B 分鏡台", "CUES    /    72")
    text ("第 %02d 頁    ／    " % page + place) pos (86,109) size 33
    hbox:
        pos (82,181)
        spacing 7
        for n, title in ((1,"終端"),(8,"代碼 09"),(20,"機室"),(38,"長廊"),(54,"拱窗"),(68,"回程")):
            textbutton title id ("anchor_%d" % n) style "iwt_small" xsize 178 action SetScreenVariable("page", n)
    add Solid("#0e1417") pos (83,250) xysize (483,272)
    if live:
        add Transform(live, xysize=(483,272)) pos (83,250)
    elif asset == "cg_clear_window":
        add Transform(iwt_card(), zoom=0.5) pos (222,265)
    else:
        text "暗底" style "iwt_note" pos (302,373)
    vbox:
        pos (614,252)
        spacing 10
        text cue size 24 color "#b4d5cd"
        text ("圖    " + asset) size 21
        text ("音樂    " + (music or "—") + "    環境    " + (room or "—")) size 19
        text ("單次    " + ((" / ".join(effects) or "—") if trigger else "不重送")) size 19
        text ("顯色    " + (motif or "—")) size 19
        text sample size 23 xmaximum 549 substitute False
    hbox:
        pos (83,558)
        spacing 12
        for jump_size, caption in ((-10,"−10"),(-1,"上一頁"),(1,"下一頁"),(10,"＋10")):
            textbutton caption style "iwt_small" xsize 112 sensitive (1 <= page+jump_size <= len(iwt_page_index)) action SetScreenVariable("page",page+jump_size)
    if iwt_preview_available():
        textbutton "試鏡底圖" pos (616,558) style "iwt_small" action ToggleScreenVariable("angles")
    textbutton "從這頁閱讀" id "start_cue" pos (936,558) style "iwt_small" xsize 249 action iwt_go_cue(page, angles)
    key "game_menu" action ShowMenu("iwt_studies")
    text "ID 表示需求。無檔時保留靜音或暗底。" style "iwt_note" pos (82,662)
    textbutton "回目錄" style "iwt_small" pos (1041,652) action ShowMenu("iwt_studies")
