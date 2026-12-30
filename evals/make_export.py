"""Turns an invented person into a realistic export: python3 evals/make_export.py p1 chatgpt|claude OUT.zip [FILLER]"""
import json,random,re,sys,zipfile
from datetime import datetime,timezone,timedelta
from pathlib import Path
R=Path(__file__).resolve().parent;p,kind,out=sys.argv[1:4];fill=int(sys.argv[4]) if len(sys.argv)>4 else 0;rnd=random.Random(p)
C=[]
for f in sorted((R/f'people/{p}/history').glob('*.md')):
    t=f.read_text();C.append((t.splitlines()[0][2:],re.search(r'Date: (\S+)',t)[1],re.findall(r'^(User|Assistant):\s*(.*?)(?=^(?:User|Assistant):|\Z)',t,re.S|re.M)))
Q=['convert {} cups to ml','what is the capital of country number {} alphabetically','fix this excel formula =SUM(A1:A{})','how long do i boil {} eggs','translate page {} of this leaflet to spanish','synonyms for the word on line {}','what does error code {} mean on a dishwasher']
W='water table engine paper light river metal garden window signal market simple copper weather number letter surface'.split()
for i in range(fill):
    d=datetime(2025,10,3)+timedelta(days=rnd.randrange(450));C.append((f'Quick question {i}',f'{d:%Y-%m-%d}',[('User',rnd.choice(Q).format(rnd.randrange(2,900))),('Assistant',' '.join(rnd.choices(W,k=150))),('User','thanks. and this text, shorten it: '+' '.join(rnd.choices(W,k=rnd.randrange(20,200)))),('Assistant',' '.join(rnd.choices(W,k=80)))]))
rnd.shuffle(C);J=[]
for n,(title,date,turns) in enumerate(C):
    t0=datetime.fromisoformat(date+'T12:00:00+00:00')
    if kind=='claude':
        J.append(dict(uuid=f'c{n}',name=title,summary='',created_at=t0.isoformat().replace('+00:00','Z'),updated_at=t0.isoformat(),account=dict(uuid='a'),chat_messages=[dict(uuid=f'c{n}m{i}',sender='human' if r=='User' else 'assistant',created_at=t0.isoformat(),content=[dict(type='thinking',thinking='HIDDEN-THINKING'),dict(type='text',text=x.strip())],attachments=[],files=[]) for i,(r,x) in enumerate(turns)]))
    else:
        m={'root':dict(id='root',message=None,parent=None),'sys':dict(id='sys',parent='root',message=dict(id='sys',author=dict(role='user'),create_time=None,content=dict(content_type='text',parts=['HIDDEN-CONTEXT']),metadata=dict(is_visually_hidden_from_conversation=True)))};prev='sys'
        for i,(r,x) in enumerate(turns):
            k=f'n{i}'
            if i==0: m['old']=dict(id='old',parent=prev,message=dict(id='old',author=dict(role='user'),create_time=t0.timestamp()+9999,content=dict(content_type='text',parts=['EDITED-AWAY']),metadata={}))
            m[k]=dict(id=k,parent=prev,message=dict(id=k,author=dict(role=r.lower()),create_time=t0.timestamp()+i,content=dict(content_type='text',parts=[x.strip()]),metadata={}));prev=k
        J.append(dict(id=f'g{n}',title=title,create_time=t0.timestamp(),update_time=t0.timestamp(),mapping=m,current_node=prev))
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    if kind=='claude': z.writestr('conversations.json',json.dumps(J));z.writestr('users.json','[]')
    else:
        for i in range(0,len(J),100): z.writestr(f'conversations-{i//100:03d}.json',json.dumps(J[i:i+100]))
        z.writestr('sectioned_conversations.json','[]');z.writestr('shared_conversations.json','[{"id":"x"}]');z.writestr('index.html','x')
print(out,len(J),'conversations')
