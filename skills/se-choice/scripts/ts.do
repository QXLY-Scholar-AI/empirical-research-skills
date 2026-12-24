version 17
set more off
if c(N)>0 | c(k)>0 {
    display as error "Please open a fresh, empty Stata session."
    exit 4
}
set rng mt64
set seed 35800
* A simulated monthly time series, with autocorrelated disturbances.
set obs 240
gen month = tm(2000m1)+_n-1
format month %tm
tsset month
gen double price = rnormal()
gen double noise = rnormal()
quietly replace price = 0.7*L.price + price in 2/L
quietly replace noise = 0.6*L.noise + noise in 2/L
gen double sales = 20 - 0.3*price + noise
newey sales price, lag(0)
gen byte used = e(sample)
local b = _b[price]
foreach k in 3 6 {
    newey sales price, lag(`k')
    assert used == e(sample)
    assert abs(_b[price]-`b')<1e-8
}
