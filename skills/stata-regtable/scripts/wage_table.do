version 17
* Run in an empty practice folder. Outputs are never overwritten.
set more off
set linesize 90
confirm new file "wage.xlsx"
confirm new file "wage.smcl"
log using "wage.smcl", name(regtable)
preserve
sysuse nlsw88, clear
isid idcode
count
list idcode wage grade tenure in 1/6, noobs
misstable summarize wage grade tenure, all
count if wage<=0 & !missing(wage)
generate double lnw = ln(wage) if wage>0 & wage<.
generate double tenure2 = tenure^2
* Save the full model's row membership, not just its size.
quietly regress lnw grade tenure tenure2, vce(robust)
generate byte common = e(sample)
tabulate common
summarize wage grade tenure lnw if common
tempname results m1 m2 m3
matrix `results' = J(10,3,.)
forvalues j=1/3 {
    local extra ""
    if `j'==3 local extra "tenure tenure2"
    local restriction ""
    if `j'>1 local restriction "if common"
    noisily regress lnw grade `extra' `restriction', vce(robust)
    estimates store `m`j''
    if `j'>1 assert e(sample)==common
    matrix `results'[1,`j'] = _b[grade]
    matrix `results'[2,`j'] = _se[grade]
    if `j'==3 {
        matrix `results'[3,`j'] = _b[tenure]
        matrix `results'[4,`j'] = _se[tenure]
        matrix `results'[5,`j'] = _b[tenure2]
        matrix `results'[6,`j'] = _se[tenure2]
    }
    matrix `results'[7,`j'] = _b[_cons]
    matrix `results'[8,`j'] = _se[_cons]
    matrix `results'[9,`j'] = e(N)
    matrix `results'[10,`j'] = e(r2)
}
estimates table `m1' `m2' `m3', b(%9.6f) se(%9.6f) stats(N r2)
display "Sample change (2-1): " %10.7f (`results'[1,2]-`results'[1,1])
display "Controls      (3-2): " %10.7f (`results'[1,3]-`results'[1,2])
display "Grade: percent difference (3) = " %6.3f (100*(exp(`results'[1,3])-1))
* Numeric cells retain their precision. Blank means not included.
quietly {
    putexcel set "wage.xlsx", sheet("OLS")
    putexcel A1:H1, merge
    putexcel A1=("教育年限与小时工资  |  NLSW 1988")
    putexcel A2:H2, merge
    putexcel A2=("因变量为小时工资的自然对数。括号内为异方差稳健标准误。")
    putexcel A4=("变量") C4=("（1）可用样本") E4=("（2）共同样本") G4=("（3）加控制")
    putexcel A5=("教育年限") A7=("现职年限") A9=("现职年限平方") A11=("常数项")
    putexcel A13=("样本量") A14=("R²")
    forvalues row=4/14 {
        putexcel A`row':B`row', merge
        putexcel C`row':D`row', merge
        putexcel E`row':F`row', merge
        putexcel G`row':H`row', merge
    }
    tempname one two three
    matrix `one'=`results'[1...,1]
    matrix `two'=`results'[1...,2]
    matrix `three'=`results'[1...,3]
    putexcel C5=matrix(`one') E5=matrix(`two') G5=matrix(`three')
    putexcel A16:H16, merge
    putexcel A17:H17, merge
    putexcel A16=("（2）和（3）固定样本，均要求现职年限有效。")
    putexcel A17=("空白表示未纳入该变量。数据来自 Stata 的 nlsw88.dta。")
    putexcel A1:H17, font("Microsoft YaHei",10,"35 40 45") vcenter
    putexcel A1:H1, font("Microsoft YaHei",10,"255 255 255") bold fpattern(solid,"36 60 75") left
    putexcel A2:H2, font("Microsoft YaHei",10,"69 79 83") left
    putexcel A4:H4, fpattern(solid,"226 236 240") bold border(top,medium,"36 60 75")
    putexcel A4:H4, border(bottom,thin,"36 60 75")
    putexcel C4:H14, hcenter
    putexcel C5:H12, nformat("0.0000")
    foreach row in 6 8 10 12 {
        putexcel C`row':H`row', nformat("(0.0000)") font("Microsoft YaHei",10,"85 92 99")
    }
    putexcel A5:H5, bold
    putexcel A13:H13, border(top,thin,"36 60 75")
    putexcel C13:H13, nformat("#,##0")
    putexcel C14:H14, nformat("0.0000")
    putexcel A14:H14, border(bottom,medium,"36 60 75")
    putexcel A16:H17, font("Microsoft YaHei",10,"69 79 83") left
    putexcel clear
}
* Round-trip all 30 cells, including structural blanks.
import excel using "wage.xlsx", sheet("OLS") cellrange(C5:G14) clear
assert _N==10
local j=0
foreach v of varlist C E G {
    local ++j
    confirm numeric variable `v'
    forvalues i=1/10 {
        assert (missing(`v'[`i']) & missing(`results'[`i',`j'])) | ///
            abs(`v'[`i']-`results'[`i',`j'])<1e-8
    }
}
assert `j'==3
display "EXCEL_OK  30/30 cells match"
estimates drop `m1' `m2' `m3'
restore
log close regtable
