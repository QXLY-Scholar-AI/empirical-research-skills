version 17.0
* Run in a fresh Stata session. No external commands or downloads.
if c(k) > 0 | c(N) > 0 {
    display as error "Open a fresh Stata session before running this example."
    exit 4
}
set more off
set linesize 80
set level 95
sysuse auto
describe price mpg weight
summarize price mpg weight
list make price mpg if inlist(mpg,20,25), noobs sepby(mpg)
tabstat price if inlist(mpg,20,25), by(mpg) stat(n mean)

reg price mpg

display %10.7f _b[mpg]/_se[mpg]
display %12.9f 2*ttail(e(df_r),abs(_b[mpg]/_se[mpg]))
display %10.7f invttail(e(df_r),.025)
display %10.4f _b[mpg]-invttail(e(df_r),.025)*_se[mpg]
display %10.4f _b[mpg]+invttail(e(df_r),.025)*_se[mpg]
display %10.5f (_b[mpg]/_se[mpg])^2
display %10.5f e(F)

lincom 5*mpg

test mpg = -200

tempvar base
quietly generate byte `base' = e(sample)
assert e(N)==74 & e(df_r)==72
assert abs(e(F)-(_b[mpg]/_se[mpg])^2)<1e-7
assert abs(_b[mpg]+238.8943)<.0001
assert abs(_se[mpg]-53.07669)<.00001

reg price mpg weight
assert e(sample)==`base'
assert e(N)==74 & e(df_r)==71
display "READTABLE_OK"
