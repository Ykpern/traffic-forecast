from trend_model import fit, forecast
assert fit([10, 20, 30]) == (10, 10)
assert forecast([10, 20, 30], 2) == [40, 50]
assert forecast([10, 0], 1) == [0]
print('3 checks passed')
