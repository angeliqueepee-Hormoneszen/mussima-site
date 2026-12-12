# Assemble <lang>.json from auto.json + work/<lang>/c*.tsv  (lines: index<TAB>translation, "\n" = newline, "=" = unchanged)
import json,glob,sys,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
lang=sys.argv[1]
S=json.load(open('strings.json',encoding='utf-8'))
out=dict(json.load(open('auto.json',encoding='utf-8')))
if os.path.exists('work/keep.json'): out.update(json.load(open('work/keep.json',encoding='utf-8')))
old=json.load(open(f'{lang}.json',encoding='utf-8')) if os.path.exists(f'{lang}.json') else {}
n=0
for f in sorted(glob.glob(f'work/{lang}/c*.tsv')):
    for ln,line in enumerate(open(f,encoding='utf-8'),1):
        line=line.rstrip('\n')
        if not line.strip(): continue
        i,t=line.split('\t',1)
        t=t.replace('\\\\','\x00').replace('\\n','\n').replace('\x00','\\')
        out[S[int(i)]]=t; n+=1
for k,v in old.items():
    if k not in out: out[k]=v
json.dump(out,open(f'{lang}.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(lang,n,'translated,',len(out),'entries /',len(S))
