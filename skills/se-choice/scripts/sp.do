version 17
set more off
if c(N)>0 | c(k)>0 {
    display as error "Please open a fresh, empty Stata session."
    exit 4
}
set rng mt64
set seed 35800
* Illustrative grid. All observations and coordinates are synthetic.
foreach cmd in ivreg2 ranktest hdfe acreg {
    which `cmd'
}
set obs 25
gen block = _n-1
gen double local_x = rnormal()
gen double local_u = rnormal()
expand 16
bysort block: gen j = _n-1
gen double lat = 30 + 0.22*(4*floor(block/5)+floor(j/4))
gen double lon = 110 + 0.22*(4*mod(block,5)+mod(j,4))
isid lat lon
gen double x = local_x+rnormal()
gen double y = 1+0.4*x+local_u+rnormal()
quietly reg y x
local b = _b[x]
assert e(N)==400
acreg y x, spatial latitude(lat) longitude(lon) dist(100)
assert abs(_b[x]-`b')<1e-7 & e(N)==400
foreach d in 50 100 150 {
    acreg y x, spatial latitude(lat) longitude(lon) dist(`d') bartlett
    assert abs(_b[x]-`b')<1e-7 & e(N)==400
}
