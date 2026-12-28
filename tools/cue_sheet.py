"""Print a reviewable 04-B cue sheet. Does not modify the manuscript or game."""
import argparse
import csv
import sys
from check_runtime import table


def cue_rows():
    pages = table("opening.rpy", "iwt_page_index")
    shots = table("stage.rpy", "iwt_shots")
    sounds = table("audio.rpy", "iwt_cues")
    previous, image = None, ""
    for n, (site, event, tint, excerpt) in pages.items():
        music, room, details = sounds[event]
        if n in shots:
            image = shots[n][0]
        yield (n, site, event, event != previous, image, n in shots, music or "", room or "",
               "+".join(details) if previous != event else "", tint or "", excerpt)
        previous = event


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--page", type=int, choices=range(1, 73), metavar="1..72")
    opts = parser.parse_args()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("頁", "位置", "事件", "進入", "試鏡底圖", "換鏡", "配樂", "環境", "單次", "顯色", "開頭"))
    for row in cue_rows():
        if opts.page is None or row[0] == opts.page:
            writer.writerow(row)


if __name__ == "__main__":
    main()
