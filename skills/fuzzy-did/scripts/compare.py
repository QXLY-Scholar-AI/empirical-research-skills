"""Compare numeric outputs with Table 3 in Zheng, Li and Li (2026), p.137.
Usage: python compare.py table3_run/estimates.csv check_run/check.csv audit.csv
"""
import csv
import math
import sys
from pathlib import Path

# Columns 1-4. Triplets: point estimate, county SE, county-by-industry SE.
TARGETS = [
 [(33.7819,13.2978,11.4078),(29.9428,9.2867,7.2798),(28.0417,9.2825,7.4122)],
 [(14.4213,5.4178,4.9859),(11.6607,3.3232,2.7641),(8.5758,4.6726,3.8886)],
 [(26.4721,9.9412,10.4800),(25.6161,7.8098,8.4734),(23.7584,8.4525,8.8401)],
 [(9.1664,3.1392,3.7518),(8.2654,2.6915,2.7857),(6.0049,3.2200,3.3372)]
]
METHODS = ('Wald-DID','Wald-TC','Wald-CIC')

def read(path, n, keys):
    with Path(path).open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    data={tuple(r[k] for k in keys):r for r in rows}
    if len(rows)!=n or len(data)!=n:
        raise ValueError('Unexpected row count or duplicate keys')
    return data

def compare(table, iv, target):
    rows=read(table,24,('column','method','block'))
    check=read(iv,4,('column',))
    out=[]
    for i,ref in enumerate(TARGETS,1):
        z=check[(str(i),)]
        for method, published in zip(METHODS,ref):
            a,b=(rows[(str(i),method,k)] for k in ('cID','ID'))
            for row in (a,b):
                if int(row['reps'])!=1000 or row['N']!=z['N']:
                    raise ValueError('Require 1000 replications and common within-column sample sizes')
                if row['group']!=('S_updown_2' if i<=2 else 'dum_self2') or row['outcome']!=('sur_all_cap' if i%2 else 'sur_firm_cap'):
                    raise ValueError('Unexpected group or outcome')
            est=float(a['estimate'])
            if abs(est-float(b['estimate']))>1e-6:
                raise ValueError('Switching cluster changed the point estimate')
            if method=='Wald-DID':
                for raw in (float(z['ratio']),float(z['iv']),float(z['reduced'])/float(z['first'])):
                    if not math.isclose(raw,est,rel_tol=0,abs_tol=1e-5):
                        raise ValueError('2SLS or Wald ratio mismatch')
            for label,v,p in zip(('estimate','se_county','se_county_industry'),(est,float(a['se']),float(b['se'])),published):
                if not math.isfinite(v) or abs(v)>1e12 or (label!='estimate' and v<=0):
                    raise ValueError('Invalid estimate or SE')
                out.append([i,method,label,z['N'],f'{p:.4f}',f'{v:.4f}',f'{v-p:.8f}',int(f'{v:.4f}'==f'{p:.4f}')])
    with Path(target).open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['column','method','metric','N','paper','replication','unrounded_minus_paper','match_4dp'])
        w.writerows(out)
    for label in ('estimate','se_county','se_county_industry'):
        vals=[row for row in out if row[2]==label]
        print(label,sum(v[-1] for v in vals),'of',len(vals),'match to four decimals')
    print('Differences:',[v[:3]+v[4:6] for v in out if v[-1]==0])

if __name__=='__main__':
    if len(sys.argv)!=4:
        sys.exit('Usage: python compare.py estimates.csv check.csv audit.csv')
    compare(*sys.argv[1:])
