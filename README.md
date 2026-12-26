# Traffic Volume Forecast

[![Tests](https://github.com/Ykpern/traffic-forecast/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/traffic-forecast/actions/workflows/tests.yml)

A forecast is useful only when it can be measured against something simpler. This project pairs a small least-squares trend model with a last-observation baseline and time-ordered backtesting.

## How it works

The trend fits slope and intercept over equally spaced observations and predicts future values. The held-out workflow reports prediction error and a naive baseline. The independent rolling backtest expands the history before predicting each next value without using that next value during the fit.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/traffic-forecast.git
cd traffic-forecast
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`train` and `holdout` are equally spaced numeric observations; `future_steps` requests additional forecasts.

| Field | Shape in the fixture |
| --- | --- |
| `train` | array (4 items; integer) |
| `holdout` | array (2 items; integer) |
| `future_steps` | integer |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "train": [
    10,
    20,
    30,
    40
  ],
  "holdout": [
    50,
    60
  ],
  "future_steps": 2
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `mae` | Held-out mean absolute error | `0.0` |
| `naive_mae` | Last-value baseline error | `15.0` |
| `engineering_analysis.model_mae` | Expanding-window model MAE | `0.0` |

The `engineering_analysis` section comes from `rolling_backtest.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Replace the perfectly linear series with irregular observations and compare errors against the naive baseline.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`trend_model.py`](trend_model.py) | Fit trend and compare forecast. |
| [`forecast_evaluation.py`](forecast_evaluation.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`rolling_backtest.py`](rolling_backtest.py) | Expand historical backtest windows. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Exact slope for a linear sequence, future predictions and nonnegative clamp.

The scenario and `rolling_backtest.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_rolling_backtest.py`](test_rolling_backtest.py) pins the following sample expectations (excerpt):

```python
self.assertLess(report['model_mae'], report['baseline_mae'])
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_trend_model.py
python test_forecast_evaluation.py
python test_server.py
python test_rolling_backtest.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

The linear trend has no seasonality, weather, event data or uncertainty bounds; results relate only to the synthetic series.

A natural next step would be to add seasonal features, held-out forecast evaluation, confidence intervals and more realistic traffic inputs.
