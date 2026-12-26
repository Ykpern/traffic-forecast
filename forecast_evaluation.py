"""Evaluate regression forecasts against a holdout series, calculate MAE and RMSE, and produce a future projection plus a naive baseline comparison."""
import math
from trend_model import forecast, fit

def base_run(data):
    train = data['train']
    actual = data['holdout']
    pred = forecast(train, len(actual))
    if not actual:
        raise ValueError('Holdout required')
    errors = [p - a for p, a in zip(pred, actual)]
    baseline = [train[-1]] * len(actual)
    mae = sum((abs(e) for e in errors)) / len(errors)
    rmse = math.sqrt(sum((e * e for e in errors)) / len(errors))
    return {'holdout_predictions': pred, 'mae': round(mae, 4), 'rmse': round(rmse, 4), 'naive_mae': round(sum((abs(p - a) for p, a in zip(baseline, actual))) / len(actual), 4), 'slope': fit(train)[1], 'future': forecast(train + actual, data.get('future_steps', 3))}


from rolling_backtest import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
