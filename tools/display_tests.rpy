# 互動測試固定在 1280×720。實際視窗縮放交由 resize_probe.rpy 驗證。
testcase iwt_display:
    pause 0.6
    click "系統設定"
    screenshot "settings"
    click "閱讀設定"
    assert screen "iwt_help" timeout 3.0
    click "慢"
    assert eval (preferences.afm_time == 22)
    click "標準"
    click "返回"
    pause 0.6
    click "獨立試演"
    click "圖紙對照"
    click "先去機房"
    click "帶入圖號"
    click "檢索"
    click "調出兩版圖紙"
    click "等一下"
    click "疊圖"
    click id "pane_1"
    assert screen "iwt_overlay" timeout 3.0
    screenshot "overlay_retry"
    click id "pane_5"
    assert screen "iwt_trial_end" timeout 3.0
    click "回主選單"
    assert screen "main_menu" timeout 4.0
