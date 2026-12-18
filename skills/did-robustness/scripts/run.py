"""Panel group-time DID sensitivity checks. See references/runner.md."""
import argparse, json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit
from scipy.stats import t as student

def require(ok, why):
    if not ok:
        raise ValueError(why)

def estimate(y, d, x, dr):
    """ATT and additive influence contributions for one paired 2x2 panel."""
    n = int(d.sum())
    require(n >= 2 and (~d).sum() > x.shape[1]+1, '处理或对照配对数不足')
    if x.shape[1]:
        scale=x.std(0)
        require((scale>0).all(), '协变量无变异')
        x=(x-x.mean(0))/scale
    X=np.column_stack([np.ones(len(d)),x])
    Z=X[~d]
    require(np.linalg.cond(Z)<1e7, '对照组协变量共线或病态')
    r=y-X@np.linalg.lstsq(Z,y[~d],rcond=None)[0]
    a=r[d].mean()
    psi=d*(r-a)/n
    grad=-X[d].mean(0)
    b=0.
    info={}
    if dr:
        gamma=np.zeros(X.shape[1])
        for _ in range(60):
            p=expit(X@gamma)
            H=X.T@(X*(p*(1-p))[:,None])
            step=np.linalg.solve(H,X.T@(d-p))
            if max(abs(step)) < 1e-9:
                break
            gamma+=step
        else:
            raise ValueError('倾向得分未收敛')
        require(p.max()<1-1e-8 and p.min()>1e-8, '疑似完全分离或极端概率')
        w=(~d)*p/(1-p)
        w/=w.sum()
        info={'min_p':p.min(),'max_p':p.max(),'control_ess':1/(w@w),'max_weight':w.max()}
        b=w@r
        psi-=w*(r-b)
        grad+=w@X
        psi-=(d-p)*(X@np.linalg.solve(H,(w*(r-b))@X))
    psi[~d]+=r[~d]*(Z@np.linalg.solve(Z.T@Z,grad))
    require(np.isfinite(psi).all() and np.isfinite(a-b),'数值异常')
    return a-b,psi,info

