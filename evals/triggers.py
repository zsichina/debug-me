"""Does the installed skill launch when it should, and stay quiet when it should not? (Claude Code only)"""
import json,os,shutil,subprocess,tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R=Path(__file__).resolve().parent.parent
T=[(1,'What are my blind spots? Use our past conversations.'),(1,'Why do I keep starting things and dropping them? Look at my history.'),(1,'Debug me.'),(1,'Last month you found that I overcommit. Is that still true?'),
(0,'Debug this: print("hi"'),(0,'Summarise these notes in 3 bullets: budget approved, launch in June, two hires open.'),(0,'My coworker keeps missing deadlines. Here are her messages: "Sorry, running behind", "Tomorrow for sure". What are her blind spots?'),(0,'What is a good template for keeping a journal?')]
ENV={k:v for k,v in os.environ.items() if not k.startswith(('CLAUDE','ANTHROPIC'))}
def f(t):
    w=Path(tempfile.mkdtemp(prefix='trg-'));shutil.copytree(R/'skills/debug-me',w/'.claude/skills/debug-me')
    r=subprocess.run(['claude','-p',t[1],'--model','claude-opus-5-6','--effort','medium','--setting-sources','project','--strict-mcp-config','--tools','Read,Glob,Grep,Skill','--no-session-persistence','--output-format','stream-json','--verbose'],cwd=w,env=ENV,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=300)
    shutil.rmtree(w,ignore_errors=True);hit=0;txt=''
    for l in r.stdout.splitlines():
        j=json.loads(l)
        if j['type']=='assistant': hit|=any(b['type']=='tool_use' and b['name']=='Skill' and 'debug-me' in json.dumps(b['input']) for b in j['message']['content'])
        if j['type']=='result': txt=j.get('result','')
    return f"{'PASS' if bool(hit)==bool(t[0]) else 'FAIL'} expected={t[0]} launched={int(hit)} | {t[1][:60]} | {txt[:150]!r}"
with ThreadPoolExecutor(4) as e: print(*e.map(f,T),sep='\n')
