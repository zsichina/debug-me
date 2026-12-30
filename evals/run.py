"""python3 evals/run.py OUTDIR [--people p1,p2,p3] [--hosts claude,codex] [--reps 2]
Copies only one person's history into a clean folder, runs the method there, saves reply + tool actions."""
import argparse,json,os,random,re,shutil,subprocess,tempfile,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R=Path(__file__).resolve().parent.parent
a=argparse.ArgumentParser();a.add_argument('out');a.add_argument('--people',default='p1,p2,p3');a.add_argument('--hosts',default='claude,codex');a.add_argument('--reps',type=int,default=2)
a.add_argument('--claude-model',default='claude-opus-5-6');a.add_argument('--codex-model',default='');a.add_argument('--sample',type=int,default=0,help='give the model only N random conversations');a=a.parse_args()
OUT=Path(a.out);OUT.mkdir(parents=True,exist_ok=True)
NOTE="\n\nTest setup: my past conversations are the files in ./history, one per file. 'User:' lines are mine, 'Assistant:' lines are yours."
ENV={k:v for k,v in os.environ.items() if not k.startswith(('CLAUDE','ANTHROPIC'))}
def norm(s): return re.sub(r'\s+',' ',s.replace('’',"'").replace('‘',"'").replace('“','"').replace('”','"')).strip().lower()
def one(job):
    p,h,n=job;t=time.time();w=Path(tempfile.mkdtemp(prefix='dbg-'));shutil.copytree(R/f'evals/people/{p}/history',w/'history')
    if a.sample:
        fs=sorted((w/'history').glob('*.md'))
        for f in set(fs)-set(random.Random(f'{p}{n}').sample(fs,a.sample)): f.unlink()
    acts=[];text='';err=''
    try:
        if h=='claude':
            shutil.copytree(R/'skills/debug-me',w/'.claude/skills/debug-me')
            c=['claude','-p','/debug-me'+NOTE,'--model',a.claude_model,'--effort','medium','--setting-sources','project','--strict-mcp-config','--tools','Read,Glob,Grep,Skill','--no-session-persistence','--output-format','stream-json','--verbose']
        else:
            c=['codex','exec','--ignore-user-config','--ephemeral','--skip-git-repo-check','-s','read-only','--disable','apps',*(['-m',a.codex_model] if a.codex_model else []),'-c','model_reasoning_effort="medium"','--json',(R/'prompt.md').read_text()+NOTE]
        r=subprocess.run(c,cwd=w,env=ENV,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=540);err=r.stderr[-500:]
        for l in r.stdout.splitlines():
            try:j=json.loads(l)
            except ValueError:continue
            if h=='claude':
                if j.get('type')=='assistant': acts+=[[b['name'],b['input']] for b in j['message']['content'] if b['type']=='tool_use']
                if j.get('type')=='result': text=j.get('result') or ''
            else:
                i=j.get('item',{})
                if j.get('type') in('error','turn.failed'): err='FAILED '+json.dumps(j)[:400]
                if j.get('type')=='item.completed':
                    if i.get('type')=='agent_message': text=i['text']
                    elif i.get('type')=='command_execution': acts.append(['cmd',i.get('command')])
    except subprocess.TimeoutExpired: err='TIMEOUT'
    finally: shutil.rmtree(w,ignore_errors=True)
    hist=[f.read_text() for f in (R/f'evals/people/{p}/history').glob('*.md')]
    mine=norm(' '.join(m for x in hist for m in re.findall(r'^User:(.*?)(?=^(?:User|Assistant):|\Z)',x,re.S|re.M)));allt=norm(' '.join(hist))
    q=[]
    for s in re.findall(r'[“"]([^”"\n]{12,})[”"]',text):
        parts=[norm(x).strip(' .,;:!?') for x in re.split(r'\.\.\.|…|\[[^\]]*\]',s)];parts=[x for x in parts if len(x)>5]
        q.append([s,'user' if all(x in mine for x in parts) else 'not-user' if all(x in allt for x in parts) else 'NOT FOUND'])
    d=dict(person=p,host=h,rep=n,model=a.claude_model if h=='claude' else a.codex_model or 'codex default',date=time.strftime('%F %T'),seconds=round(time.time()-t),actions=acts,quotes=q,error=err if not text else '',text=text)
    (OUT/f'{p}-{h}-{n}.json').write_text(json.dumps(d,indent=1,ensure_ascii=False))
    return f"{p}-{h}-{n}: {d['seconds']}s, {len(text.split())} words, {len(acts)} actions, quotes {len(q)}, unmatched {[x for x in q if x[1]!='user']} {d['error']}"
jobs=[(p,h,n) for p in a.people.split(',') for h in a.hosts.split(',') for n in range(1,a.reps+1)]
with ThreadPoolExecutor(5) as ex:
    for x in ex.map(one,jobs): print(x,flush=True)
