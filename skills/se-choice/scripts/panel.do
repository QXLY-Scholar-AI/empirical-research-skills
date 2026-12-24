version 17
set more off
if c(N)>0 | c(k)>0 {
    display as error "Please open a fresh, empty Stata session."
    exit 4
}
set rng mt64
set seed 35800
* Simulated panel. Residual shocks vary across cities and years.
foreach cmd in ftools reghdfe xtscc {
    which `cmd'
}
set obs 60
gen city=_n
gen double loading=rnormal()
expand 40
bysort city: gen year=1980+_n
xtset city year
gen double x=rnormal()
gen double u=rnormal()
bysort year (city): gen double shock=u[1]
sort city year
gen double eps=rnormal()
by city: replace eps=0.6*eps[_n-1]+eps if _n>1
gen double y=0.2*x+loading*shock+eps
reghdfe y x, absorb(city year) vce(cluster city)
local b = _b[x]
gen byte used=e(sample)
reghdfe y x, absorb(city year) vce(cluster city year)
assert used==e(sample) & abs(_b[x]-`b')<1e-7
quietly tabulate year, gen(yr)
xtscc y x yr2-yr40, fe lag(3)
assert e(N)==2400 & abs(_b[x]-`b')<1e-7
