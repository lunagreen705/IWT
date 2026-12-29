"""Exact authored cue identities and approved, deterministic binding data."""
import ast
import csv
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import textwrap

ROOT = Path(__file__).resolve().parents[1]
FORMAT = "iwt-part1-cue-bindings"
VERSION = 1
WITNESS_VERSION = 2
ID = re.compile(r"[a-z][a-z0-9_]{0,127}")
MEDIA_PATH = re.compile(r"(?:art|audio)/[A-Za-z0-9_.\-/]+")
SCENE = re.compile(r"scene ((?:bg|cg)_[a-z0-9_]+)(?: with [a-z]+)?$")
PROP = re.compile(r"show (prop_[a-z0-9_]+) at (?:left|center|right)(?: with [a-z]+)?$")
PLAY = re.compile(r'play (ambient|sound) "audio/[A-Za-z0-9_.-]+\.ogg"(?: fadein ([0-9]+(?:\.[0-9]+)?))?$')
# W-17 is a dedicated two-layer renderer at its exact author cues.
# Neither sheet nor either cue can enter the generic single-image selector.
PAIR_PROP_CUES = {"prop_w17_dual_blueprints", "prop_w17_highlighted"}
PAIR_ASSETS = {"sheet_w17_old", "sheet_w17_new"}
STOP = re.compile(r"stop (ambient|sound)(?: fadeout ([0-9]+(?:\.[0-9]+)?))?$")


