# Traffic Volume Forecast

A forecast is useful only when it can be measured against something simpler. This project pairs a small least-squares trend model with a last-observation baseline and time-ordered backtesting.

[![Tests](https://github.com/Ykpern/traffic-forecast/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/traffic-forecast/actions/workflows/tests.yml)

## A perfectly linear toy series

Training values 10, 20, 30 and 40 precede holdout values 50 and 60. The linear model has zero MAE, whereas the naive holdout baseline has MAE 15. The rolling evaluation also has zero model MAE.

| Measurement | Result | Report field |
| --- | --- | --- |
| Held-out mean absolute error | `0.0` | `mae` |
| Last-value baseline error | `15.0` | `naive_mae` |
| Expanding-window model MAE | `0.0` | `engineering_analysis.model_mae` |

`train` and `holdout` are equally spaced numeric observations; `future_steps` requests additional forecasts.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `train`: array (4 items; integer); `holdout`: array (2 items; integer); `future_steps`: integer.

## Temporal separation prevents look-ahead

The trend fits slope and intercept over equally spaced observations and predicts future values. The held-out workflow reports prediction error and a naive baseline. The independent rolling backtest expands the history before predicting each next value without using that next value during the fit.

Expand the history only after evaluating the next observation. The constructed linear trend is an easy sanity check, not evidence of performance on seasonal or noisy traffic data.

### Expanding-window backtest

The rolling evaluation predicts each next observation using only its preceding history and compares the result with a last-value baseline.

```mermaid
flowchart TD
    A["Chronological training and holdout counts"] --> B["Start at the third observation"]
    B --> C{"Another observation available?"}
    C -->|Yes| D["Select all earlier observations"]
    D --> E["Fit least-squares slope and intercept"]
    D --> F["Take final historical value as baseline"]
    E --> G["Predict next observation"]
    G --> H["Compare model error with actual value"]
    F --> I["Compare baseline error with actual value"]
    H --> J["Save fold and advance observation index"]
    I --> J
    J --> C
    C -->|No| K["Average absolute model and baseline errors"]
```

## Interpretation limits

The linear trend has no seasonality, weather, event data or uncertainty bounds; results relate only to the synthetic series.

Further work: Add seasonal features, held-out forecast evaluation, confidence intervals and more realistic traffic inputs.

## Repeat the experiment

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/traffic-forecast.git
cd traffic-forecast
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Implementation entry points

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`trend_model.py`](trend_model.py) | Fit trend and compare forecast | `fit`, `forecast` |
| [`forecast_evaluation.py`](forecast_evaluation.py) | Forecast error report (scenario orchestration) | `base_run`, `run` |
| [`rolling_backtest.py`](rolling_backtest.py) | Expand historical backtest windows | `analyze` |

## Follow-up experiment

Replace the perfectly linear series with irregular observations and compare errors against the naive baseline.

<details>
<summary>Run multiple inputs — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

## Reproduce the checks

[`test_rolling_backtest.py`](test_rolling_backtest.py) checks the sample invariants, including:

```python
self.assertLess(report['model_mae'], report['baseline_mae'])
```

Core checks: Exact slope for a linear sequence, future predictions and nonnegative clamp.

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_trend_model.py
python test_forecast_evaluation.py
python test_server.py
python test_rolling_backtest.py
python test_client.py
python test_batch_runner.py
```
