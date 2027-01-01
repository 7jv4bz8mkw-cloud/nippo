# events/<番号>.json の形を確かめる。python3 events/kit/check.py
import json,re,glob,os,sys,datetime
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V=json.load(open(D+'/kit/venues.json',encoding='utf-8')); bad=0
def m(x): a=re.fullmatch(r'(\d{1,2}):([0-5]\d)',x or ''); return int(a[1])*60+int(a[2]) if a else None
def day(x):
    try: return datetime.date.fromisoformat(x or '')
    except ValueError: return None
for c in sorted(V):
    E=[]
    try: j=json.load(open(f'{D}/{c}.json',encoding='utf-8'))
    except Exception as e: print(c,'読めない',e); bad+=1; continue
    if j.get('area')!=V[c]['pref']: E.append('県の名前')
    if not(day(j.get('updated')) and day(j.get('from')) and day(j.get('until')) and j['from']<=j['until']): E.append('updated / from / until')
    if bool(V[c]['unread'])!=bool(j.get('part')): E.append('part と unread が合わない')
    ds=[d['date'] for d in j['days']]
    if ds!=sorted(set(ds)): E.append('日付の並び・重なり')
    for d in j['days']:
        if not(j['from']<=d['date']<=j['until']): E.append(d['date']+' が期間の外')
        seen=set()
        for e in d['ev']:
            t=f"{d['date']} {e.get('n')}"
            for k in('n','s','v','sv','p','ps'):
                if not e.get(k): E.append(t+': '+k)
            if (e.get('n'),e.get('v')) in seen: E.append(t+': 重なり')
            seen.add((e.get('n'),e.get('v')))
            if not e.get('b') and not e.get('t'): E.append(t+': b も t も無い')
            for b in e.get('b') or []:
                o,s,f=(b+[None]*3)[:3]
                if m(s) is None or m(f) is None or not 0<m(f)-m(s)<=780 or (o and (m(o) is None or m(o)>m(s))): E.append(f'{t}: 時刻 {b}')
    print(c,V[c]['pref'],sum(len(d['ev']) for d in j['days']),'件','〜'+str(j.get('until')),'NG '+' / '.join(E) if E else 'OK'); bad+=len(E)
sys.exit(bad>0)
