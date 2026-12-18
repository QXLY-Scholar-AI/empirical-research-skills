"""Independent-unit CSV teaching checks. Standard library only, Python >=3.9."""
import argparse, math, csv, json, hashlib
from statistics import mean
from pathlib import Path

def require(cond, note):
    if not cond:
        raise ValueError(note)

def estimate(data, mode, h=None, cutoff=None):
    # data rows are numeric and aligned within a single sample.
    n=len(data)
    y=[r['y'] for r in data]
    def diff(values, key, label, base):
        a=[v for v,r in zip(values,data) if r[key]==1]
        b=[v for v,r in zip(values,data) if r[key]==0]
        require(min(len(a),len(b))>=2,'每组至少需要两个独立单位')
        base[label]={'n1':len(a),'n0':len(b),'mean1':mean(a),'mean0':mean(b),'difference':mean(a)-mean(b)}
        return mean(a)-mean(b)
    out={'mode':mode,'n':n,'status':'描述性复核。未验证识别假设，未计算正式标准误或显著性。'}
    for k in ('group','z','d'):
        if k in data[0]:
            require(all(r[k] in (0,1) for r in data),k+' 必须为 0/1。连续工具或处理请转专业程序')
    if mode in ('rct','did'):
        diff(y,'group','post',out)
        if 'before' in data[0]:
            diff([r['before'] for r in data],'group','baseline',out)
        if mode=='did':
            require('before' in data[0],'两组两期需要 before')
            out['did']=diff([r['y']-r['before'] for r in data],'group','change',out)
            out['limits']='限共同启动、两组两期、同一批单位。一期基线无法检验政策前趋势。'
        else:
            out['itt_raw']=out['post']['difference']
            out['limits']='须为简单随机分组且随访完整。不能按实际参与重新分组。'
    elif mode=='iv':
        first=diff([r['d'] for r in data],'z','first_stage',out)
        rf=diff(y,'z','reduced_form',out)
        if 'before' in data[0]:
            diff([r['before'] for r in data],'z','baseline_by_z',out)
        out['cross_counts']={f'z{z}_d{d}':sum(r['z']==z and r['d']==d for r in data) for z in (0,1) for d in (0,1)}
        if len({r['d'] for r in data})==2:
            if min(sum(r['d']==d for r in data) for d in (0,1))>=2:
                diff(y,'d','raw_by_d',out)
        require(abs(first)>1e-12,'第一阶段为零，不可计算 Wald 比值')
        out['wald_raw']=rf/first
        out['limits']='仅二元工具、单个二元处理、无控制。比值不检验强度，弱工具时可能极不稳定。另做弱工具稳健推断，核实排除限制。'
    elif mode=='rd':
        require(cutoff is not None and h is not None and math.isfinite(cutoff) and math.isfinite(h) and h>0,'请提供有限阈值和正带宽')
        def side(right,b,key):
            pairs=[(r['score']-cutoff,r[key]) for r in data if ((r['score']>=cutoff)==right and abs(r['score']-cutoff)<b)]
            distinct=len(set(x for x,_ in pairs))
            require(distinct>=3,'带宽内每侧至少需要三个不同分值，仅是计算下限')
            weights=[1-abs(x)/b for x,_ in pairs]
            sw=sum(weights)
            mx=sum(w*x for w,(x,_) in zip(weights,pairs))/sw
            my=sum(w*v for w,(_,v) in zip(weights,pairs))/sw
            den=sum(w*(x-mx)**2 for w,(x,_) in zip(weights,pairs))
            require(den>0,'局部回归缺少变异')
            slope=sum(w*(x-mx)*(v-my) for w,(x,v) in zip(weights,pairs))/den
            return {'n':len(pairs),'unique':distinct,'intercept':my-mx*slope}
        out.update(cutoff=cutoff,bandwidths=[],limits='三角核、左右局部线性、等于阈值归右。仅报告跳跃，未校正偏差。密度与协变量连续性另查。')
        for b in [h,h*.75,h*1.25]:
            row={'h':b}
            try:
                for key in ['y']+(['d'] if 'd' in data[0] else []):
                    l=side(False,b,key);r=side(True,b,key)
                    row[key]={'left':l,'right':r,'jump':r['intercept']-l['intercept']}
                if 'd' in row:
                    fs=row['d']['jump']
                    row['raw_ratio']=row['y']['jump']/fs if abs(fs)>1e-12 else None
                    row['warning']='处理跳跃过小或不精确时比值不可作因果解读。'
            except ValueError as e:
                if b==h: raise
                row['unavailable']=str(e)
            out['bandwidths'].append(row)
    else:
        raise ValueError('未知模式')
    return out

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('mode',choices=['rct','did','iv','rd'])
    ap.add_argument('csv',type=Path)
    ap.add_argument('--out',type=Path,required=True)
    for key in ['id','y','before','z','d','group','score']:
        ap.add_argument('--'+key)
    ap.add_argument('--cutoff',type=float)
    ap.add_argument('--h',type=float)
    a=ap.parse_args()
    keys={'rct':['group'],'did':['group','before'],'iv':['z','d'],'rd':['score']}[a.mode]+['id','y']
    if a.before and a.mode in ['iv','rct']:keys.append('before')
    if a.d and a.mode=='rd':keys.append('d')
    require(all(getattr(a,k) for k in keys),'需要列参数 '+', '.join('--'+k for k in keys))
    require(all(not getattr(a,k) or k in keys for k in ['group','before','z','d','score']),'存在不适用的列参数，请核对模式')
    require(a.mode=='rd' or (a.h is None and a.cutoff is None),'只有 rd 使用阈值与带宽')
    cols={k:getattr(a,k) for k in keys}
    require(len(set(cols.values()))==len(keys),'同一列不能承担不同角色')
    rows=[]; ids=set()
    with a.csv.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f)
        names=reader.fieldnames or []
        require(len(names)==len(set(names)) and set(cols.values())<=set(names),'表头重复或缺少指定字段')
        for i,r in enumerate(reader,2):
            require(None not in r and None not in r.values(),f'记录 {i} 列数异常')
            uid=r[a.id].strip()
            require(uid and uid not in ids and uid.lower() not in ('na','nan','null','.'),f'记录 {i} ID缺失或重复，请检查数据层级')
            ids.add(uid)
            try:row={k:float(r[c]) for k,c in cols.items() if k!='id'}
            except ValueError:raise ValueError(f'记录 {i} 分析字段缺失或含非数值，请先核对')
            require(all(math.isfinite(v) for v in row.values()),f'记录 {i} 存在无穷值或缺失')
            rows.append(row)
    require(rows,'无数据')
    res=estimate(rows,a.mode,a.h,a.cutoff)
    res.update(columns=cols,input_sha256=hashlib.sha256(a.csv.read_bytes()).hexdigest())
    body=json.dumps(res,ensure_ascii=False,allow_nan=False,indent=2)
    with a.out.open('x',encoding='utf8') as f:f.write(body+'\n')
    print(body)

if __name__=='__main__':
    try:main()
    except (ValueError,OSError,OverflowError,csv.Error) as e:raise SystemExit('未生成结果。'+str(e))

