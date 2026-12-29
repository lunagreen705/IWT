"""B62: verify production registry, exact selected blob aliases and patch coverage, stdlib only."""
import ast,csv,hashlib,json,re,textwrap
from pathlib import Path
from check_assets import png_size

def asset_id(path):
    return "a05_engine_"+re.sub(r"[^a-z0-9]+","_",path.lower()[:-4])

def expected(root):
    cast=json.loads((root/"art/a05/cast.js").read_text(encoding="utf-8").split("=",1)[1].strip().rstrip(";"))
    out={};sources={}
    def asset(rel):
        id=asset_id(rel);sources[id]=rel;return id
    for a in cast:
        frames={}
        for f in a["frames"]:
            if f["key"].startswith("A0"):continue
            head=a["id"]=="nora"
            frames[f["key"]]={"title":f["title"],"portrait":asset(f["portrait"]),"head":f["head"],
                "foot":None if head else f["foot"],"only_head":head,
                "body":None if head or not f.get("file") else asset(f["file"]),
                "patch":None if head or not f.get("patch") else asset(f["patch"]),
                "parent":None if head else f.get("parent"),"rect":None if head else f.get("rect")}
        out[a["id"]]={"name":a["name"],"cm":a["cm"],"frames":frames}
    return out,sources

def check_character_art(root):
    root=Path(root);registry,sources=expected(root)
    raw=(root/"game/character_art_data.rpy").read_text(encoding="utf-8")
    block=textwrap.dedent(raw.split("init -2 python:\n",1)[1])
    data=ast.literal_eval(ast.parse(block).body[0].value)
    assert data==registry,"B62 registry differs from the A03/A04 source manifest"
    assert len(sources)==45 and sum(len(a["frames"]) for a in data.values())==24
    with (root/"docs/assets.csv").open(encoding="utf-8-sig",newline="") as stream:
        catalog={r["id"]:r for r in csv.DictReader(stream)}
    assert set(sources)=={k for k in catalog if k.startswith("a05_engine_")}
    for id,rel in sources.items():
        a=root/"art/a05"/rel;b=root/"game/art/characters"/rel
        source=a.read_bytes();dest=b.read_bytes()
        assert hashlib.sha256(source).digest()==hashlib.sha256(dest).digest(),rel
        row=catalog[id]
        assert row["路徑"]=="game/art/characters/"+rel and row["使用"]=="引擎" and row["審核"]=="已完成",id
        assert source[25]==6 and png_size(source)==tuple(map(int,row["規格"].split(" ")[0].split("x")))
    assert not (root/"game/art/characters/A03/base/nora-base.png").exists()
    for actor,a in data.items():
        for key,f in a["frames"].items():
            if actor=="nora":assert f["only_head"] and not(f["body"] or f["patch"] or f["parent"] or f["foot"])
            else:
                assert not f["only_head"] and f["foot"]==a["frames"]["base"]["foot"]
                if f["body"]:assert key=="base"
                else:
                    x,y,w,h=f["rect"];assert 0<=x<=1024-w and 0<=y<=1536-h and min(w,h)>0
                    assert f["parent"] in a["frames"] and png_size((root/catalog[f["patch"]]["路徑"]).read_bytes())==(w,h)
    # Verify actual Ren'Py's strip partition covers exactly once, not alpha-over-parent.
    runtime=(root/"game/character_art.rpy").read_text(encoding="utf-8")
    tree=ast.parse(textwrap.dedent(runtime.split("init -1 python:\n",1)[1].split("\n# Native author-only",1)[0]))
    fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=="iwt_character_patch_parts")
    ns={};exec(compile(ast.Module(body=[fn],type_ignores=[]),"patch-parts","exec"),ns)
    for a in data.values():
        for f in a["frames"].values():
            if not f["rect"]:continue
            parts=(*ns["iwt_character_patch_parts"](f["rect"]),f["rect"])
            assert sum(w*h for x,y,w,h in parts)==1024*1536
            for i,(x,y,w,h) in enumerate(parts):
                assert 0<=x<=1024-w and 0<=y<=1536-h
                for X,Y,W,H in parts[i+1:]:
                    assert min(x+w,X+W)<=max(x,X) or min(y+h,Y+H)<=max(y,Y)
    assert all(not k.startswith(("A01","A02")) for a in data.values() for k in a["frames"])
    print("OK B62: 45 exact source aliases, 21 body frames, 24 portraits, Esther head-only, shared foot anchors, disjoint patch partitions")

if __name__=="__main__":check_character_art(Path(__file__).resolve().parents[1])
