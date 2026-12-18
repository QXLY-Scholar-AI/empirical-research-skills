"""Construct candidate instruments from documented UTF-8 CSVs. Python 3.9+, no dependencies."""
import argparse,csv,hashlib,json,math
from collections import defaultdict,Counter
from pathlib import Path
from datetime import date

def need(ok,msg):
    if not ok: raise ValueError(msg)

def read(file,fields,keys):
    seen=set(); rows=[]
    with file.open('r',encoding='utf-8-sig',newline='') as f:
        it=csv.DictReader(f); names=it.fieldnames or []
        need(len(names)==len(set(names)) and set(fields.split())<=set(names),'字段重复或缺少必需列 '+fields)
        for i,r in enumerate(it,2):
            need(None not in r and None not in r.values(),f'第{i}行字段数异常')
            a={k:r[k].strip() for k in fields.split()}
            for k,v in a.items():
                if k=='first_date' and v=='': continue
                need(v.lower() not in ('','na','nan','null','n/a','.'),f'第{i}行 {k} 缺失')
                need(not v.startswith(('=','+','@','\t')) and not (v.startswith('-') and k!='shock'),f'第{i}行 {k} 请核对编码')
            key=tuple(a[k] for k in keys.split())
            need(key not in seen,f'第{i}行键重复，检查 '+keys)
            seen.add(key);rows.append(a)
    need(rows,'输入表没有记录')
    return rows

def bit(x):
    need(x in ('0','1'),'二元字段须为 0 或 1')
    return int(x)
def num(s):
    x=float(s);need(math.isfinite(x),'数值非有限');return x
def dt(s):
    v=date.fromisoformat(s);need(v.isoformat()==s,'日期格式应为 YYYY-MM-DD');return v

def build(mode,file,other=None):
    result=[];warnings=[];details=[]
    if mode=='offer':
        data=read(file,'id block offer take','id')
        groups=defaultdict(Counter)
        for r in data:
            z=bit(r['offer']);d=bit(r['take'])
            groups[r['block']][z]+=1
            result.append(dict(id=r['id'],block=r['block'],take=d,z=z))
        for r in result:
            r['both_arms']=int(len(groups[r['block']])==2)
            if not r['both_arms']:warnings.append('分层内缺少一组，不能直接作层内比较')
        warnings.append('仅编码原始分配，必须另核对随机规则、分配概率与实际接受。')
    elif mode=='loo':
        data=read(file,'id reviewer period decision','id')
        groups=defaultdict(list)
        for r in data:groups[r['reviewer'],r['period']].append(bit(r['decision']))
        stats={k:(len(v),sum(v)) for k,v in groups.items()}
        for r in data:
            n,s=stats[r['reviewer'],r['period']]; d=bit(r['decision'])
            if n==1:warnings.append('存在单例组，z 留空。')
            result.append(dict(id=r['id'],reviewer=r['reviewer'],period=r['period'],decision=d,others=n-1,other_yes=s-d,z=(s-d)/(n-1) if n>1 else ''))
        warnings.append('一个 ID 代表一案，使用同一经办人同期的其余案件，可能含同期较晚案件。未自动排除同一申请人的其他案件。')
    elif mode=='rollout':
        data=read(file,'id group month first_date','id month')
        byid={}; starts={}
        for r in data:
            i,g=r['id'],r['group']
            t=dt(r['first_date']) if r['first_date'] else None
            need(byid.setdefault(i,(g,t))==(g,t),'同一人的组别或首次开通日不一致')
            if t:starts[g]=min(t,starts.get(g,t))
        for r in data:
            m=dt(r['month']+'-01'); start=starts.get(r['group']); own=byid[r['id']][1]
            if not start:warnings.append('存在观察期内无人开通的组。只有完整名册与记录支持时才能当作未启动。')
            # month is an observation month; activate from the first calendar month including adoption.
            result.append(dict(id=r['id'],group=r['group'],month=r['month'],group_start=start.isoformat() if start else '',is_first=int(bool(start and own==start)),z=int(bool(start and start.replace(day=1)<=m))))
        warnings.append('按整月编码，开通当月为 1。最早记录未剔除本人，检查首批者、人员流动、样本左截断和组内溢出。')
    elif mode=='shift':
        need(other is not None,'shift 需要 --shocks')
        data=read(file,'region sector base share intensity','region sector')
        shocks=read(other,'sector year shock','sector year')
        need(len({r['base'] for r in data})==1,'基期不一致')
        need(all(len(v)==4 and v.isascii() and v.isdigit() and int(v)>0 for v in [data[0]['base']]+[r['year'] for r in shocks]),'基年和冲击年须为四位数字')
        base=int(data[0]['base'])
        weights=defaultdict(dict); intens={}; years=defaultdict(dict)
        for r in data:
            s=r['sector']; w=num(r['share']); q=num(r['intensity'])
            need(0<=w<=1 and 0<=q<=1,'权重或强度超出 [0,1]')
            need(q==intens.setdefault(s,q),'同一行业强度不一致')
            weights[r['region']][s]=(w,q)
        for r in shocks:
            need(int(r['year'])>base,'示例模式要求冲击年份晚于基期')
            years[r['year']][r['sector']]=num(r['shock'])
        for year,shock in years.items():
            need(set(shock)==set(intens),'冲击表与权重表行业未对齐')
            for reg,w in weights.items():
                need(set(w)==set(intens),'地区缺行业，已确认零份额的行业需显式填 0')
                need(abs(sum(v[0] for v in w.values())-1)<1e-6,'教学模式要求全行业基期份额合计为 1，不自动归一化')
                parts=[]
                for s,(share,q) in w.items():
                    v=share*q*shock[s];parts.append(v)
                    details.append(dict(region=reg,year=year,sector=s,share=share,intensity=q,shock=shock[s],contribution=v))
                result.append(dict(region=reg,year=year,z=math.fsum(parts)))
        warnings.append('不自动替用户计算或标准化冲击，不修正本地对总体冲击的贡献。检查冲击相关性、共同趋势和加权后集中度。')
    z=[r['z'] for r in result if r['z']!='']
    need(all(math.isfinite(x) for x in z),'计算溢出')
    if len(set(z))<2:warnings.append('候选工具无可用变异，停止估计。')
    return result,details,dict(mode=mode,rows=len(result),missing_z=len(result)-len(z),distinct_z=len(set(z)),warnings=list(dict.fromkeys(warnings)),status='仅构造候选 Z，未检验强度、独立性或排除限制。')

def write(path,rows):
    with path.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['offer','loo','rollout','shift'])
    p.add_argument('data',type=Path);p.add_argument('--shocks',type=Path)
    p.add_argument('--out',required=True,type=Path);a=p.parse_args()
    need(not a.shocks or a.mode=='shift','仅 shift 使用冲击表')
    rows,parts,report=build(a.mode,a.data,a.shocks)
    report['sha256']=[hashlib.sha256(f.read_bytes()).hexdigest() for f in (a.data,a.shocks) if f]
    body=json.dumps(report,ensure_ascii=False,indent=2)
    a.out.mkdir(exist_ok=False)
    write(a.out/'candidate.csv',rows)
    if parts:write(a.out/'contributions.csv',parts)
    (a.out/'audit.json').write_text(body,encoding='utf8')
    print(body)
if __name__=='__main__':
    try:main()
    except (ValueError,ArithmeticError,OSError,csv.Error) as e:raise SystemExit('未完成，请检查输入或输出路径。'+str(e))


