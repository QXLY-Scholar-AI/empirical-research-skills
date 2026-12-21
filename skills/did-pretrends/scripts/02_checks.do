version 17
* Open a fresh session. Check commands first. Never install packages in this file.
foreach k in ftools reghdfe did_imputation gtools did_multiplegt_dyn {
    which `k'
}
preserve
use "castle.dta", clear
isid sid year, sort
assert _N==550
by sid: assert _N==11 & year==1999+_n & effyear==effyear[1]
assert !missing(l_homicide,popwt) & popwt>0
gen byte active = year>=effyear & !missing(effyear)
* For teaching only: override the effective-N threshold to show the point estimates.
* Never carry minn(0) automatically into real work. Pretest uses untreated observations.
did_imputation l_homicide sid year effyear [aw=popwt], horizons(0/3) pretrends(5) cluster(sid) minn(0)
di "BJS " %9.6f e(pre_p)
* Effect_1 starts at 0. Check how many switchers enter each placebo.
did_multiplegt_dyn l_homicide sid year active, effects(4) placebo(4) weight(popwt) cluster(sid) graph_off _no_updates
di "PLACEBO " %9.6f e(p_jointplacebo)
restore
