version 17
set more off
preserve
sysuse auto, clear
regress price mpg weight, vce(robust)
assert e(N)==74
display "AUTO_OK  N=" e(N) "  R2=" %8.5f e(r2)
restore
