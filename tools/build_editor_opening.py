"""Derive a non-canon-changing 04-B direction rehearsal copy from existing source tables."""
import argparse
import json
from build_opening import ROOT, events
from check_runtime import table

TARGET = ROOT / 'editor/opening-reference.js'

def make():
    pages = table('opening.rpy', 'iwt_page_index')
    shots = table('stage.rpy', 'iwt_shots')
    sound = table('audio.rpy', 'iwt_cues')
    lines = [{'speaker': 'narrator', 'text': '\n'.join(data)}
             for kind, data in events() if kind in ('voice', 'terminal')]
    if len(lines) != 72 or len(pages) != 72 or len(shots) != 8:
        raise ValueError('核對 04-B 原稿頁次、事件與八鏡')
    scene = 'opening_04b'
    script = {'schema': 1, 'title': '04-B 排演副本（由現行原稿產生）', 'entry': scene,
              'scenes': [{'id': scene, 'title': '04-B 開場', 'lines': lines, 'choices': [], 'next': ''}]}
    result = {'kind': 'iwt-direction', 'schema': 1, 'script': script, 'compositions': [], 'cues': []}
    def cue(page, kind, data):
        result['cues'].append({'id': f'cue_{len(result["cues"])+1:03d}', 'scene': scene,
                              'line': page-1, 'anchor': dict(lines[page-1]), 'at': 0,
                              'type': kind, 'data': data})
    def audio(page, channel, asset=None, loop=False):
        cue(page, 'audio', {'channel': channel, 'action': 'play' if asset else 'stop',
                            'asset': asset or '', 'loop': bool(asset and loop), 'volume': 1,
                            'fadeIn': 320 if asset and loop and page != 54 else 0,
                            'fadeOut': 320 if channel in ('music','ambience') and page != 54 else 0, 'ramp': 0})
    previous_event = None
    previous_loops = {'music': None, 'ambience': None}
    transitions = 0
    for page, (_, event, _, _) in pages.items():
        if page in shots:
            asset, opacity, fade, push = shots[page]
            comp = f'shot_{page:02d}'
            result['compositions'].append({'id': comp, 'layout': {'schema': 1, 'title': f'八鏡第 {page:02d} 頁',
                          'background': asset, 'dialogueGuide': True, 'slots': []}})
            cue(page, 'composition', {'composition': comp, 'opacity': opacity})
            cue(page, 'camera', {'x': 819.2 if push else 640, 'y': 360, 'zoom': 1.03 if push else 1,
                                 'duration': 5000 if push else 0})
            cue(page, 'transition', {'duration': round(fade*1000)})
        if event != previous_event:
            transitions += 1
            music, room, details = sound[event]
            for channel, asset in [('music', music), ('ambience', room)]:
                if asset != previous_loops[channel] or previous_event is None:
                    audio(page, channel, asset, loop=True)
                    previous_loops[channel] = asset
            for i, channel in enumerate(['sfx', 'detail']):
                # The original engine clears one-shot channels on each new event.
                audio(page, channel)
                if i < len(details):
                    audio(page, channel, details[i])
        previous_event = event
    if transitions != 6:
        raise ValueError('04-B 排演需保持六次事件進入')
    return result


def render():
    return '/* Generated from 04-B author source and existing engine cue tables. Review only. */\nwindow.IWTOpeningReference='+json.dumps(make(),ensure_ascii=False,indent=2)+';\n'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args(); data=render()
    if args.check:
        if not TARGET.is_file() or TARGET.read_text(encoding='utf-8')!=data:
            raise SystemExit('04-B editor rehearsal copy out of sync; run python tools/build_editor_opening.py')
    else:
        TARGET.parent.mkdir(exist_ok=True)
        TARGET.write_text(data,encoding='utf-8')
    print('04-B direction rehearsal: 72 pages, 8 shot compositions, 6 event transitions')

if __name__=='__main__': main()
