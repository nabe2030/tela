"""Check serial/parallel decoded media inside the Pod. Emit aggregate data only."""
import json, subprocess as sp, statistics as stats
from bench import ff,root
def digest(path):
    cmd=[ff,'-nostdin','-loglevel','error','-xerror','-i',str(path),'-map','0:v','-map','0:a','-f','streamhash','-hash','sha256','-']
    return sp.check_output(cmd,text=True).splitlines()
def content(path):
    cmd=[ff,'-nostdin','-loglevel','error','-xerror','-i',str(path),'-vf','scale=48:27,format=gray','-f','rawvideo','-']
    b=sp.check_output(cmd)
    n=48*27
    assert len(b)==n*56
    return [round(stats.pstdev(b),3),round(sum(abs(x-y) for x,y in zip(b,b[n:]))/(len(b)-n),3)]
rows=[json.loads(x) for x in (root/'results.jsonl').read_text().splitlines()]
assert len(rows)==15 and len(set(x['label'] for x in rows))==15
for r in rows:
    if r['label'].endswith('pair'):
        for d,item in r['devices'].items():
            prefix=r['label'].split('-')[0]
            serial=root/f"{prefix}-{'ab'[int(d)]}-{d}.mp4"
            pair=root/f"{prefix}-pair-{d}.mp4"
            a,b=digest(serial),digest(pair)
            assert len(a)==len(b)==2
            item['av_match']=[x==y for x,y in zip(a,b)]
            item['gray_sd_mad']=content(pair)
for row in rows: print(json.dumps(row,separators=(',',':')))
