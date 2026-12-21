version 17
which honestdid
preserve
* Only 2006 adopters and never-treated states. t=-1 is 2005.
use "castle.dta", clear
keep if (effyear==2006 | missing(effyear)) & inrange(year,2001,2007)
isid sid year, sort
by sid: assert _N==7 & year==2000+_n & effyear==effyear[1]
assert _N==294
count if effyear==2006 & year==2006
assert r(N)==13
foreach k in 2001 2002 2003 2004 2006 2007 {
    gen byte x`k' = (effyear==2006 & year==`k')
}
areg l_homicide x2001-x2007 i.year [aw=popwt], absorb(sid) vce(cluster sid)
* Require the six desired, non-omitted coefficients in chronological order.
matrix bb = e(b)
local names : colnames bb
local j=0
foreach k in 2001 2002 2003 2004 2006 2007 {
    local ++j
    local v : word `j' of `names'
    assert "`v'"=="x`k'" & _se[x`k']>0
}
* Target +1 only. Both 0 and +1 are included in the event path.
matrix focus = (0\1)
honestdid, pre(1/4) post(5/6) l_vec(focus) mvec(0.5 1 1.5 2) delta(rm) alpha(0.05) gridPoints(1000)
restore
