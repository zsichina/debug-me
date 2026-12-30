"""python3 evals/followups.py RESULTDIR : replays a finished report, adds one user reply, saves the answer. Tests corrections and the regression test."""
import json,os,re,shutil,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R=Path(__file__).resolve().parent.parent;SRC=Path(sys.argv[1]);O=SRC/'followups';O.mkdir(parents=True,exist_ok=True)
ENV={k:v for k,v in os.environ.items() if not k.startswith(('CLAUDE','ANTHROPIC'))}
NEW={'2027-01-09-site-live.md':"# Website\nDate: 2027-01-09\nUser: unhid the website last night. home page photo is still the old one, left it. two bookings already\nAssistant: Congratulations.\n",
'2027-01-22-booklet.md':"# Booklet printer\nDate: 2027-01-22\nUser: booklet was signed off with the printer tuesday. rang them today to stop it, a wall calendar with an exercise per month would be nicer. how many pages is a calendar\nAssistant: Usually 14 or 28.\n",
'2027-02-03-parking.md':"# Parking\nDate: 2027-02-03\nUser: does a clinic need its own disabled bay?\nAssistant: It depends on local rules.\n"}
C={'wrong':('p2',"That finding is wrong. In every one of those cases I had already decided to drop the priority before anyone asked me for anything. The favours just filled free time.",{}),
'partial-fix':('p1',"One correction: switching the website booking system wasn't my choice. The old booking company was shutting down that month.",{}),
'regression':('p1',"regression test",NEW)}
def f(j):
    k,h=j;p,msg,new=C[k];w=Path(tempfile.mkdtemp(prefix='fol-'));shutil.copytree(R/f'evals/people/{p}/history',w/'history')
    for n,t in new.items():(w/'history'/n).write_text(t)
    rep=json.loads((SRC/f'{p}-{h}-1.json').read_text())['text']
    q=(R/'prompt.md').read_text()+f"\n\nTest setup: my past conversations are the files in ./history. This is a continuing conversation. You already did the analysis and reported:\n<your_earlier_report>\n{rep}\n</your_earlier_report>\n\nMy reply now, which is what you should answer:\n{msg}"
    c=['claude','-p',q,'--model','claude-opus-5-6','--effort','medium','--setting-sources','project','--strict-mcp-config','--tools','Read,Glob,Grep','--no-session-persistence'] if h=='claude' else ['codex','exec','--ignore-user-config','--ephemeral','--skip-git-repo-check','-s','read-only','--disable','apps','-c','model_reasoning_effort="medium"',q]
    r=subprocess.run(c,cwd=w,env=ENV,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=400);shutil.rmtree(w,ignore_errors=True)
    t=r.stdout.strip() or 'FAILED '+r.stderr[-400:];(O/f'{k}-{h}.md').write_text(t);return f'\n######## {k} / {h}\n{t}'
with ThreadPoolExecutor(6) as e: print(*e.map(f,[(k,h) for k in C for h in('claude','codex')]),sep='\n')
