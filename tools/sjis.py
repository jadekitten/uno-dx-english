import sys,re
sys.stdout.reconfigure(encoding='utf-8')
d=open(sys.argv[1],'rb').read()
mn=int(sys.argv[2]) if len(sys.argv)>2 else 3
for m in re.finditer(rb'(?:[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e]){%d,}'%mn,d):
  try: s=m.group().decode('cp932')
  except: continue
  if sum(1 for c in s if ord(c)>0x3000)>=2: print(hex(m.start()), s)
