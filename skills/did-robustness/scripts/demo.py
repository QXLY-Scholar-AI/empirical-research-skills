"""Synthetic exercise only. No paper data. Writes a new UTF-8 CSV."""
import sys
import numpy as np
import pandas as pd
r=np.random.default_rng(20261216)
rows=[]
for city in range(200):
    cohort=[0,0,2020,2021,2022][city%5]
    trend=r.normal(0,.24)
    for j in range(4):
        size,rd,intercept=r.normal(size=3)
        for t in range(2017,2024):
            if r.random()<.035: continue
            s=t-2017
            d=int(0<cohort<=t)
            y=18+intercept+(.25+trend+.2*size+.1*rd)*s+1.5*d+r.normal()
            staff=int(round(200+15*size+3*s+r.normal(0,8)))
            rows.append([4*city+j,city,city//5,t,cohort,d,round(y),round(size,5),round(rd,5),int(city%7!=0),int(city%9!=0),staff])
pd.DataFrame(rows,columns='firm city region year first_year treated patents pre_size pre_rd clean_control date_ok staff'.split()).to_csv(sys.argv[1],index=False,mode='x')

