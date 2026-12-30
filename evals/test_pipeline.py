"""python3 evals/test_pipeline.py : quote check, failure and resume, using a fake engine (no AI)."""
import json,os,subprocess,sys,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent;T=Path(tempfile.mkdtemp());B=T/'bin';B.mkdir();bad=0
def ok(c,m):
    global bad;bad+=not c;print('PASS' if c else 'FAIL',m)
(B/'claude').write_text(f'''#!{sys.executable}
import sys,os
from pathlib import Path
p=sys.stdin.read();T=Path({str(T)!r})
if '<history>' in p:
    if (T/'break').exists(): sys.exit('usage limit reached')
    open(T/'calls','a').write('x')
    print('{{"date":"2026-01-01","chat":"a","area":"work","kind":"plan","note":"real","quote":"I said yeah of course"}}')
    print('{{"date":"2026-01-01","chat":"a","area":"work","kind":"plan","note":"fake","quote":"I have always feared failure"}}')
else: print('You said "I said yeah of course" and "I am secretly terrified of success".')
''');(B/'claude').chmod(0o755)
env={**os.environ,'PATH':f"{B}:{os.environ['PATH']}"}
subprocess.run([sys.executable,str(R/'make_export.py'),'p2','chatgpt',str(T/'e.zip'),'200'],check=True,capture_output=True)
def run(*a): return subprocess.run([sys.executable,str(R.parent/'debugme.py'),str(T/'e.zip'),'--engine','claude','--yes','--out',str(T/'w'),*a],env=env,capture_output=True,text=True)
(T/'break').touch();r=run();ok(r.returncode!=0 and 'usage limit' in r.stderr and not (T/'w/report.md').exists(),'a failed part stops the run and explains why; no partial report')
(T/'break').unlink();r=run('--resume');ok(r.returncode==0 and (T/'w/report.md').exists(),'--resume finishes the job '+r.stderr[-200:])
n=[json.loads(l) for f in (T/'w/notes').glob('*') for l in f.read_text().splitlines()]
ok(all(x['quote'] for x in n if x['note']=='real'),'real quotes kept');ok(all(not x['quote'] for x in n if x['note'].startswith('fake')),'invented quotes removed from notes')
t=(T/'w/report.md').read_text().split('Automatic check')[-1];ok('terrified of success' in t and 'yeah of course' not in t,'invented quote in the report is flagged, the real one is not')
c=(T/'calls').stat().st_size;run('--resume');ok((T/'calls').stat().st_size==c,'--resume does not pay twice for finished parts')
sys.exit(bool(bad))
