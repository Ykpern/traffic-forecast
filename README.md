# Traffic Volume Forecast

Fit a linear regression model to historical traffic counts and forecast the next interval. A synthetic dataset illustrates basic regression; real traffic has additional dependencies.

## Run

```sh
python app.py sample.csv --steps 3
```

## Test

```sh
python test_app.py
```

This educational prototype uses Python 3.10+ and the standard library.

## Design and implementation

**Domain:** Regression and projection

Fit least-squares slope and intercept to equally spaced observations, then use the model to predict future counts.

## Data contract and behavior

CSV vehicles column contains numeric observations. Forecast output clamps negative counts to zero.

## Repository structure

| File | Responsibility |
|---|---|
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Exact slope for a linear sequence, future predictions and nonnegative clamp.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Add seasonal features, held-out forecast evaluation, confidence intervals and more realistic traffic inputs.