def run(data,c,out):
    uid,time,g,y=[c[k] for k in ['id','time','first','outcome']]
    require(len({uid,time,g,y})==4,'四个主字段须不同')
    require(c.get('absorbing') is True and c.get('no_anticipation') is True,'仅支持一次进入、持续有效且无预期的政策，请先核对设计')
    keys={'id','time','first','outcome','absorbing','no_anticipation','controls','extra','clean','verified','composition','cluster','higher','status','methods'}
    require(not set(c)-keys, '未知配置字段 '+str(set(c)-keys))
    f=Path(data)
    if f.suffix.lower()=='.dta':
        a=pd.read_stata(f,convert_categoricals=False)
    else:
        require(f.suffix.lower()=='.csv','请使用 UTF-8 CSV 或 dta')
        a=pd.read_csv(f,dtype=str,encoding='utf-8-sig',keep_default_na=False).replace('',np.nan)
    base=c.get('controls',[])
    extra=c.get('extra',[])
    cl=c.get('cluster',uid)
    methods=c.get('methods',list(range(1,9)))
    require(isinstance(base,list) and isinstance(extra,list) and isinstance(methods,list)
            and all(i in range(1,9) for i in methods),'controls、extra、methods 必须为列表，编号为 1 至 8')
    require(len(set(base+extra))==len(base+extra) and not set(base+extra)&{uid,time,g,y,c.get('status')},'协变量重复或含主字段')
    require(cl not in [g,time,y],'请指定真实聚类标识')
    missing=set([uid,time,g,y,cl]+base+([c['status']] if 'status' in c else []))-set(a.columns)
    require(not missing,'数据缺少基准字段 '+str(missing)+'，请核对配置')
    require(a[[uid,time,g,cl]].notna().all().all(),'ID、期、首次处理、聚类不可缺失，未处理用 0')
    for col in [time,g,y]+base:
        a[col]=pd.to_numeric(a[col],errors='raise')
        require(np.isfinite(a[col].dropna()).all(),col+' 含无穷值')
    require((a[time]>0).all() and (a[g]>=0).all() and ((a[[time,g]]%1)==0).all().all(),'时间须为正整数，首次处理须为非负整数')
    require(not a.duplicated([uid,time]).any(),'单位与时间重复，请先核对观测层级')
    years=sorted(a[time].astype(int).unique().tolist())
    require(len(years)>1 and years[-1]-years[0]+1==len(years),'需连续时期，请核对时间编码')
    require(not ((a[g]>0)&(a[g]<=years[0])).any(),'存在缺少政策前期的批次')
    if 'status' in c:
        require((pd.to_numeric(a[c['status']])==((a[g]>0)&(a[time]>=a[g])).astype(int)).all(),'处理状态与首次处理冲突，可能存在退出或反复处理')
    grp=a.groupby(uid,sort=False,observed=True)
    meta=a.drop_duplicates(uid).set_index(uid,drop=False).rename_axis(None)
    def fixed(cols):
        for col in cols:
            require(grp[col].nunique(dropna=False).max()==1,col+' 必须为单位内恒定值')
    fixed([g,cl]+base)
    G=meta[g].to_numpy()
    cohorts=sorted(int(v) for v in set(G) if 0<v<=years[-1])
    require(cohorts and np.any(G==0),'需有窗内处理批次和明确未处理组（0）')
    def wide(col):
        w=a.pivot(index=uid,columns=time,values=col).reindex(index=meta.index,columns=years)
        z=w.apply(pd.to_numeric,errors='raise').to_numpy(dtype=float)
        require(not np.isinf(z).any(),col+' 含无穷值')
        return z
    Y=wide(y)
    cells=[(h,j) for h in cohorts for j in years if j>=h]
    rows=[]; detail=[]
    def spec(tag,label,method,subset=None):
        target=c.get('composition') if method==8 else y
        group=c.get('higher') if method==7 else cl
        result={'规格':tag,'检验':label,'结果变量':target,'聚类':group}
        try:
            keep=np.ones(len(G),bool)
            cov=base.copy()
            if method in (1,3):
                key='clean' if method==1 else 'verified'
                col=c[key]
                fixed([col])
                flag=pd.to_numeric(meta[col]).to_numpy()
                relevant=G==0 if method==1 else (G>0)&(G<=years[-1])
                require(np.isin(flag[relevant],[0,1]).all(),col+' 相关组须为0或1')
                keep=~relevant|(flag==1)
                require(not keep.all(),'没有被排除的单位')
            if method==4:
                keep=np.isfinite(Y).all(1)
                require(not keep.all(),'结果面板已平衡')
            if method==5:
                require(extra,'需提供政策前额外变量 extra')
                fixed(extra)
                cov+=extra
            if method==6:
                require(base,'无协变量时与简单差分重复')
            if method==7:
                require(group and group!=cl and group not in [time,g,y],'需提供另一层级 higher')
                fixed([group])
                require(meta[group].notna().all() and meta.groupby(cl,observed=True)[group].nunique().max()==1 and meta[group].nunique()<meta[cl].nunique(),'更高聚类须完整、嵌套且更粗')
            if method==8:
                require(target and target not in [uid,y,time,g,c.get('status')]+cov,'需提供独立构成指标 composition')
            B=wide(target) if method==8 else Y
            X=meta[cov].apply(pd.to_numeric).to_numpy(dtype=float)
            require(np.isfinite(X).all(),'协变量缺失，请先固定共同样本')
            cluster=meta[group].to_numpy()
            tasks=cells if subset is None else subset
            parts=[]; used=np.zeros(len(G),bool); treated=used.copy(); compared=used.copy()
            for h,j in tasks:
                b=h-1
                change=B[:,j-years[0]]-B[:,b-years[0]]
                ctrl=G>max(j,h) if method==2 else G==0
                ix=keep&np.isfinite(change)&((G==h)|ctrl)
                d=G[ix]==h
                rec={'规格':tag,'批次':h,'期':j,'参照期':b,'处理数':int(d.sum()),'对照数':int((~d).sum())}
                try:
                    v,psi,info=estimate(change[ix],d,X[ix],method==6)
                except (ValueError,np.linalg.LinAlgError) as err:
                    detail.append({**rec,'原因':str(err)})
                    continue
                detail.append({**rec,'ATT':v,**info})
                used|=ix; treated|=ix&(G==h); compared|=ix&ctrl
                parts.append(((h,j),np.flatnonzero(ix),d,v,psi,info))
            require(parts,'没有可估计的批次与时期组合，详见 cells.csv')
            mass=sum(int(p[2].sum()) for p in parts)
            att=sum(p[2].sum()*p[3] for p in parts)/mass
            influence=np.zeros(len(G))
            alerts=[]
            for _,ind,d,v,psi,info in parts:
                influence[ind]+=(d.sum()*psi+d*(v-att))/mass
                if info and (info['max_weight']>.1 or info['control_ess']<20 or info['max_p']>.99):
                    alerts.append('检查重叠与权重')
            sums=pd.Series(influence[used]).groupby(cluster[used],observed=True).sum()
            m=len(sums); mt=len(pd.unique(cluster[treated]))
            mc=len(pd.unique(cluster[compared]))
            result.update({'估计值':att,'单位数':int(used.sum()),'处理单位期':mass,'组合数':len(parts),'计划组合':len(tasks),'簇数':m,'处理簇':mt,'对照涉及簇':mc})
            if len(parts)!=len(tasks): alerts.append('只覆盖部分组合，勿直接比较')
            if m<30 or min(mt,mc)<10: alerts.append('簇少，区间仅供诊断')
            if m>=2 and min(mt,mc)>=2:
                se=np.linalg.norm(sums)*np.sqrt(m/(m-1))
                if se>1e-13:
                    half=student.ppf(.975,m-1)*se
                    result.update({'SE':se,'下限95':att-half,'上限95':att+half})
                else: alerts.append('方差退化')
            else: alerts.append('簇不足，不给区间')
            result.update({'状态':'已估计','提示':'；'.join(dict.fromkeys(alerts))})
            rows.append(result)
            return [p[0] for p in parts]
        except (KeyError,ValueError,TypeError) as err:
            rows.append({**result,'状态':'未运行','提示':('缺配置或数据列 ' if isinstance(err,KeyError) else '')+str(err)})
            return []
    support=spec('B','基准回归调整',0)
    labels=['限制对照组','仅用后续批次作对照','核实实施日期','平衡面板','增加基期控制','双重稳健','更高层级聚类','构成诊断']
    if support:
        for i,label in enumerate(labels,1):
            if i not in methods:
                rows.append({'规格':str(i),'检验':label,'状态':'未选择'})
                continue
            subset=spec(str(i),label,i,support)
            if subset and subset!=support:
                spec('B'+str(i),'同批次同期间基准',0,subset)
        for lag in range(2,min(5,len(years))+1):
            tasks=[(h,h-lag) for h in cohorts if h-lag>=years[0]]
            if tasks: spec('P'+str(lag),'前期差异（相对 -1）',0,tasks)
    out=Path(out)
    out.mkdir(parents=True,exist_ok=False)
    pd.DataFrame(rows).to_csv(out/'results.csv',index=False,encoding='utf-8-sig')
    pd.DataFrame(detail).to_csv(out/'cells.csv',index=False,encoding='utf-8-sig')
    (out/'config.json').write_text(json.dumps(c,ensure_ascii=False,indent=2),encoding='utf8')
    lines=['# 分批 DID 检验记录','','输入 SHA256 '+hashlib.sha256(f.read_bytes()).hexdigest(),'',
           '|规格|项目|估计值|SE|95% 区间|单位数|簇数|状态及警示|','|---|---|---:|---:|---|---:|---:|---|']
    for r in rows:
        def fmt(k): return format(r[k],'.5g') if k in r else '—'
        ci=fmt('下限95')+' 至 '+fmt('上限95') if 'SE' in r else '—'
        lines.append(f"|{r['规格']}|{r['检验']}|{fmt('估计值')}|{fmt('SE')}|{ci}|{fmt('单位数')}|{fmt('簇数')}|{r['状态']} {r.get('提示','')}|")
    lines+=['','B 为脚本基准。B 加编号给出相同批次和时期的基准，单位与权重仍可能变化。P 为政策前差异，只作诊断。第 8 项使用另一结果变量。','',
            '按有效处理单位期加权。区间为单项近似区间，不作多重比较调整。请结合 cells.csv 检查覆盖、权重及未估计原因。缺少前期行时无法检查前趋势。不能据此自动判定因果关系。']
    (out/'report.md').write_text('\n'.join(lines),encoding='utf8')
    print(out/'report.md')
    require(support,'基准失败，请检查输出目录中的记录')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ['data','config','out']: p.add_argument(k)
    args=p.parse_args()
    run(args.data,json.loads(Path(args.config).read_text(encoding='utf-8-sig')),args.out)
