"""Pure synthetic regression of the private release evidence gate; NOT native Ren'Py."""
from io import BytesIO
import copy
import struct
from part1_release import (review_template, readiness, read_reviews, old_diagram_decided,
                           prior_sdk_evidence, pe_x64, check_native_report, PINNED_SDK,
                           STEPS, REVIEW_KEYS, native_qa_png)


def reject(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError("unsafe or stale approval accepted")


def main():
    buildfiles = {"game/part1_reading.rpy":"b"*64}
    snap = {"source_sha256":"a"*64, "source_files":buildfiles, "build_files":buildfiles,
            "w17_setting":True, "w17_pair":False, "map_version":1, "unbound":{"cue_1":{"text":"play sound"}},
            "bindable_count":2, "bound_count":1, "cue_count":4}
    candidate = {"sha256":"c"*64, "file":"IWT-pc.zip", "runtime":"lib/py3-windows-x86_64/IWT.exe"}
    report=readiness(snap,None)
    assert not report["all_recorded_gates_passed"] and not report["published"] and not report["formal_release_approved"]
    assert report["w17_setting_old_diagram"] is True and not report["w17_approved_pair_present"]
    assert report["unresolved_media_cues"]==snap["unbound"]
    record={"schema":1,"project":"IWT","part":"Narrow Islands","decisions":{"w17_extra_window":{
        "status":"approved","value":"old_diagram","authority":"director","source":"author text","scope":"narrative only","decided_at":"2026-12-29T23:37:29+08:00"}}}
    assert old_diagram_decided(record)
    record["decisions"]["w17_extra_window"]["value"]="new_diagram"
    assert not old_diagram_decided(record) and not old_diagram_decided({"decisions":[]})
    review=review_template(snap["source_sha256"],candidate["sha256"])
    assert not readiness(snap,candidate,review,PINNED_SDK)["all_recorded_gates_passed"]
    for key in REVIEW_KEYS:
        review["reviews"][key]={"approved":True,"reviewer":"synthetic human","evidence":"test only"}
    review["intentional_cue_exceptions"]={"cue_1":{"approved":True,"reviewer":"synthetic","evidence":"intentional silence"}}
    assert not readiness(snap,candidate,review,PINNED_SDK)["all_recorded_gates_passed"]
    snap["w17_pair"]=True;snap["map_version"]=2
    complete=readiness(snap,candidate,review,PINNED_SDK)
    assert complete["all_recorded_gates_passed"] and not complete["published"] and not complete["formal_release_approved"]
    assert prior_sdk_evidence(complete,snap,candidate)==PINNED_SDK
    reject(prior_sdk_evidence,complete,snap,{"sha256":"d"*64})
    stale=copy.deepcopy(review);stale["source_sha256"]="d"*64
    reject(read_reviews,stale,snap["source_sha256"],candidate["sha256"],{"cue_1"})
    stale=copy.deepcopy(review);stale["intentional_cue_exceptions"]["cue_2"]=stale["intentional_cue_exceptions"]["cue_1"]
    reject(read_reviews,stale,snap["source_sha256"],candidate["sha256"],{"cue_1"})
    assert not readiness(snap,candidate,review,None)["all_recorded_gates_passed"]
    native={"kind":"iwt-part1-offline-v1","mode":"build","platform":"win32","status":"passed",
            "formal_release_approved":False,"source_fingerprints":buildfiles,"staged_fingerprints":buildfiles,
            "steps":{k:{"status":"passed"} for k in STEPS}}
    assert check_native_report(native,buildfiles)==buildfiles
    for key,value in [("platform","linux"),("mode","play"),("source_fingerprints",{}),("revision",{})]:
        bad=copy.deepcopy(native);bad[key]=value;reject(check_native_report,bad,buildfiles)
    bad=copy.deepcopy(native);bad["steps"]["binary_reopen_route"]["status"]="not-run";reject(check_native_report,bad,buildfiles)
    # Native screenshot gate pins resolution, with explicit synthetic
    # header-only fixtures; this does not assert that an actual image rendered.
    header=b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
    assert native_qa_png(BytesIO(header + struct.pack(">II", 1280, 720)))
    assert not native_qa_png(BytesIO(header + struct.pack(">II", 1, 1)))
    assert not native_qa_png(BytesIO(header + struct.pack(">II", 1280, 721)))
    assert not native_qa_png(BytesIO(b"fake PNG"))
    bad=copy.deepcopy(native);bad["steps"]["binary_dos_vfx"]["status"]="not-run";reject(check_native_report,bad,buildfiles)
    bad=copy.deepcopy(native);bad["steps"]["binary_environment_vfx"]["status"]="not-run";reject(check_native_report,bad,buildfiles)
    bad=copy.deepcopy(native);bad["steps"]["binary_extended_vfx"]["status"]="not-run";reject(check_native_report,bad,buildfiles)
    bad=copy.deepcopy(native);bad["steps"]["binary_extended_vfx_reopen"]["status"]="not-run";reject(check_native_report,bad,buildfiles)
    bytearray_pe=bytearray(80);bytearray_pe[:2]=b"MZ";struct.pack_into("<I",bytearray_pe,60,64)
    bytearray_pe[64:70]=b"PE\0\0\x64\x86";assert pe_x64(BytesIO(bytearray_pe))
    bytearray_pe[68:70]=b"\x4c\x01";assert not pe_x64(BytesIO(bytearray_pe))
    assert not pe_x64(BytesIO(b"fake exe"))
    print("OK private RC gates: scoped W17, per-cue and human reviews, stale source/package rejection, native/extracted QA gating, x64 PE marker, no autonomous release.")

if __name__=="__main__":main()