def canonical(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(data):
    return hashlib.sha256(canonical(data).encode("utf-8")).hexdigest()


def classify(line):
    scene, prop, play = SCENE.fullmatch(line), PROP.fullmatch(line), PLAY.fullmatch(line)
    if scene:
        return "background" if scene[1].startswith("bg_") else "cg"
    if prop:
        return None if prop[1] in PAIR_PROP_CUES else "prop"
    if play:
        return play[1]
    return None


def cue_rows(data):
    # Prose insert/delete cannot change the exact direction identity. Branch
    # scope uses original flag, not block index or an ambiguous A/B alone.
    from build_part1 import menu_parts, DIRECTION_LINE
    seen, rows = {}, []
    def emit(chapter, block, branch, line):
        key=(chapter,branch,line)
        seen[key]=seen.get(key,0)+1
        identity=[*key,seen[key]]
        rows.append({"id":"cue_"+digest(identity)[:32],"chapter":chapter,"block":block,
                     "branch":branch,"text":line,"kind":classify(line)})
    for chapter in data["chapters"]:
        for i,b in enumerate(chapter["blocks"],1):
            if b["kind"]=="direction":
                for line in b["text"].splitlines():
                    emit(chapter["id"],i,"",line)
            elif b["kind"]=="menu":
                for _,_,flag,reactions in menu_parts(b["text"]):
                    for line in reactions:
                        if DIRECTION_LINE.match(line):
                            emit(chapter["id"],i,flag,line)
    assert len({r["id"] for r in rows}) == len(rows)
    return rows


def path_safe(path):
    return bool(isinstance(path,str) and MEDIA_PATH.fullmatch(path)
                and all(part not in ("",".","..") for part in path.split("/")))


def registry(root=ROOT, verify_files=False):
    # Parse ONLY the literal engine catalog assignment. No executing Ren'Py.
    source=(root/"game/catalog.rpy").read_text(encoding="utf-8")
    body=re.split(r"\n\S",source.split("init -3 python:",1)[1],1)[0]
    assignments=[n for n in ast.parse(textwrap.dedent(body)).body if isinstance(n,ast.Assign) and getattr(n.targets[0],"id","")=="iwt_catalog"]
    if len(assignments)!=1:
        raise ValueError("找不到唯一引擎白名單")
    catalog=ast.literal_eval(assignments[0].value)
    approved=[]
    seen=set()
    with (root/"docs/assets.csv").open(encoding="utf-8-sig",newline="") as stream:
        for row in csv.DictReader(stream):
            aid=row["id"]
            if aid in seen:
                raise ValueError("素材清單 ID 重複："+aid)
            seen.add(aid)
            if row["審核"]!="已完成" or row["使用"]!="引擎" or aid not in catalog:
                continue
            path=catalog[aid]
            if not ID.fullmatch(aid) or not path_safe(path) or row["路徑"]!="game/"+path:
                raise ValueError("核准素材與引擎白名單不一致："+aid)
            if aid in PAIR_ASSETS:
                continue
            category=row["類別"]
            suffix=PurePosixPath(path).suffix.lower()
            kind=None
            if suffix in (".png",".jpg",".jpeg",".webp"):
                if category=="背景": kind="background"
                elif category in ("CG","事件CG","事件插畫","事件 CG","事件圖","CG 原畫"): kind="cg"
                elif category in ("道具","道具美術"): kind="prop"
            elif suffix in (".ogg",".wav"):
                if aid.startswith("amb_"): kind="ambient"
                elif aid.startswith("sfx_"): kind="sound"
            if kind:
                if verify_files and not (root/"game"/path).is_file():
                    raise ValueError("核准素材文件不存在："+aid)
                approved.append({"id":aid,"kind":kind,"path":path,"category":category,
                                 "spec":row["規格"],"context":row["場景或事件"]})
    return sorted(approved,key=lambda r:r["id"])


def reference(data, root=ROOT, verify_files=False):
    rows=cue_rows(data)
    assets=registry(root,verify_files)
    source_revision=digest([[r["id"],r["text"],r["kind"]] for r in rows])
    # Metadata changes need not break bindings; actual approved ID/type/path do.
    catalog_revision=digest([[r["id"],r["kind"],r["path"]] for r in assets])
    return {"format":"iwt-part1-cue-reference","version":VERSION,
            "sourceRevision":source_revision,"catalogRevision":catalog_revision,
            "rows":rows,"assets":assets}


def empty(ref):
    return {"format":FORMAT,"version":VERSION,"sourceRevision":ref["sourceRevision"],
            "catalogRevision":ref["catalogRevision"],"bindings":{}}


def check_media(path):
    with path.open("rb") as stream:
        header=stream.read(16)
    suffix=path.suffix.lower()
    ok={".png": header.startswith(b"\x89PNG\r\n\x1a\n"),
        ".jpg":header.startswith(b"\xff\xd8\xff"),".jpeg":header.startswith(b"\xff\xd8\xff"),
        ".webp":header[:4]==b"RIFF" and header[8:12]==b"WEBP",
        ".ogg":header.startswith(b"OggS"),
        ".wav":header[:4]==b"RIFF" and header[8:12]==b"WAVE"}.get(suffix,False)
    if not ok: raise ValueError("素材檔頭不符："+path.name)


def file_sha256(path):
    h=hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b""):
            h.update(chunk)
    return h.hexdigest()


def envelope(mapping):
    keys={"format","version","sourceRevision","catalogRevision","bindings"}
    if not isinstance(mapping,dict) or mapping.get("format")!=FORMAT or type(mapping.get("version")) is not int or mapping["version"] not in (VERSION,WITNESS_VERSION):
        raise ValueError("綁定格式或版本不支援")
    if mapping["version"]==WITNESS_VERSION:
        keys.add("assetWitnesses")
    if set(mapping)!=keys or not isinstance(mapping["bindings"],dict):
        raise ValueError("綁定欄位不支援")
    if mapping["version"]==WITNESS_VERSION:
        witnesses=mapping["assetWitnesses"]
        if not isinstance(witnesses,dict) or any(not isinstance(v,str) for v in mapping["bindings"].values()) or set(witnesses)!=set(mapping["bindings"].values()):
            raise ValueError("素材見證必須恰好覆蓋所有已選素材")
        for aid,w in witnesses.items():
            if not isinstance(w,dict) or set(w)!={"kind","path","sha256"} or not isinstance(w["kind"],str) or not path_safe(w["path"]) or not isinstance(w["sha256"],str) or not re.fullmatch(r"[0-9a-f]{64}",w["sha256"]):
                raise ValueError("素材見證格式無效："+aid)
    return mapping


