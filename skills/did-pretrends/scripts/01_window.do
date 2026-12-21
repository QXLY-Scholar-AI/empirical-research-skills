version 17
* Teaching data only. Run in a fresh Stata session inside the practice folder.
confirm file "castle.dta"
preserve
use "castle.dta", clear
isid sid year, sort
by sid: assert _N==11 & year==1999+_n & effyear==effyear[1]
assert !missing(l_homicide,popwt) & popwt>0
assert missing(effyear) | inrange(effyear,2005,2009)
assert _N==550
tab effyear if year==2000, missing
* Missing adoption dates identify never-treated states.
gen rel = year-effyear
gen byte active = rel>=0 & rel<.
forvalues j=0/5 {
    count if rel==`j'
    di "SUPPORT " `j' " = " r(N)
    gen byte post`j' = rel==`j'
}
forvalues j=2/9 {
    count if rel==-`j'
    di "SUPPORT -" `j' " = " r(N)
    gen byte prior`j' = rel==-`j'
}
* Model every observed treated event time except -1. Same regression for both tests.
areg l_homicide prior5 prior4 prior3 prior2 post0-post5 prior6-prior9 i.year [aw=popwt], absorb(sid) vce(cluster sid)
testparm prior5 prior4 prior3 prior2
di "JOINT " %9.6f r(p)
* Check the whole lead set, including sparsely supported event times.
testparm prior2-prior9
di "ALLPRE " %12.9g r(p)
restore
