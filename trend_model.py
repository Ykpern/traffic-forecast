import argparse
import csv
import json

def fit(values):
    n = len(values)
    if n < 2:
        raise ValueError('Two observations required')
    xbar = (n - 1) / 2
    ybar = sum(values) / n
    b = sum(((x - xbar) * (y - ybar) for x, y in enumerate(values))) / sum(((x - xbar) ** 2 for x in range(n)))
    return (ybar - b * xbar, b)

def forecast(values, steps=1):
    a, b = fit(values)
    return [round(max(0, a + b * (len(values) + i)), 2) for i in range(steps)]
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('csv')
    p.add_argument('--steps', type=int, default=1)
    a = p.parse_args()
    with open(a.csv, newline='') as f:
        values = [float(r['vehicles']) for r in csv.DictReader(f)]
    print(json.dumps({'forecast': forecast(values, a.steps), 'slope': fit(values)[1]}, indent=2))
