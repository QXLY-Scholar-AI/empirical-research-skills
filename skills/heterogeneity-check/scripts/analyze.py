"""Heterogeneity checks for independent observations with binary treatment."""
import argparse,csv,json,hashlib
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.stats import t, f

def check(condition,note):
    if not condition: raise ValueError(note)

def fit(y,x):
    n,k=x.shape
    check(n>k and np.linalg.matrix_rank(x)==k,'设计矩阵不满秩或样本不足')
    check(np.linalg.cond(x)<1e10,'矩阵病态，请核查变量尺度和共线性')
    a=np.linalg.pinv(x)
    b=a@y
    h=np.sum(x*a.T,axis=1)
    check(np.max(h)<1-1e-9,'存在杠杆值为 1 的记录')
    v=a*((y-x@b)/(1-h))
    return b,v@v.T,n-k

def contrast(model,w):
    b,v,df=model
    effect=float(w@b); var=float(w@v@w)
    check(var>1e-18,'对比的标准误为零或不可计算')
    se=float(np.sqrt(var)); margin=float(t.ppf(.975,df)*se)
    return dict(estimate=effect,se=se,ci95=[effect-margin,effect+margin],p=float(2*t.sf(abs(effect/se),df)))

def grouped(y,d,g,ref):
    labels=sorted(set(g))
    check(2<=len(labels)<=20,'组数须为 2–20，连续变量请用 slope')
    check(ref in labels,'指定参考组不存在')
    labels.remove(ref);labels.insert(0,ref)
    size=len(labels)
    z=np.column_stack([g==v for v in labels]).astype(float)
    counts=[(int(np.sum((g==v)&(d==0))),int(np.sum((g==v)&(d==1)))) for v in labels]
    check(min(min(k) for k in counts)>=2,'每组的处理、对照两侧均至少需要两人')
    m=fit(y,np.column_stack((z,z*d[:,None])))
    weights=np.eye(size*2)[size:]
    results=[]
    for i,name in enumerate(labels):
        n0,n1=counts[i]
        row=dict(group=str(name),n_control=n0,n_treated=n1,effect=contrast(m,weights[i]))
        if i: row['minus_reference']=contrast(m,weights[i]-weights[0])
        results.append(row)
    # Holm correction across all planned contrasts to the reference in this single run.
    others=sorted(results[1:],key=lambda r:r['minus_reference']['p'])
    running=0.
    for j,row in enumerate(others):
        c=row['minus_reference']
        running=max(running,min(1.,(len(others)-j)*c['p']))
        c['p_holm']=running
    b,v,df=m
    r=weights[1:]-weights[0]; delta=r@b; cov=r@v@r.T
    check(np.linalg.matrix_rank(cov)==size-1,'联合检验协方差奇异')
    stat=float(delta@np.linalg.solve(cov,delta)/(size-1))
    return dict(groups=results,reference=str(ref),joint_equal_effects=dict(F=stat,df1=size-1,df2=df,p=float(f.sf(stat,size-1,df))),small_cell=min(min(k) for k in counts)<20)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('mode',choices=['group','slope','learn'])
    ap.add_argument('input',type=Path)
    for k in ['id','treatment','outcome','out']:ap.add_argument('--'+k,required=True)
    ap.add_argument('--by');ap.add_argument('--reference')
    ap.add_argument('--features',nargs='+');ap.add_argument('--seed',type=int,default=42)
    a=ap.parse_args()
    if a.mode=='learn':
        check(a.features and not a.by and not a.reference,'learn 只接收 --features 作为基线特征')
        extra=a.features
    else:
        check(a.by and not a.features,'group 和 slope 需指定 --by')
        check(bool(a.reference)==(a.mode=='group'),'group 需指定 --reference，slope 不需要')
        extra=[a.by]
    names=[a.id,a.treatment,a.outcome]+extra
    check(len(names)==len(set(names)),'字段角色重叠')
    with a.input.open(encoding='utf-8-sig',newline='') as stream:
        read=csv.DictReader(stream); header=read.fieldnames or []
        check(len(set(header))==len(header) and set(names)<=set(header),'缺少列或表头有重复')
        rows=[]
        for i,r in enumerate(read,2):
            check(None not in r and None not in r.values(),f'记录 {i} 列数错误')
            row=[r[k].strip() for k in names]
            check(all(c.lower() not in ('','nan','na','null','none','n/a','.') for c in row),f'记录 {i} 有缺失值')
            rows.append(row)
    n=len(rows)
    check(n>0 and len(set(r[0] for r in rows))==n,'数据为空或 ID 重复。面板或聚类数据不能直接使用本脚本。')
    def numbers(v):
        try:x=np.asarray(v,dtype=float)
        except ValueError:raise ValueError('数值列含非数字')
        check(np.isfinite(x).all(),'非有限数值')
        return x
    d,y=numbers([r[1:3] for r in rows]).T
    check(set(d)=={0.,1.},'处理须为 0/1，且两类均存在')
    report=dict(mode=a.mode,n=n,fields=names,input_hash=hashlib.sha256(a.input.read_bytes()).hexdigest(),inference='OLS HC3，独立单位，双侧 t 与近似 Wald F。置信区间未作多重校正。无控制、权重或聚类。')
    if a.mode=='group':
        report.update(grouped(y,d,np.array([r[3] for r in rows]),a.reference))
    elif a.mode=='slope':
        x=numbers([r[3] for r in rows]);center=float(x.mean());x=x-center
        common=[max(x[d==i].min() for i in (0,1)),min(x[d==i].max() for i in (0,1))]
        check(common[1]>common[0],'两组连续变量没有共同支持区间')
        m=fit(y,np.column_stack((np.ones(n),d,x,d*x)))
        report.update(center=center,interaction_per_unit=contrast(m,np.array([0.,0,0,1])),effects=[])
        for z in np.quantile(x,[.25,.50,.75]):
            row=dict(value=float(z+center),in_overlap=bool(common[0]<=z<=common[1]))
            if row['in_overlap']:row.update(contrast(m,np.array([0.,1,0,z])))
            report['effects'].append(row)
    else:
        # One honest split for demonstration in an individually randomized trial.
        x=numbers([r[3:] for r in rows])
        order=np.random.default_rng(a.seed).permutation(n)
        train,test=np.split(order,[n//2])
        xx=np.column_stack((np.ones(n),x))
        predictions=[]
        for tr in (0,1):
            ix=train[d[train]==tr]
            check(len(ix)>2*xx.shape[1] and np.linalg.matrix_rank(xx[ix])==xx.shape[1],'训练集不足或基线特征共线')
            predictions.append(xx@np.linalg.lstsq(xx[ix],y[ix],rcond=None)[0])
        score=predictions[1]-predictions[0];cut=float(np.median(score[train]))
        check(float(np.ptp(score[train]))>1e-9,'训练集预测差异缺少变异')
        g=np.where(score[test]>cut,'high','low')
        report.update(seed=a.seed,n_train=len(train),n_test=len(test),cut=cut,note='仅探索。独立随机分配，单次分样，线性 T-learner，按训练集预测差异中位数分组，仅用验证集估计。未实现重复分样推断。')
        report.update(grouped(y[test],d[test],g,'low'))
    body=json.dumps(report,ensure_ascii=False,allow_nan=False,indent=2)
    with Path(a.out).open('x',encoding='utf8') as stream:stream.write(body+'\n')
    print(body)
if __name__=='__main__':
    try:main()
    except (ValueError,OSError,ArithmeticError,csv.Error,np.linalg.LinAlgError) as err:raise SystemExit('未完成。'+str(err))

