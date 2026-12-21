* Four complete-case samples. This is a separate algebra check, not Table 2.
version 17
args input folder
if "`input'"=="" local input "ind_county_panel_public.dta"
if "`folder'"=="" local folder "check_run"
if c(k)>0 | _N>0 exit 4
confirm file "`input'"
mkdir "`folder'"
log using "`folder'/check.log", name(ivlog) text
use "`input'"
tempname H
tempfile out
postfile `H' int column long N Ncounty Npair double(y00 y01 y10 y11 d00 d01 d10 d11 reduced first ratio iv) using "`out'"
forvalues j=1/4 {
    preserve
    local g=cond(`j'<=2,"S_updown_2","dum_self2")
    local y=cond(mod(`j',2),"sur_all_cap","sur_firm_cap")
    keep if sample==1 & !missing(`g',post,sub_all,`y',ID,cID)
    assert inlist(`g',0,1) & inlist(post,0,1)
    egen tagc=tag(cID)
    egen tagp=tag(ID)
    count if tagc
    local nc=r(N)
    count if tagp
    local np=r(N)
    foreach a in 0 1 {
        foreach b in 0 1 {
            quietly summarize `y' if `g'==`a' & post==`b', meanonly
            if r(N)==0 exit 2000
            scalar y`a'`b'=r(mean)
            quietly summarize sub_all if `g'==`a' & post==`b', meanonly
            scalar d`a'`b'=r(mean)
        }
    }
    scalar rf=y11-y10-y01+y00
    scalar fs=d11-d10-d01+d00
    if abs(fs)<1e-10 exit 498
    generate byte instrument=`g'*post
    ivregress 2sls `y' `g' post (sub_all=instrument), vce(cluster cID)
    assert e(N)==_N & abs(_b[sub_all]-rf/fs)<1e-7
    post `H' (`j') (_N) (`nc') (`np') (y00) (y01) (y10) (y11) (d00) (d01) (d10) (d11) (rf) (fs) (rf/fs) (_b[sub_all])
    restore
}
postclose `H'
use "`out'", clear
list column N reduced first ratio iv, noobs
export delimited using "`folder'/check.csv"
display "CHECK_COMPLETE"
log close ivlog
