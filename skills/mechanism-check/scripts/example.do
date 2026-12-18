* Teaching simulation only. Stata 16+. Run in a new empty folder and a fresh session.
version 16
if c(k)>0 | _N>0 {
    display as error "Use a new Stata session with an empty dataset."
    exit 4
}
confirm new file "mechanism.log"
confirm new file "demo.csv"
confirm new file "estimates.csv"
set more off
set seed 623407
set obs 120
generate firm=_n
generate old0=rnormal()
generate firm_fe=rnormal()
expand 6
bysort firm: generate year=2017+_n
generate double x=rnormal()+0.25*firm_fe+0.08*(year-2018)
generate double equip=12+0.6*x+firm_fe+rnormal()*2
generate double skill=18+0.45*x+firm_fe+0.28*(equip-12)+rnormal()*2
generate double y=30+firm_fe+0.4*x+0.25*x*old0+0.5*equip+0.15*skill+0.3*(year-2018)+rnormal()*2
drop firm_fe
sort firm year
export delimited using "demo.csv"
log using "mechanism.log", text name(mechlog)
display "SIMULATED DATA ONLY. No paper estimates."
isid firm year
by firm: assert old0==old0[1]
assert !missing(firm,year,x,y,old0,equip,skill)
tempfile estimates
tempname h
postfile `h' str22 model str24 term double(b se lower95 upper95 p n clusters) using "`estimates'"
foreach spec in base interact equip_on_x y_on_equip skill_on_x y_on_skill y_on_both {
    local lhs y
    local rhs x
    local key x
    if "`spec'"=="interact" {
        local rhs c.x##c.old0
        local key c.x#c.old0
    }
    if "`spec'"=="equip_on_x" local lhs equip
    if "`spec'"=="skill_on_x" local lhs skill
    if "`spec'"=="y_on_equip" {
        local rhs equip
        local key equip
    }
    if inlist("`spec'","y_on_skill","y_on_both") {
        local rhs skill
        local key skill
    }
    if "`spec'"=="y_on_both" local rhs skill equip
    display "Model: `spec'"
    areg `lhs' `rhs' i.year, absorb(firm) vce(cluster firm)
    assert e(N)==720 & e(N_clust)==120
    assert _se[`key']>0 & _se[`key']<.
    lincom `key'
    post `h' ("`spec'") ("`key'") (r(estimate)) (r(se)) (r(lb)) (r(ub)) (r(p)) (e(N)) (e(N_clust))
    if "`spec'"=="interact" {
        foreach z in -1 0 1 {
            lincom x + (`z')*c.x#c.old0
            post `h' ("slope_at_`z'") ("x") (r(estimate)) (r(se)) (r(lb)) (r(ub)) (r(p)) (e(N)) (e(N_clust))
        }
    }
}
postclose `h'
preserve
use "`estimates'", clear
list, noobs
export delimited using "estimates.csv"
restore
display "RUN_COMPLETE"
log close mechlog
