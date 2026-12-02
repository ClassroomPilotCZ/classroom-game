from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import json, time, secrets, threading, pathlib, random, socket, os
ROOT=pathlib.Path(__file__).parent
BANK=[
('left','←','Left','Turn left.','Change direction to the left.','We need to change direction. Turn left, please.'),
('right','→','Right','Turn right.','Change direction to the right.','Adjust our course to the right.'),
('up','↑','Up','Fly higher.','Take the plane higher.','Increase our altitude.'),
('down','↓','Down','Fly lower.','Take the plane lower.','Reduce our altitude.'),
('faster','⏩','Faster','Fly faster.','Increase the speed.','We are behind schedule. Increase our speed.'),
('slower','⏪','Slower','Slow down.','Reduce your speed.','We are flying too fast. Reduce our speed.'),
('water','💧','Water','Give them water.','Give the passengers some water.','A passenger is thirsty. Bring them some water.'),
('food','🍽','Food','Serve the food.','Give the passengers their meals.','It is time for lunch. Serve the meals.'),
('lights','💡','Lights','Turn on the lights.','Switch on the cabin lights.','The cabin is too dark. Turn on the lights.'),
('belts','🔒','Seat belts','Fasten your seat belts.','Ask everyone to fasten their seat belts.','We expect turbulence. Make sure everyone fastens their seat belts.'),
('help','✚','Help','Help the passenger.','Help the passenger who feels ill.','A passenger is feeling unwell. Offer assistance.'),
('radio','📻','Radio','Call the tower.','Contact air traffic control.','Contact the control tower and request clearance.'),
('takeoff','🛫','Take off','Take off.','Lift the plane off the ground.','We have clearance. Take off now.'),
('gear','⚙','Wheels','Lower the wheels.','Lower the landing gear.','Prepare for landing by lowering the landing gear.'),
('land','🛬','Land','Land the plane.','Bring the plane down onto the runway.','We have clearance to land. Bring the aircraft down safely.')]
DEFAULT=[dict(zip(['id','icon','label','beginner','elementary','intermediate'],r)) for r in BANK]
rooms={}; lock=threading.RLock()
def token(): return secrets.token_urlsafe(18)
def error(msg): raise ValueError(msg)
def next_task(r, action=None):
    eligible=[p for p in r['players'] if p['id']!=r.get('target')]
    if not eligible: eligible=r['players']
    low=min(p['turns'] for p in eligible); p=random.choice([p for p in eligible if p['turns']==low])
    choices=[a for a in r['bank'] if a['id'] not in ('takeoff','gear','land') and a.get('enabled',True)]
    if not action: action=random.choice([a for a in choices if a['id']!=r.get('action')] or choices or [a for a in r['bank'] if a['id']=='slower'])['id']
    r['target']=p['id']; r['action']=action; r['serial']+=1

def tick(r):
    if r['status']!='running': return
    if time.time()>=r['deadline'] and r['phase']!='landing':
        r['phase']='landing'; r['landing_step']=0; r['sender']='teacher'; next_task(r,'slower'); r['notice']='Final approach! Teacher, relay the first landing command.'; r['deadline']=time.time()+60
    elif r['phase']=='landing' and time.time()>=r['deadline']:
        r['status']='ended'; r['notice']='Mission ended: landing challenge timed out.'

def view(r, key):
    tick(r); teacher=key==r['teacher']; player=next((p for p in r['players'] if p['key']==key),None)
    role='teacher' if teacher else 'player' if player else 'display'
    target=next((p for p in r['players'] if p['id']==r.get('target')),None)
    a=next((a for a in r['bank'] if a['id']==r.get('action')),None)
    cansee=teacher or (player and player['id']==r.get('sender'))
    return dict(code=r['code'],role=role,me=player['id'] if player else None,status=r['status'],phase=r['phase'],fuel=r['fuel'],score=r['score'],streak=r['streak'],serial=r['serial'],remaining=(max(0,int(r.get('paused_left',0) if r['status']=='paused' else r.get('deadline',0)-time.time()))+(60 if r['phase']!='landing' and r['status'] in ('running','paused') else 0)) if r['status'] in ('running','paused') else 0,notice=r['notice'],last=r.get('last'),event=r.get('event',0),players=[{k:p[k] for k in ('id','name','turns')} for p in r['players']],active=bool(player and target and player['id']==target['id'] and r['status']=='running'),instruction={'name':target['name'],'text':a[r['level']]} if cansee and target and a and r['status']=='running' else None,buttons=[{k:a[k] for k in ('id','icon','label')} for a in r['bank'] if a.get('enabled',True)],bank=r['bank'] if teacher else None)

