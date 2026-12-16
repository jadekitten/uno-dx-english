import sys,re,glob
sys.stdout.reconfigure(encoding='utf-8')
for fn in sys.argv[1:]:
  d=open(fn,'rb').read(); hits=[]
  for m in re.finditer(rb'(?:[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]){5,}',d):
    try: s=m.group().decode('cp932')
    except: continue
    if sum(1 for c in s if 0x3040<=ord(c)<=0x30ff)>=3: hits.append((m.start(),s))
  if hits:
    print('==',fn,len(hits))
    for o,s in hits[:6]: print('  ',hex(o),s)
