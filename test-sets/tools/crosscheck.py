"""Transcribes chosen clips again with Dictate and codemix. Args: output.json, then values to check."""
import json, glob, sys
sys.path.insert(0, '.')
from offscript import sarvam
from offscript.config import read_env
c = sarvam.Sarvam(read_env()["SARVAM_API_KEY"])
want, out = set(sys.argv[2:]), []
for d in sorted(glob.glob('out/skill-runs/*-api-live'))[-2:]:
    r = json.load(open(d + '/run.json'))
    for e in r['events']:
        if e['kind'] != 'check' or e['status'] == 'skipped': continue
        first = {x.get('clip'): (x.get('response') or {}).get('text') for x in e['evidence'] if x['op'] == 'listen'}
        for x in e['evidence']:
            if x['op'] != 'speak' or not x.get('clip') or (x.get('run') or 1) != 1 or ':' not in x['request']['text']: continue
            v = x['request']['text'].split(':', 1)[1].strip()[:-1]
            if v not in want: continue
            L = x['request']['language_code']
            w = open(d + '/clips/' + x['clip'], 'rb').read()
            row = {'run': d[-22:], 'clip': x['clip'], 'lang': L, 'value': v, 'speaker': x['request'].get('speaker'), 'first': first.get(x['clip']),
                   'dictate': c.listen(w, L.replace('od-IN', 'or-IN'), route='dictate')['text'], 'codemix': c.listen(w, L, mode='codemix')['text']}
            out.append(row)
json.dump(out, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1)
for row in sorted(out, key=lambda z: (z['value'], z['lang'])):
    print(row['lang'][:2], repr(row['value']), row['clip'][4:-4], '| D:', row['dictate'], '| C:', row['codemix'])
