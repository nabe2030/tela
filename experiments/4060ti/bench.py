"""Run inside the benchmark GPU Pod only. Fresh CLI processes, no external requests."""
import json, os, pathlib, re, subprocess as sp, sys, time
P=pathlib.Path
root=P('/tmp')
import shutil
exe=shutil.which('tela')
ff=shutil.which('ffmpeg')
probe=shutil.which('ffprobe')
assert exe and ff and probe
os.environ.update(TELA_FFMPEG=ff, TELA_FFPROBE=probe, HOME='/tmp', TELA_MODELS='/models')
prompt='A red ceramic mug on a wooden table beside a window. A slow camera push in. Leaves move outside. Gentle rain sounds.'
args=['--models','/models','--checkpoint','minimax_h3_fl2va_pruned_int8_convrot.safetensors',
    '--quant','dit=int8','--quant','text=int8','--spark','off','--encode-cache','off',
    '--lora','none','--lora','minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors:1.0',
    '--sampler','euler','--cfg','1.0','--shift','6/3',
    '--knots','1.0,0.976744,0.947368,0.909091,0.857143,0.782609,0.666667,0.461538,0.0',
    '--size','864x480','--frames','56','--audio','generate','--prompt',prompt]
def doctor():
    for tool in (ff,probe):
        print(sp.check_output([tool,'-version'],text=True).splitlines()[0])
    for d in (0,1):
        p=sp.run([exe,'doctor','--json','--models','/models','--device',str(d)],capture_output=True,text=True)
        (root/f'doctor{d}.log').write_text(p.stdout+p.stderr)
        if not p.stdout.startswith('{'):raise RuntimeError((p.stdout+p.stderr)[-500:])
        r=json.loads(p.stdout)
        print('doctor',d,r.get('gpu'),r.get('models',{}).get('missing_components'))
        assert r['gpu']['ok'] and r['gpu']['device']==d
def check(p):
    v=json.loads(sp.check_output([probe,'-v','error','-show_streams','-of','json',str(p)]))['streams']
    vid=next(s for s in v if s['codec_type']=='video')
    aud=next(s for s in v if s['codec_type']=='audio')
    sp.run([ff,'-nostdin','-v','error','-xerror','-i',str(p),'-map','0:v','-map','0:a','-f','null','-'],check=True)
    assert (vid['width'],vid['height'],int(vid['nb_frames']))==(864,480,56)
    return dict(frames=vid['nb_frames'],fps=vid['avg_frame_rate'],audio=aud['codec_name'],channels=aud['channels'],seconds=vid['duration'])
def run(label,devices,seed):
    jobs={}; start=time.monotonic()
    for d in devices:
        out=root/f'{label}-{d}.mp4'
        assert not out.exists()
        log=out.with_suffix('.log')
        cmd=[exe,'render','--device',str(d),*args,'--seed',str(seed+d),'-o',str(out)]
        with log.open('wb') as f:
            proc=sp.Popen(cmd,stdout=f,stderr=sp.STDOUT)
        jobs[d]=(proc,out,log)
    results={}; peak={d:0 for d in devices}; links={d:set() for d in devices}
    ram=anon=working=0
    events=P("/sys/fs/cgroup/memory.events")
    def counters():return {k:int(v) for k,v in (x.split() for x in events.read_text().splitlines())}
    base=counters()
    while len(results)<len(jobs):
        for d,(p,out,log) in jobs.items():
            if d not in results and p.poll() is not None:
                results[d]=dict(rc=p.returncode,s=round(time.monotonic()-start,3))
        if len(results)==len(jobs):break
        if time.monotonic()-start>1800:
            for p,_,_ in jobs.values():
                if p.poll() is None:p.terminate()
            raise TimeoutError(label)
        for line in sp.check_output(['nvidia-smi','--query-gpu=index,memory.used,pcie.link.gen.current,pcie.link.width.current,utilization.gpu','--format=csv,noheader,nounits'],text=True).splitlines():
            idx,mem,g,w,u=line.replace(' ','').split(',')
            d=int(idx)
            if d in devices:
                peak[d]=max(peak[d],int(mem))
                if u.isdigit() and int(u)>25:links[d].add(g+'x'+w)
        mem=int(P('/sys/fs/cgroup/memory.current').read_text())
        stat=dict(x.split() for x in P('/sys/fs/cgroup/memory.stat').read_text().splitlines())
        ram=max(ram,mem)
        anon=max(anon,int(stat['anon']))
        working=max(working,mem-int(stat['inactive_file']))
        time.sleep(.35)
    for d,(p,out,log) in jobs.items():
        txt=log.read_text(errors='replace')
        if p.returncode:print('FAIL',label,d,txt[-1000:]);raise RuntimeError('render failed')
        results[d].update(check(out),peak_MiB=peak[d],links=sorted(links[d]),seed=seed+d,
            stages=dict(re.findall(r'(encode_ms|sample_ms|decode_ms)=([.0-9]+)',txt)))
    row=dict(label=label,wall=max(i['s'] for i in results.values()),cgroup_GiB=round(ram/2**30,2),anon_GiB=round(anon/2**30,2),working_GiB=round(working/2**30,2),events={k:v-base[k] for k,v in counters().items()},devices=results)
    print(json.dumps(row),flush=True)
    with (root/'results.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
if __name__=='__main__':
    doctor()
    if len(sys.argv)>1 and sys.argv[1]=='doctor':sys.exit()
    assert P('/models').is_dir()
    for i in range(int(sys.argv[2]) if len(sys.argv)>2 else 0, int(sys.argv[1]) if len(sys.argv)>1 else 1):
        for tag,devs in [('a',[0]),('b',[1]),('pair',[0,1])]:
            run(f'{i}-{tag}',devs,42+2*i)