def validate(mapping, ref, root=ROOT, verify_files=True):
    envelope(mapping)
    for key in ("sourceRevision","catalogRevision"):
        if mapping[key]!=ref[key]:
            raise ValueError("原稿演出／素材白名單修訂已改變："+key)
    if not isinstance(mapping["bindings"],dict) or len(mapping["bindings"])>len(ref["rows"]):
        raise ValueError("綁定清單格式無效")
    rows={r["id"]:r for r in ref["rows"]}
    assets={a["id"]:a for a in ref["assets"]}
    compiled={}
    verified_hashes={}
    for cue,aid in mapping["bindings"].items():
        if cue not in rows or not isinstance(aid,str) or aid not in assets:
            raise ValueError("未知、未核准 cue 或素材："+str(cue))
        row,asset=rows[cue],assets[aid]
        if row["kind"]!=asset["kind"]:
            raise ValueError("素材類型與 cue 不符："+cue)
        witness=mapping.get("assetWitnesses",{}).get(aid)
        if witness and (witness["kind"]!=asset["kind"] or witness["path"]!=asset["path"]):
            raise ValueError("已選素材路徑／類型改變："+aid)
        if verify_files:
            p=(root/"game"/asset["path"])
            if not p.is_file() or not p.resolve().is_relative_to((root/"game").resolve()):
                raise ValueError("核准素材缺檔或路徑越界："+aid)
            check_media(p)
            if witness:
                if aid not in verified_hashes:
                    verified_hashes[aid]=file_sha256(p)
                if verified_hashes[aid]!=witness["sha256"]:
                    raise ValueError("已選素材 SHA256 改變："+aid)
        compiled[cue]=aid
    return compiled


def witness_mapping(mapping, ref, root=ROOT):
    """Upgrade an exact-current v1 map, binding current approved file bytes."""
    from copy import deepcopy
    compiled=validate(mapping,ref,root,verify_files=True)
    out=deepcopy(mapping)
    assets={a["id"]:a for a in ref["assets"]}
    out["version"]=WITNESS_VERSION
    out["assetWitnesses"]={}
    for aid in sorted(set(compiled.values())):
        asset=assets[aid]
        out["assetWitnesses"][aid]={"kind":asset["kind"],"path":asset["path"],
                                    "sha256":file_sha256(root/"game"/asset["path"])}
    validate(out,ref,root)
    return out


def migrate_catalog(mapping, ref, root=ROOT):
    """Prepare, not install, a catalog-only reviewed candidate."""
    from copy import deepcopy
    envelope(mapping)
    if mapping["version"]!=WITNESS_VERSION:
        raise ValueError("舊 v1 綁定缺少原始素材 SHA256，不能證明跨白名單版本仍相同；需在舊版本先見證")
    if mapping["sourceRevision"]!=ref["sourceRevision"]:
        raise ValueError("原稿 cue 修訂已改變：不可進行僅白名單遷移")
    if mapping["catalogRevision"]==ref["catalogRevision"]:
        raise ValueError("白名單未改變；直接驗證即可")
    out=deepcopy(mapping)
    out["catalogRevision"]=ref["catalogRevision"]
    # Checks all previous selections, current approval/type/path and bytes.
    validate(out,ref,root,verify_files=True)
    return out


def read_mapping(path):
    def pairs(items):
        result={}
        for k,v in items:
            if k in result: raise ValueError("重複 JSON 欄位："+k)
            result[k]=v
        return result
    raw=path.read_bytes()
    if len(raw)>256*1024: raise ValueError("綁定檔超過 256 KiB")
    return json.loads(raw.decode("utf-8-sig"),object_pairs_hook=pairs)
