* Independent Table 3 replication. Run from a fresh Stata session.
* do table3.do "path/to/ind_county_panel_public.dta" "new_output_folder" 1000
* Source: Zheng, Li & Li (2026), China Industrial Economics 10, 124-147.
version 17
args input folder reps
if "`input'"=="" local input "ind_county_panel_public.dta"
if "`folder'"=="" local folder "table3_run"
if "`reps'"=="" local reps 1000
confirm integer number `reps'
if `reps'<2 exit 198
if c(k)>0 | _N>0 {
    display as error "Use a fresh Stata session."
    exit 4
}
confirm file "`input'"
which fuzzydid
mkdir "`folder'"
set more off
log using "`folder'/table3.log", name(t3run) text
use "`input'"
foreach x in ID cID sample year post sub_all sur_all_cap sur_firm_cap dum_self2 S_updown_2 {
    confirm numeric variable `x'
}
assert !missing(ID,cID,year,post) & post==(year>=2010) if sample==1
assert inrange(sub_all,0,46) if sample==1 & sub_all<.
tempname handle B V
tempfile results
postfile `handle' int column str16 outcome str12 group str5 block str9 method long(N reps) double(estimate se p_normal) using "`results'"
* Retain the authors' outer seed. SSC release 20190507 also seeds its own bootstrap.
set seed 20260826
foreach y in sur_all_cap sur_firm_cap {
    foreach g in S_updown_2 dum_self2 {
        local j=1+("`y'"=="sur_firm_cap")+2*("`g'"=="dum_self2")
        assert inlist(`g',0,1) if sample==1 & `g'<.
        quietly count if sample==1 & !missing(`g',post,sub_all,`y',cID,ID)
        local n=r(N)
        foreach cl in cID ID {
            display "Table 3 column `j', block `cl', n=`n'"
            fuzzydid `y' `g' post sub_all if sample==1, cluster(`cl') breps(`reps') newcateg(0 46) did tc cic
            matrix `B'=e(b_LATE)
            matrix `V'=e(se_LATE)
            local k=0
            foreach method in Wald-DID Wald-TC Wald-CIC {
                local ++k
                assert `B'[`k',1]<. & `V'[`k',1]>0 & `V'[`k',1]<.
                post `handle' (`j') ("`y'") ("`g'") ("`cl'") ("`method'") (`n') (`reps') (`B'[`k',1]) (`V'[`k',1]) (2*normal(-abs(`B'[`k',1]/`V'[`k',1])))
                display "RESULT " `j' " `method' `cl' " %10.5f `B'[`k',1] " " %10.5f `V'[`k',1]
            }
        }
    }
}
postclose `handle'
use "`results'", clear
sort column method block
assert _N==24
by column method: assert abs(estimate-estimate[1])<1e-7
export delimited using "`folder'/estimates.csv"
export excel using "`folder'/estimates.xlsx", firstrow(variables)
display "TABLE3_COMPLETE"
log close t3run
