"""Structural checks only. Never approves a story or starts a render."""
import json
from pathlib import Path

THEMES = {'society','discipline','money','human-nature','mindset','life','competition'}
STYLE = 'dont-follow-the-crowd'


def check(draft):
    issues = []
    def fields(row, keys, where):
        for k in keys.split():
            s = row.get(k)
            if not isinstance(s,str) or s.strip().lower() in ('','...','pass','ok','tbd','todo','?'):
                issues.append(f'{where}.{k}')
    if draft.get('theme') not in THEMES:
        issues.append('theme')
    if draft.get('style',STYLE) != STYLE:
        issues.append('style')
    fields(draft,'question ending_image','story')
    cast = draft.get('cast')
    beats = draft.get('beats')
    if not isinstance(cast,dict) or not cast:
        return issues+['cast']
    if not isinstance(beats,list) or not beats:
        return issues+['beats']
    active = set()
    cues = set()
    used = set()
    for i, beat in enumerate(beats):
        path = f'beats[{i}]'
        fields(beat,'image change',path)
        for who in beat.get('enter',[]):
            if who not in cast or who in active:
                issues.append(f'{path}.enter.{who}')
            active.add(who)
            used.add(who)
        views = beat.get('responses',{})
        if not active or set(views) != active:
            issues.append(f'{path}.responses missing={sorted(active-set(views))} extra={sorted(set(views)-active)}')
        for who,view in views.items():
            tag=f'{path}.{who}'
            fields(view,'sees choice why visible_cue',tag)
            if view.get('action') not in ('act','wait','leave'):
                issues.append(tag+'.action')
            if view.get('action') in ('wait','leave'):
                fields(view,'why_not_help',tag)
            if view.get('action') == 'leave':
                active.discard(who)
        if beat.get('uses') and beat['uses'] not in cues:
            issues.append(path+'.uses')
        if beat.get('sets_up'):
            cues.add(beat['sets_up'])
    for who,goal in cast.items():
        if not isinstance(goal,str) or not goal.strip() or who not in used:
            issues.append('cast.'+who)
    return issues


if __name__ == '__main__':
    import sys
    for p in sorted(Path('stories').glob('*.json')) + list(map(Path,sys.argv[1:])):
        missing = check(json.loads(p.read_text(encoding='utf-8')))
        if missing:
            raise SystemExit(f'{p}: '+', '.join(missing))
        print(f'{p}: đủ trường, còn chờ đọc và duyệt nội dung')
