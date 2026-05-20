import numpy_financial as npf

# Given variables
par = 100
coupon = 8
n = 10
price = -85

ytm = npf.rate(n, coupon, price, par)
fv_reinvested = npf.fv(ytm, n, -coupon, 0) + par
fv_price_grown = npf.fv(ytm, n, 0, price)

print(f"YTM: {ytm}")
print(f"FV Reinvested: {fv_reinvested}")
print(f"FV Price Grown: {fv_price_grown}")
