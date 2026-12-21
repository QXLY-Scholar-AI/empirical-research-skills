version 17
* Run on the estimation sample BEFORE creating event dummies.
* do support.do id year first_year policy_unit
* first_year must be numeric and missing ONLY for confirmed never-treated units.
args id t g unit
if "`unit'"=="" {
    di as error "Expected: do support.do id year first_year policy_unit"
    exit 198
}
preserve
confirm numeric variable `t'
confirm numeric variable `g'
isid `id' `t', sort
assert !missing(`unit') & `t'==floor(`t') & `g'==floor(`g') if !missing(`g')
assert !missing(`unit') & `t'==floor(`t')
by `id': assert `g'==`g'[1] & `unit'==`unit'[1]
bysort `unit': assert `g'==`g'[1]
tempvar tag1 tag2 tag3 event
egen `tag1'=tag(`unit' `t')
egen `tag2'=tag(`unit' `t') if missing(`g') | `t'<`g'
di "Calendar periods: all policy units and untreated units"

collapse (sum) all_units=`tag1' untreated_units=`tag2', by(`t')
list, noobs
restore, preserve
gen double `event'=`t'-`g'
keep if !missing(`event')
if _N==0 {
    di as error "No dated cohort"
    exit 2000
}
egen `tag3'=tag(`unit' `event')
egen `tag1'=tag(`g' `event')
collapse (sum) units=`tag3' cohorts=`tag1' (count) rows=`t', by(`event')
rename `event' event_time
sort event_time
list, noobs
restore
