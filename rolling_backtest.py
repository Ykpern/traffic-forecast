"""Expanding-window backtest and baseline MAE comparison."""

from trend_model import forecast

def analyze(data):
    values=list(data["train"])+list(data["holdout"])
    predictions=[]
    for i in range(2,len(values)):
        history=values[:i]
        predicted=forecast(history,1)[0]
        baseline=history[-1]
        predictions.append({"actual":values[i],"predicted":predicted,"baseline":baseline,
                            "model_error":abs(values[i]-predicted),"baseline_error":abs(values[i]-baseline)})
    count=max(1,len(predictions))
    return {"folds":predictions,"model_mae":sum(p["model_error"] for p in predictions)/count,
            "baseline_mae":sum(p["baseline_error"] for p in predictions)/count}