class Handler(BaseHTTPRequestHandler):
 def reply(self,data,status=200):
    b=json.dumps(data).encode(); self.send_response(status); self.send_header('Content-Type','application/json'); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(b)
 def do_GET(self):
    u=urlparse(self.path)
    if u.path=='/api/state':
      q=parse_qs(u.query)
      with lock:
       r=rooms.get(q.get('code',[''])[0]); self.reply(view(r,q.get('key',[''])[0])) if r else self.reply({'error':'Room not found'},404)
    elif u.path in ('/','/index.html'):
      b=(ROOT/'index.html').read_bytes(); self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.end_headers(); self.wfile.write(b)
    else: self.send_error(404)
 def do_POST(self):
    try:
      n=int(self.headers.get('Content-Length','0')); 
      if n>100000: error('Request too large')
      d=json.loads(self.rfile.read(n)); op=self.path.split('/')[-1]
      with lock:
       if op=='create':
        for c in list(rooms):
         if time.time()-rooms[c]['created']>21600: del rooms[c]
        code=str(secrets.randbelow(900000)+100000)
        while code in rooms: code=str(secrets.randbelow(900000)+100000)
        key=token(); rooms[code]=dict(code=code,teacher=key,created=time.time(),players=[],status='lobby',phase='takeoff',fuel=100,score=0,streak=0,serial=0,notice='Waiting for the crew',bank=json.loads(json.dumps(DEFAULT)),level='beginner',event=0)
        return self.reply(dict(code=code,key=key))
       r=rooms.get(str(d.get('code','')))
       if not r: error('Room not found')
       tick(r); key=d.get('key'); teacher=key==r['teacher']; p=next((p for p in r['players'] if p['key']==key),None)
       if op=='join':
        if r['status']!='lobby': error('The mission has already started')
        name=str(d.get('name','')).strip()[:40]
        if not name: error('Enter a first name')
        if len(r['players'])>=30: error('Room full')
        if any(x['name'].casefold()==name.casefold() for x in r['players']): error('Name already taken; add an initial')
        p=dict(id=token(),key=token(),name=name,turns=0); r['players'].append(p); return self.reply(dict(code=r['code'],key=p['key']))
       if op=='answer':
        if not p or r['status']!='running' or p['id']!=r['target'] or d.get('serial')!=r['serial']: error('Wait for your turn')
        if d.get('action')==r['action']:
         r['score']+=10; r['streak']+=1; p['turns']+=1; r['last']=r['action']; r['event']+=1; r['notice']='Correct! +10 crew points'; r['sender']=p['id']
         if r['streak']%5==0: r['fuel']=min(100,r['fuel']+10); r['notice']+=' • +10% fuel bonus'
         if r['phase']=='takeoff': r['phase']='cruise'; next_task(r)
         elif r['phase']=='landing':
          r['landing_step']+=1
          if r['landing_step']==3: r['status']='won'; r['notice']='Safe landing! Mission complete.'
          else: next_task(r,['slower','gear','land'][r['landing_step']])
         else: next_task(r)
        else:
         r['fuel']=max(0,r['fuel']-r['penalty']); r['streak']=0; r['notice']='Incorrect action • fuel lost • try again'; r['serial']+=1
         if r['fuel']==0: r['status']='ended'; r['notice']='Out of fuel. Emergency landing. Mission over.'
       elif teacher:
        if op=='start':
         if r['status']!='lobby': error('Reset first')
         if not r['players']: error('At least one pupil must join')
         bank=d.get('bank',DEFAULT)
         if not isinstance(bank,list) or {a['id'] for a in bank}!={a['id'] for a in DEFAULT}: error('Invalid command bank')
         for a in bank:
          if not all(isinstance(a.get(k),str) and 0<len(a[k])<=250 for k in ('id','icon','label','beginner','elementary','intermediate')): error('Complete every command field')
          if a['id'] in ('takeoff','slower','gear','land'): a['enabled']=True
         r.update(bank=bank,level=d.get('level','beginner'),penalty=max(1,min(25,int(d.get('penalty',5)))),status='running',phase='takeoff',fuel=100,score=0,streak=0,sender='teacher',deadline=time.time()+max(30,min(1800,int(d.get('duration',600)))),notice='Teacher, give the first command.',last=None)
         if r['level'] not in ('beginner','elementary','intermediate'): r['level']='beginner'
         next_task(r,'takeoff')
        elif op=='pause' and r['status']=='running': r['paused_left']=max(0,r['deadline']-time.time()); r['status']='paused'; r['notice']='Mission paused'
        elif op=='resume' and r['status']=='paused': r['deadline']=time.time()+r['paused_left']; r['status']='running'; r['notice']='Mission resumed'
        elif op=='reset':
         r.update(status='lobby',phase='takeoff',fuel=100,score=0,streak=0,notice='Waiting for the crew',target=None,action=None,last=None,event=r['event']+1); r['serial']+=1
         for p in r['players']: p['turns']=0
        else: error('Action unavailable')
       else: error('Not authorised')
       self.reply(view(r,key))
    except (ValueError,KeyError,TypeError) as e: self.reply({'error':str(e)},400)
 def log_message(self,*args): pass
if __name__=='__main__':
 port=int(os.environ.get('PORT','8000')); print(f'Sky Crew: http://localhost:{port}',flush=True)
 try:
  s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.connect(('192.0.2.1',80)); print(f'Classroom devices: http://{s.getsockname()[0]}:{port}',flush=True); s.close()
 except OSError: pass
 ThreadingHTTPServer(('0.0.0.0',port),Handler).serve_forever()
