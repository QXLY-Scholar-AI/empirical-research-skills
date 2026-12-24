"""Sensitivity to exclusion violations for a just-identified linear IV model."""
import argparse
import csv
import math
from pathlib import Path


def adjust(beta, first, sd, gamma):
    if not all(map(math.isfinite, (beta, first, sd, gamma))) or sd <= 0 or first == 0:
        raise ValueError("核对单位。标准差须为正，第一阶段系数不能为零，参数须有限。")
    return beta - gamma / (first * sd)


def merge(intervals):
    result = []
    for lo, hi in sorted(intervals):
        if not result or lo > result[-1][1]:
            result.append([lo, hi])
        else:
            result[-1][1] = max(result[-1][1], hi)
    return result


def load_model(a):
    import numpy as np
    from scipy.stats import t
    if a.mode == "demo":
        print("固定种子模拟练习，不是期刊数据。")
        rng = np.random.default_rng(71)
        n = 2400
        g = np.repeat(np.arange(120), 20)
        w, z0, v, u = rng.normal(size=(4, n))
        z = z0 + .5*w
        x = .55*z + .5*w + v
        y = .16*x + .2*w + .3*v + .7*u + .3*rng.normal(size=120)[g]
        c = np.column_stack([np.ones(n), w])
    else:
        cols = [a.y, a.x, a.z] + a.controls + a.fe
        if len(set(cols)) != len(cols) or a.cluster in [a.y, a.x]:
            raise ValueError("变量角色重复，请核对列名。聚类列可与固定效应列相同。")
        with a.csv.open(encoding="utf-8-sig", newline="") as f:
            src = csv.DictReader(f)
            names = src.fieldnames or []
            if len(set(names)) != len(names) or set(cols+[a.cluster]) - set(names):
                raise ValueError("CSV 列缺失或重名。")
            rows = list(src)
        n = len(rows)
        if not n or any(not (r[k] or "").strip() or r[k].strip().lower() in
                        {".","na","nan","n/a","null"} for r in rows for k in cols+[a.cluster]):
            raise ValueError("请先锁定无缺失的基准估计样本。脚本不会自行删行。")
        def values(name):
            return [r[name].strip() for r in rows]
        y, x, z = (np.array(values(k), dtype=float) for k in [a.y, a.x, a.z])
        g = np.unique(values(a.cluster), return_inverse=True)[1]
        blocks = [np.ones(n)] + [np.array(values(k), dtype=float) for k in a.controls]
        for key in a.fe:
            labels, idx = np.unique(values(key), return_inverse=True)
            if n*(len(blocks)+len(labels)) > 5000000 or len(labels)>500:
                raise ValueError("固定效应维度过大，请改用原项目的吸收估计器与推断程序。")
            blocks.extend((idx==i).astype(float) for i in range(1,len(labels)))
        c = np.column_stack(blocks)
    k = c.shape[1]+1
    groups = int(g.max())+1
    if n <= k or groups < 2 or not np.isfinite(np.column_stack([c,y,x,z])).all():
        raise ValueError("核对非有限值、残差自由度和聚类数。")
    if np.linalg.matrix_rank(c) < k-1:
        raise ValueError("控制变量与固定效应共线。")
    q = np.linalg.qr(c,mode="reduced")[0]
    def resid(v):
        return v-q@(q.T@v)
    yr,xr,zr = map(resid,[y,x,z])
    if any(np.linalg.norm(r)<=1e-10*np.linalg.norm(v) for v,r in ((z,zr),(x,xr))):
        raise ValueError("变量残差变异不足。")
    sd = float(np.std(zr,ddof=1))
    zx = zr@xr
    zz = zr@zr
    pi = zx/zz
    if abs(zx) <= 1e-12*np.linalg.norm(zr)*np.linalg.norm(xr):
        raise ValueError("第一阶段接近零，常规 Wald 推断不可靠。")
    corr = groups/(groups-1)*(n-1)/(n-k)
    def cluster_se(err, denom):
        sums = np.bincount(g, weights=zr*err)
        return math.sqrt(corr*(sums@sums))/abs(denom)
    fsse = cluster_se(xr-pi*zr,zz)
    if fsse <= 0:
        raise ValueError("第一阶段聚类标准误为零，核对模型。")
    wald = (pi/fsse)**2
    crit = t.ppf(.975,groups-1)
    print(f"N={n} clusters={groups} first={pi:.9g} residual_sd={sd:.9g} first_stage_cluster_t2={wald:.6g}")
    print(f"单向聚类 CR1，95% t({groups-1})。t² 不作 KP F 报告。无权重，条件标准差视为给定。")
    if groups<30 or wald<10:
        print("警告：聚类较少或第一阶段偏弱，仅供探索。常规 Wald 区间可能失真。")
    def estimate(gamma):
        yt = yr-gamma*zr/sd
        b = (zr@yt)/zx
        se = cluster_se(yt-b*xr,zx)
        if not np.isfinite([b,se]).all() or se<=0:
            raise ValueError("估计或标准误异常，请检查数据。")
        return b,se,b-crit*se,b+crit*se
    return estimate


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="mode",required=True)
    for mode in ("points","demo","data"):
        c=sub.add_parser(mode)
        c.add_argument("--bounds",type=float,nargs="+",required=mode!="demo",default=[0,.04,.08])
        c.add_argument("--grid",type=int,default=201)
        c.add_argument("--direction",choices=["both","positive","negative"],default="both")
        c.add_argument("--out",type=Path,required=True)
        if mode=="points":
            for name in ("beta","first","sd"):
                c.add_argument("--"+name,type=float,required=True)
        if mode=="data":
            c.add_argument("--csv",type=Path,required=True)
            for name in ("x","y","z","cluster"):
                c.add_argument("--"+name,required=True)
            for name in ("controls","fe"):
                c.add_argument("--"+name,nargs="+",default=[])
    a=p.parse_args()
    if a.grid<3 or a.grid>10001 or a.grid%2==0 or any(not math.isfinite(v) or v<0 for v in a.bounds):
        p.error("上限必须为非负有限数，网格用 3 至 10001 之间的奇数。")
    if a.out.exists():
        p.error("输出路径已存在，请换一个新目录。")
    if a.mode=="points":
        print("仅核算点估计，不计算标准误或置信区间。")
        estimate=lambda gam:(adjust(a.beta,a.first,a.sd,gam),)
    else:
        estimate=load_model(a)
    lines=[];summary=[]
    for b in sorted(set(a.bounds+[0.0])):
        lo=0.0 if a.direction=="positive" else -b
        hi=0.0 if a.direction=="negative" else b
        grid=[0.0] if b==0 else [lo+(hi-lo)*i/(a.grid-1) for i in range(a.grid)]
        grid[0],grid[-1]=lo,hi
        if a.direction=="both":
            grid[len(grid)//2]=0.0
        result=[estimate(g) for g in grid]
        lines.extend([b,g,*v] for g,v in zip(grid,result))
        values=[v[0] for v in result]
        row=[b,min(values),max(values)]
        print(f"bound={b:g} n_grid={len(grid)} beta=[{row[1]:.7f}, {row[2]:.7f}]",end="")
        if a.mode!="points":
            u=merge((v[2],v[3]) for v in result)
            zero=any(l<=0<=r for l,r in u)
            segments=" U ".join(f"[{l:.12g}, {r:.12g}]" for l,r in u)
            row.extend([segments,zero])
            print(f" UCI95={segments} contains_zero={zero}",end="")
        print()
        summary.append(row)
    a.out.mkdir(parents=True)
    for name,keys,items in (("grid",["bound","gamma","beta"]+([] if a.mode=="points" else ["se","low","high"]),lines),
                            ("summary",["bound","min_beta","max_beta"]+([] if a.mode=="points" else ["union95","contains_zero"]),summary)):
        with (a.out/(name+".csv")).open("w",encoding="utf-8-sig",newline="") as f:
            w=csv.writer(f)
            w.writerow(keys);w.writerows(items)


if __name__=="__main__":
    try:
        main()
    except (OSError, ValueError, ImportError) as exc:
        raise SystemExit(str(exc))
