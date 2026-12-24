"""Build a Chinese sentence review sheet and aggregate reviewed hits. Python >=3.10."""
import argparse, csv, re, random, json
from pathlib import Path
from collections import defaultdict, Counter

BASE='firm year page paragraph text'.split()
META='id firm year page paragraph before sentence after hit repeated audit'.split()
LAB=['label','evidence','note']
OUT='firm year status total hits other risk plan action action_per100 action_pct_hits any_action repeated_hits'.split()
TERMS='AI,人工智能,大模型,机器学习,深度学习,计算机视觉'

def check(ok,msg):
    if not ok: raise ValueError(msg)

def read(p,fields):
    with Path(p).open(encoding='utf-8-sig',newline='') as f:
        r=csv.DictReader(f)
        check(r.fieldnames and set(fields)<=set(r.fieldnames) and len(set(r.fieldnames))==len(r.fieldnames),'检查列名 '+str(fields))
        data=[]
        for row in r:
            check(None not in row and None not in row.values(),'CSV 列数错误')
            data.append({k:v.strip() for k,v in row.items()})
    return data

def write(p,fields,rows):
    with Path(p).open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)

def split(s):
    return [x.strip() for x in re.findall(r'[^。！？!?]+(?:[。！？!?]+[”’」』）】]*)?',s) if x.strip()]

def compile_terms(terms):
    words=[re.sub(r'\s+','',x) for x in re.split('[,，]',terms) if x.strip()]
    check(words,'至少提供一个检索词')
    # ASCII boundaries avoid e.g. AIR. Chinese characters do not count as Latin.
    return re.compile('|'.join(('(?<![A-Za-z])' if re.match('[a-zA-Z]',x) else '')+
        re.escape(x)+('(?![a-zA-Z])' if re.search('[a-zA-Z]$',x) else '') for x in words),re.I)

def prepare(data,d,terms,n,seed):
    rx=compile_terms(terms)
    check(data and n>=0,'没有文档或抽样数有误')
    units=[];docs={};seen=set();keys=set()
    for row in data:
        firm,y,p,para,t=[row[k] for k in BASE]
        key=(firm,y)
        check(firm and re.fullmatch(r'\d{4}',y),'检查企业和四位年份')
        check((key,p,para) not in keys,'重复段落键 '+str((key,p,para)))
        keys.add((key,p,para))
        status='ok' if t else 'missing'
        check(docs.setdefault(key,status)==status,'空文档与有效文档混在一起')
        if not t: continue
        s=split(t)
        check(p and para and s,'缺页码、段号或有效句')
        for j,u in enumerate(s):
            clean=re.sub(r'\s+','',u)
            hit=int(bool(rx.search(clean)))
            tag=(key,clean)
            units.append(dict(zip(META,map(str,[len(units)+1,firm,y,p,para,s[j-1] if j else '',
                        u,s[j+1] if j+1<len(s) else '',hit,int(tag in seen),0]))))
            seen.add(tag)
    rng=random.Random(seed)
    for h in ('0','1'):
        pool=[u for u in units if u['hit']==h]
        for u in rng.sample(pool,min(n,len(pool))):u['audit']='1'
    d.mkdir(parents=True,exist_ok=False)
    write(d/'documents.csv',['firm','year','status'],[dict(firm=k[0],year=k[1],status=v) for k,v in docs.items()])
    write(d/'units.csv',META,units)
    write(d/'review.csv',META+LAB,[u for u in units if u['hit']=='1'])
    write(d/'audit.csv',META+['human_label'],[u for u in units if u['audit']=='1'])
    (d/'settings.json').write_text(json.dumps(dict(terms=terms,seed=seed,audit_each=n),ensure_ascii=False),encoding='utf8')
    print('文档',len(docs),'句子',len(units),'候选',sum(int(u['hit']) for u in units))

def summarize(d,file,out):
    docs=read(d/'documents.csv',['firm','year','status'])
    units=read(d/'units.csv',META)
    targets={u['id']:u for u in units if u['hit']=='1'}
    labels={}
    for r in read(file,META+LAB):
        i=r['id']
        check(i in targets and i not in labels and all(r[k]==targets[i][k] for k in META),'重复、多出或改动的记录 '+i)
        check(r['label'] in ('0','1','2','3'),'待复核 '+i)
        check(r['evidence'] and r['evidence'] in r['sentence'],'证据不在目标句 '+i)
        check(r['note'],'缺少判定依据 '+i)
        labels[i]=r['label']
    check(labels.keys()==targets.keys(),'漏标候选句')
    groups=defaultdict(list)
    for u in units:groups[(u['firm'],u['year'])].append(u)
    rows=[]
    for doc in docs:
        g=groups[(doc['firm'],doc['year'])]
        if doc['status']=='ok':
            hits=[u for u in g if u['hit']=='1']
            c=Counter(labels[u['id']] for u in hits)
            a=c['3']
            doc.update(total=len(g),hits=len(hits),other=c['0'],risk=c['1'],plan=c['2'],action=a,
                  action_per100=round(100*a/len(g),6),action_pct_hits=round(100*a/len(hits),6) if hits else '',
                  any_action=int(a>0),repeated_hits=sum(int(u['repeated']) for u in hits))
        rows.append(doc)
    write(out,OUT,rows)
    print('已输出',out,len(rows),'行')

def demo(d):
    example='公司已上线AI质检系统。大模型客服已投入使用。计划引入AI排产。人工智能存在合规风险。行业关注机器学习。门店恢复营业。公司优化采购。库存下降。销售平稳。物流正常。'
    data=[dict(zip(BASE,['demo',str(2023+i),'1','1',t])) for i,t in enumerate([example,'门店恢复营业。',''])]
    prepare(data,d,TERMS,10,42)
    write(d/'input.csv',BASE,data)
    rows=read(d/'review.csv',META+LAB)
    for r,label,ev,why in zip(rows,'33210',['已上线','已投入使用','计划引入','合规风险','行业关注'],['系统上线','客服投用','拟开展','风险','主体是行业'],strict=True):
        r.update(label=label,evidence=ev,note=why)
    write(d/'demo_labels.csv',META+LAB,rows)
    summarize(d,d/'demo_labels.csv',d/'panel.csv')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='cmd',required=True)
    q=sub.add_parser('prepare')
    q.add_argument('input');q.add_argument('folder',type=Path)
    q.add_argument('--terms',default=TERMS);q.add_argument('--audit',type=int,default=20);q.add_argument('--seed',type=int,default=42)
    q=sub.add_parser('summarize')
    q.add_argument('folder',type=Path);q.add_argument('labels');q.add_argument('output')
    sub.add_parser('demo').add_argument('folder',type=Path)
    a=p.parse_args()
    if a.cmd=='demo':demo(a.folder)
    elif a.cmd=='prepare':prepare(read(a.input,BASE),a.folder,a.terms,a.audit,a.seed)
    else:summarize(a.folder,a.labels,a.output)
