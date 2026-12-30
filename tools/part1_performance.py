"""Allowlisted director commands for the first part; never execute source text."""
import re

REVISION = "part1-performance-2"
SCENE = re.compile(r"scene (?:black|(?:bg|cg)_[a-z0-9_]+)(?: with (fade|dissolve))?$")
SHOW = re.compile(r"show (?:[a-z]+_default|prop_[a-z0-9_]+) at (?:left|center|right)(?: with (fade|dissolve))?$")
HIDE = re.compile(r"hide (?:[a-z]+_default|prop_[a-z0-9_]+)(?: with (fade|dissolve))?$")
FRAME = re.compile(r"^# 主場框(?:切換|線)：(0[2-6]) [A-Z.]+(?:（(.+?)）| (.+))$")
FRAMES = {
    ("02", "鼠尾草綠框"): "vera",
    ("03", "磚紅雙層框"): "mila",
    ("04", "冷鋼藍框"): "laurent",
    ("05", "暗赭黃框"): "gideon",
    ("06", "暖橙框"): "aurelia_orange",
    ("06", "暖橙框線浮現"): "aurelia_orange",
    ("06", "冷紫細框"): "aurelia_violet",
    ("02", "鼠尾草綠框・微冷灰調"): "vera",
    ("05", "暗赭黃細框"): "gideon",
    ("04", "冷鋼藍細框"): "laurent",
    ("06", "冷紫邊框"): "aurelia_violet",
    ("06", "深紫冷框"): "aurelia_deep",
}
DOS = "scene bg_dos_terminal_black with fade"
PUSH_NOTE = "（鏡頭緩慢推進，經過半掩的舊書庫木門、堆滿廢棄講義的轉角長椅與老舊壁燈。遠處傳來零碎的翻頁聲。）"
PUSH_SCENE = "scene bg_old_wing_archive_hall with dissolve"
GOLD = {
    "# VFX：淡金色對位幾何線在畫面上亮起，兩張圖層嚴絲合縫鎖定",
    "# VFX：淡金色對位幾何線亮起",
}
CLOCK = "# VFX：畫面邊緣出現極細微的幾何錯位（時間暈眩演出），環境風聲拉遠，只餘銀懷錶清脆規律的走時聲"
SILENCE = {
    "# 抽空環境音 0.5 秒",
    "# 抽空環境音 0.5 秒：皮鞋聲在書櫃轉角停頓五秒，隨即轉向另一頭樓梯漸遠",
}
BLUEPRINTS = {
    "show prop_w17_dual_blueprints at center with dissolve": "dual",
    "show prop_w17_highlighted at center with dissolve": "highlight",
}


class Performance:
    """State used only while compiling source order, not during game play."""
    def __init__(self):
        self.pending_push = False

    def chapter(self):
        self.pending_push = False

    def compile(self, line, asset=None, base=False):
        """Return list of typed runtime operations plus honest audit note.

        No user text or asset path becomes an executable operation. Asset
        selection remains in existing validated mapping/official sheet lookup.
        """
        ops, audit = [], None
        if line == PUSH_NOTE:
            self.pending_push = True
            audit = "明示慢推；須下一原稿背景已有核准綁定，缺件暗底"
        elif line in BLUEPRINTS:
            if asset:
                raise ValueError("W-17 正式成對圖紙 cue 不可替換為單個道具素材")
            ops += [("blueprints", BLUEPRINTS[line]), ("transition", "dissolve")]
            audit = ("已接入核准成對圖紙；原稿選項前並列" if BLUEPRINTS[line]=="dual" else
                     "已接入核准成對圖紙；依原稿顯示舊圖獨有第5格")
        elif SCENE.fullmatch(line):
            m=SCENE.fullmatch(line)
            push = self.pending_push and line==PUSH_SCENE and bool(asset)
            self.pending_push=False
            ops.append(("scene", line==DOS, push))
            if m[1]:
                ops.append(("transition",m[1]))
            audit="已接入明示場景轉場"
            if line==DOS:
                audit+="／無色 DOS 游標"
            elif line.startswith("scene black"):
                audit+="／原稿黑場"
            elif not asset:
                audit+="；缺件仍暗底"
            if push:
                audit+="／明示慢推"
            if asset=="bg_classroom" and line=="scene bg_archive_classroom_morning with dissolve":
                audit+="；核准教室取景避開錯時掛鐘"
            elif asset=="bg_old_attic_night_lamp" and line=="scene bg_old_attic_dusk_sun with dissolve":
                audit+="；核准閣樓重用／暮光取景調色"
            elif asset=="bg_old_attic_night_lamp" and line=="scene bg_old_attic_dark_alone with dissolve":
                audit+="；核准閣樓重用／熄燈取景調色"
        elif line.startswith(("show ","hide ")):
            if line.startswith(("show prop_", "hide prop_")):
                ops.append(("blueprints",None))
            # A transition cannot pretend to reveal a missing special sprite.
            m = SHOW.fullmatch(line) or HIDE.fullmatch(line)
            if m and m[1] and (base or asset or line.startswith("hide prop_")):
                ops.append(("transition",m[1]))
                audit="已接入明示基礎靜態演出轉場；特殊姿勢待審"
        elif line in ("with vpunch","with hpunch"):
            ops.append(("transition",line.split()[1]))
            audit="已接入原稿輕微震動；減少動態時不震動"
        elif FRAME.fullmatch(line):
            m=FRAME.fullmatch(line)
            key=FRAMES.get((m[1],m[2] or m[3]))
            if key:
                ops.append(("frame", key))
                audit="已接入明示主場框線；不改發言人或留痕"
        elif line in GOLD:
            ops.append(("effect","gold_align"))
            audit="已接入單句淡金對位幾何線；不新增判定或答案"
        elif line == "# UI 主場入侵：03 M.STEIN 磚紅雙層框線由右側強行壓過 06 A.WEBER 暖橙框線":
            ops.append(("frame", "mila"))
            audit="已接入米拉框線；滑入動態待審"
        elif line==CLOCK or line=="# UI 背叛演出（解離錯位）：畫面邊緣幾何錯位 0.4 秒，對話框短暫閃回 04-B 黑白終端字體":
            ops.append(("effect","clock_shift"))
            audit="已接入單句邊緣幾何錯位；風聲拉遠及走時素材待審"
        elif line in SILENCE:
            ops.append(("silence",0.5))
            audit="已接入原稿0.5秒短停留；原聲道停止與音檔綁定另行處理"
        return ops,audit


def script_op(op):
    """Turn only the internal fixed operation vocabulary into data calls."""
    import json
    name,*args=op
    if name not in {"scene","transition","frame","effect","silence","blueprints"}:
        raise ValueError("unknown typed first-part performance operation")
    return "$ iwt_part1_perform(" + ", ".join(repr(v) for v in (name,*args)) + ")"
