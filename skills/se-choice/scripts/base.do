version 17
set more off
if c(N)>0 | c(k)>0 {
    display as error "Please open a fresh, empty Stata session."
    exit 4
}
set rng mt64
set seed 35800
* Simulated school-level assignment. 10 treated and 10 control schools.
set obs 20
gen school = _n
gen treat = mod(school,2)
gen double school_shock = rnormal()
expand 100
sort school
gen double score = 70 + 0.35*treat + school_shock + rnormal(0,3)
reg score treat, vce(robust)
gen byte used = e(sample)
local b = _b[treat]
reg score treat, vce(cluster school)
assert used == e(sample)
assert abs(_b[treat]-`b')<1e-8
assert e(N_clust)==20
capture which boottest
if !_rc {
    capture noisily boottest treat, cluster(school) reps(9999) seed(35800) nograph
    if _rc {
        display as error "Bootstrap failed. Check boottest and Mata versions. See references/guide.md."
        exit 499
    }
}
else display "Optional boottest not installed. Skipped wild bootstrap."
