import sys,os,glob,collections,json; sys.path.insert(0,os.path.dirname(__file__))
sys.stdout.reconfigure(encoding='utf-8')
from encode import tokenize, encode_string, build_table, W, MAXL
import vwf
from build_font import build, RESERVED, NAMESLOTS
from fontmap import script_codes
CAP=450-len(RESERVED)-NAMESLOTS
def load(fn):
    d={}
    for line in open(fn,encoding='utf-8'):
        line=line.rstrip('\n')
        if not line or line.startswith('#'): continue
        k,t=line.split('\t',1); d[int(k)]=t
    return d
def choose_inventory(texts):
    chars=sorted(set(''.join(texts))-{'\\'} | set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,!?\'"-:;()&/~ '))
    inv=list(chars); invs=set(inv)|{'\u2665'}
    import vwf
    flat=[t.replace('\\n',' ') for t in texts]
    while len(inv)<CAP:
        c=collections.Counter()
        for t in flat:
            for w in [t]:
                toks=tokenize(w,invs)
                for a,b in zip(toks,toks[1:]):
                    if len(a)==1 and len(b)==1 and a!='\u2665' and b!='\u2665' and vwf.width(a+b)<=16: c[a+b]+=1
        add=[p for p,_ in c.most_common(min(25,CAP-len(inv)))]
        if not add: break
        inv+=add; invs.update(add)
    return inv
def main():
    scripts={os.path.basename(f)[:-4]:load(f) for f in glob.glob('script_en/[A-Z]*.txt')}
    import progpatch
    texts=[t for s in scripts.values() for t in s.values()]+[t for t in progpatch.load().values() if t]
    inv=choose_inventory(texts); invs=set(inv)|{'♥'}
    size,tok=build(inv)
    print('font',size,'tokens',len(inv))
    errs=0
    for name,tr in scripts.items():
        orig=script_codes(open('files/%s.BIN'%name,'rb').read())
        out=[]
        for i in range(len(orig)):
            if i not in tr: print('MISSING',name,i); errs+=1; out.append([0xffff]); continue
            try: codes,lines=encode_string(tr[i],invs,tok)
            except ValueError as e: print('ERR',name,i,e); errs+=1; codes,lines=encode_string(tr[i],invs,tok,strict=False)
            out.append(codes)
        data=build_table(out)
        if name=='OPENMESS': data+=b'\xff\xff'
        open('files_out/%s.BIN'%name,'wb').write(data)
        print(name,len(data),'orig',os.path.getsize('files/%s.BIN'%name))
    json.dump(inv,open('build/inventory.json','w',encoding='utf-8'),ensure_ascii=False)
    import vwfpatch
    vwfpatch.main('files/0','files_out/0')
    errs+=progpatch.main('files_out/0', slack=(0x2f2ca,0x2f318))
    import namepatch; namepatch.main('files_out/0')
    import grpfiles; grpfiles.main()
    import warnpatch; warnpatch.main()
    import optpatch; optpatch.main()
    import matchpatch; matchpatch.main()
    import imgpatch; imgpatch.main()
    import labelpatch; labelpatch.main('files_out/0'); labelpatch.count_template('files_out/0'); labelpatch.ms_redirect('files_out/0')
    import captions; captions.main('files_out/0')
    import creditpatch; creditpatch.main()
    import debugpatch; debugpatch.main('files_out/0')
    print('errors',errs)
main()
