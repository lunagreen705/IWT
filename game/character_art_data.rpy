# A03/A04 only. B62 runtime aliases point to byte-identical source art.
# Esther is head-only even though an archival full-body mother exists.
init -2 python:
    iwt_character_registry = {
        "nora": {"name": "埃斯特", "cm": 162, "frames": {
            "base": {"title": "繪本母圖", "portrait": "a05_engine_a04_portraits_nora_base", "head": [302, 0, 420, 420], "foot": None, "only_head": True, "body": None, "patch": None, "parent": None, "rect": None},
            "noticed": {"title": "視線忽然往上", "portrait": "a05_engine_a04_portraits_nora_noticed", "head": [302, 0, 420, 420], "foot": None, "only_head": True, "body": None, "patch": None, "parent": None, "rect": None},
            "deadpan": {"title": "一本正經地插話", "portrait": "a05_engine_a04_portraits_nora_deadpan", "head": [302, 0, 420, 420], "foot": None, "only_head": True, "body": None, "patch": None, "parent": None, "rect": None},
        }},
        "vera": {"name": "維拉", "cm": 168, "frames": {
            "base": {"title": "繪本母圖", "portrait": "a05_engine_a04_portraits_vera_base", "head": [289, 0, 420, 420], "foot": [502, 1520], "only_head": False, "body": "a05_engine_a03_base_vera_base", "patch": None, "parent": None, "rect": None},
            "scarf": {"title": "拉高圍巾", "portrait": "a05_engine_a04_portraits_vera_scarf", "head": [289, 0, 420, 420], "foot": [502, 1520], "only_head": False, "body": None, "patch": "a05_engine_a04_patches_vera_scarf", "parent": "base", "rect": [0, 0, 1024, 1001]},
            "resolve": {"title": "我來", "portrait": "a05_engine_a04_portraits_vera_resolve", "head": [289, 0, 420, 420], "foot": [502, 1520], "only_head": False, "body": None, "patch": "a05_engine_a04_patches_vera_resolve", "parent": "base", "rect": [417, 117, 171, 163]},
            "relief": {"title": "終於放心", "portrait": "a05_engine_a04_portraits_vera_relief", "head": [289, 0, 420, 420], "foot": [502, 1520], "only_head": False, "body": None, "patch": "a05_engine_a04_patches_vera_relief", "parent": "base", "rect": [418, 117, 170, 164]},
        }},
        "mila": {"name": "米拉", "cm": 156, "frames": {
            "base": {"title": "繪本母圖", "portrait": "a05_engine_a04_portraits_mila_base", "head": [299, 0, 420, 420], "foot": [503, 1525], "only_head": False, "body": "a05_engine_a03_base_mila_base", "patch": None, "parent": None, "rect": None},
            "courtesy": {"title": "先禮貌地笑", "portrait": "a05_engine_a04_portraits_mila_courtesy", "head": [299, 0, 420, 420], "foot": [503, 1525], "only_head": False, "body": None, "patch": "a05_engine_a04_patches_mila_courtesy", "parent": "base", "rect": [395, 122, 208, 204]},
            "book": {"title": "發現袖口線索", "portrait": "a05_engine_a04_portraits_mila_book", "head": [299, 0, 420, 420], "foot": [503, 1525], "only_head": False, "body": None, "patch": "a05_engine_a04_patches_mila_book", "parent": "base", "rect": [0, 0, 1024, 825]},
            "edge": {"title": "笑意停住", "portrait": "a05_engine_a04_portraits_mila_edge", "head": [299, 0, 420, 420], "foot": [503, 1525], "only_head": False, "body": None, "patch": "a05_engine_a04_patches_mila_edge", "parent": "book", "rect": [408, 135, 199, 194]},
        }},
        "laurent": {"name": "洛朗", "cm": 180, "frames": {
            "base": {"title": "繪本母圖", "portrait": "a05_engine_a04_portraits_laurent_base", "head": [294, 0, 420, 420], "foot": [505, 1528], "only_head": False, "body": "a05_engine_a03_base_laurent_base", "patch": None, "parent": None, "rect": None},
            "glance": {"title": "一眼看錶", "portrait": "a05_engine_a04_portraits_laurent_glance", "head": [294, 0, 420, 420], "foot": [505, 1528], "only_head": False, "body": None, "patch": "a05_engine_a04_patches_laurent_glance", "parent": "base", "rect": [410, 116, 162, 103]},
            "close": {"title": "準備合錶", "portrait": "a05_engine_a04_portraits_laurent_close", "head": [294, 0, 420, 420], "foot": [505, 1528], "only_head": False, "body": None, "patch": "a05_engine_a04_patches_laurent_close", "parent": "base", "rect": [0, 0, 1024, 1008]},
            "memory": {"title": "一瞬失神", "portrait": "a05_engine_a04_portraits_laurent_memory", "head": [294, 0, 420, 420], "foot": [505, 1528], "only_head": False, "body": None, "patch": "a05_engine_a04_patches_laurent_memory", "parent": "base", "rect": [416, 109, 151, 134]},
        }},
        "gideon": {"name": "基甸", "cm": 185, "frames": {
            "base": {"title": "繪本母圖", "portrait": "a05_engine_a04_portraits_gideon_base", "head": [302, 0, 420, 420], "foot": [488, 1524], "only_head": False, "body": "a05_engine_a03_base_gideon_base", "patch": None, "parent": None, "rect": None},
            "grin": {"title": "嘴上不饒人", "portrait": "a05_engine_a04_portraits_gideon_grin", "head": [302, 0, 420, 420], "foot": [488, 1524], "only_head": False, "body": None, "patch": "a05_engine_a04_patches_gideon_grin", "parent": "base", "rect": [440, 137, 138, 135]},
            "alert": {"title": "聲音不對", "portrait": "a05_engine_a04_portraits_gideon_alert", "head": [302, 0, 420, 420], "foot": [488, 1524], "only_head": False, "body": None, "patch": "a05_engine_a04_patches_gideon_alert", "parent": "base", "rect": [440, 138, 138, 135]},
            "probe": {"title": "檢視測壓針", "portrait": "a05_engine_a04_portraits_gideon_probe", "head": [302, 0, 420, 420], "foot": [488, 1524], "only_head": False, "body": None, "patch": "a05_engine_a04_patches_gideon_probe", "parent": "base", "rect": [0, 0, 1024, 944]},
        }},
        "aurelia": {"name": "奧蕾莉亞", "cm": 174, "frames": {
            "base": {"title": "繪本母圖", "portrait": "a05_engine_a04_portraits_aurelia_base", "head": [296, 0, 420, 420], "foot": [489, 1528], "only_head": False, "body": "a05_engine_a03_base_aurelia_base", "patch": None, "parent": None, "rect": None},
            "write": {"title": "繼續書寫", "portrait": "a05_engine_a04_portraits_aurelia_write", "head": [296, 0, 420, 420], "foot": [489, 1528], "only_head": False, "body": None, "patch": "a05_engine_a04_patches_aurelia_write", "parent": "base", "rect": [0, 0, 1024, 1372]},
            "pause": {"title": "收筆", "portrait": "a05_engine_a04_portraits_aurelia_pause", "head": [296, 0, 420, 420], "foot": [489, 1528], "only_head": False, "body": None, "patch": "a05_engine_a04_patches_aurelia_pause", "parent": "write", "rect": [308, 377, 173, 190]},
            "answer": {"title": "抬眼回話", "portrait": "a05_engine_a04_portraits_aurelia_answer", "head": [296, 0, 420, 420], "foot": [489, 1528], "only_head": False, "body": None, "patch": "a05_engine_a04_patches_aurelia_answer", "parent": "pause", "rect": [406, 136, 161, 153]},
            "soft": {"title": "短暫鬆弛", "portrait": "a05_engine_a04_portraits_aurelia_soft", "head": [296, 0, 420, 420], "foot": [489, 1528], "only_head": False, "body": None, "patch": "a05_engine_a04_patches_aurelia_soft", "parent": "pause", "rect": [406, 136, 161, 153]},
        }},
    }
