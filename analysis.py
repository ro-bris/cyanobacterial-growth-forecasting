"""Compare fixed forecasting models on later observations of known cultures."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
from matplotlib.dates import DateFormatter
if __name__ == '__main__':
    matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.neighbors import KNeighborsRegressor
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import sklearn
import joblib

ROOT = Path(__file__).resolve().parent
KNN_NEIGHBOURS = 5
OPTICAL = ['recent_rate', 'attenuation', 'elapsed_h']
ENVIRONMENT = OPTICAL + ['temperature', 'illumination']


def load_data(path=ROOT/'data/forecast_data.csv'):
    """Validate the prepared cohort, timestamps and numeric columns."""
    frame = pd.read_csv(path, parse_dates=['origin','target_time'])
    numeric = ENVIRONMENT + ['delta', 'actual_h']
    missing = set(numeric + ['run', 'horizon']).difference(frame.columns)
    if missing:
        raise ValueError(f'Missing forecast columns {sorted(missing)}')
    if frame.empty or not np.isfinite(frame[numeric]).all().all():
        raise ValueError('Empty or non-finite forecast data')
    if not frame.horizon.isin([1, 6]).all() or not frame.run.isin(['04-15-2025', '04-25-2025', '06-03-2025']).all():
        raise ValueError('Unknown horizon or cultivation run')
    duration = (frame.target_time - frame.origin).dt.total_seconds() / 3600
    if not np.allclose(duration, frame.actual_h, rtol=0, atol=1e-8):
        raise ValueError('Recorded duration disagrees with timestamps')
    if not (frame.target_time > frame.origin).all():
        raise ValueError('Target must follow origin')
    if not ((frame.actual_h-frame.horizon).abs() <= .25).all():
        raise ValueError('Invalid forecast duration')
    if frame.duplicated(['run','horizon','origin']).any():
        raise ValueError('Repeated forecast origin')
    return frame


def split(frame):
    """Hold out the last 30% per culture; purge training targets crossing the boundary."""
    if 'horizon' in frame and frame.horizon.nunique() > 1:
        raise ValueError('Split one forecast horizon at a time')
    training_groups, evaluation_groups = [], []
    for _, observations in frame.groupby('run', sort=True):
        observations = observations.sort_values('origin')
        boundary_index = int(0.7 * len(observations))
        boundary = observations.iloc[boundary_index].origin

        # An earlier origin can still have a target inside the evaluation period.
        known = (observations.origin < boundary) & (observations.target_time < boundary)
        training_groups.append(observations.loc[known])
        evaluation_groups.append(observations.loc[observations.origin >= boundary])
    return pd.concat(training_groups), pd.concat(evaluation_groups)


def metrics(y, prediction):
    """Calculate errors for dimensionless attenuation changes."""
    mse = mean_squared_error(y, prediction)
    return {
        'MAE': mean_absolute_error(y, prediction),
        'MSE': mse,
        'RMSE': np.sqrt(mse),
        'R2': r2_score(y, prediction),
    }


def build_estimators():
    """Create fresh estimators for each run, horizon and feature set."""
    return {
        'Linear': LinearRegression(),
        'Ridge': Ridge(alpha=1),
        'KNN': KNeighborsRegressor(n_neighbors=KNN_NEIGHBOURS),
        'GBR': GradientBoostingRegressor(
            n_estimators=100, learning_rate=0.05, max_depth=2,
            min_samples_leaf=10, random_state=42,
        ),
    }


def _fit_candidates(train, test, run, horizon, models):
    candidates = [
        ('Persistence', 'baseline', np.zeros(len(test))),
        ('Recent trend', 'baseline', test.recent_rate.to_numpy() * horizon),
        ('Training mean', 'baseline', np.full(len(test), train.delta.mean())),
    ]
    for feature_set, features in [('Optical', OPTICAL), ('Optical + environment', ENVIRONMENT)]:
        for name, estimator in build_estimators().items():
            # Fit scaling on training rows only. Tree splits use the original units.
            if name == 'GBR':
                pipeline = estimator
            else:
                pipeline = make_pipeline(StandardScaler(), estimator)
            pipeline.fit(train[features], train.delta)
            predicted_change = pipeline.predict(test[features])
            candidates.append((name, feature_set, predicted_change))

            if name in ('Linear', 'KNN', 'GBR') and features == ENVIRONMENT:
                stem = f'{name.lower()}_{run}_{horizon}h'
                metadata = dict(
                    run=run, features=features, horizon=int(horizon),
                    sklearn_version=sklearn.__version__, model=name,
                    parameters=estimator.get_params(),
                    training_end=train.target_time.max().isoformat(),
                )
                joblib.dump(pipeline, models / f'{stem}.joblib')
                (models / f'{stem}.json').write_text(json.dumps(metadata, indent=2))
    return candidates


def _summarise_predictions(predictions, manifest):
    training_counts = manifest.loc[manifest.split == 'train'].groupby('horizon').size()
    pooled_scores = []
    columns = ['horizon', 'model', 'features']
    for (horizon, name, feature_set), group in predictions.groupby(columns, sort=False):
        pooled_scores.append(dict(
            horizon=horizon, model=name, features=feature_set,
            train_n=training_counts.loc[horizon], test_n=len(group),
            **metrics(group.delta, group.prediction),
        ))

    run_metrics = []
    for (run, horizon, name, feature_set), group in predictions.groupby(['run'] + columns):
        run_metrics.append(dict(
            run=run, horizon=horizon, model=name, features=feature_set, n=len(group),
            **metrics(group.delta, group.prediction),
        ))
    return pd.DataFrame(pooled_scores), pd.DataFrame(run_metrics)


def fit_models(frame, output=ROOT/'outputs', models=ROOT/'models'):
    """Fit each run independently and save evaluation rows and combined models."""
    output.mkdir(exist_ok=True, parents=True)
    models.mkdir(exist_ok=True, parents=True)
    prediction_rows, splits, examples = [], [], []
    split_columns = ['run', 'horizon', 'origin', 'target_time']
    prediction_columns = split_columns + ['attenuation', 'delta']
    inference_columns = ['run', 'origin', 'horizon'] + ENVIRONMENT

    for (run, horizon), observations in frame.groupby(['run', 'horizon']):
        train, test = split(observations)
        # KNN needs at least one training observation per neighbour.
        if len(train) < KNN_NEIGHBOURS or test.empty:
            raise ValueError(f'{run}, {horizon} h: need at least {KNN_NEIGHBOURS} training rows and one evaluation row')
        for label, part in [('train', train), ('test', test)]:
            splits.append(part[split_columns].assign(split=label))
        examples.append(test.head(2)[inference_columns])

        candidates = _fit_candidates(train, test, run, horizon, models)
        for name, feature_set, predicted_change in candidates:
            prediction_rows.append(test[prediction_columns].assign(
                model=name, features=feature_set, prediction=predicted_change,
            ))

    predictions = pd.concat(prediction_rows, ignore_index=True)
    manifest = pd.concat(splits)
    scores, run_metrics = _summarise_predictions(predictions, manifest)
    for horizon, inputs in pd.concat(examples).groupby('horizon'):
        inputs.to_csv(output / f'inference_{horizon}h.csv', index=False)
    scores.to_csv(output / 'metrics.csv', index=False)
    predictions.to_csv(output / 'predictions.csv', index=False)
    manifest.to_csv(output / 'split_manifest.csv', index=False)
    run_metrics.to_csv(output / 'run_metrics.csv', index=False)
    return scores, predictions


def plot_results(frame, scores, predictions, output=ROOT/'outputs'):
    """Write figures; return paths for inline notebook display."""
    paths = []

    def save(fig, name, legend_axis=None):
        if legend_axis is not None:
            fig.legend(*legend_axis.get_legend_handles_labels(), loc='upper center',
                       ncol=3, frameon=False, title='Culture start date (month-day-year)')
            fig.tight_layout(rect=(0, 0, 1, .93))
        else:
            fig.tight_layout()
        path = output/name
        fig.savefig(path,dpi=160)
        plt.close(fig)
        paths.append(path)

    histories = frame.loc[frame.horizon == 1].groupby("run")
    fig, ax = plt.subplots(figsize=(8,4))
    for run, run_history in histories:
        ax.plot(run_history.elapsed_h,run_history.attenuation,label=run)
    ax.set(xlabel='Elapsed time (h)',ylabel='Relative optical attenuation',title='Optical histories at eligible forecast origins')
    ax.legend()
    save(fig,'optical_history.png')
    fig, axes = plt.subplots(2,1,figsize=(8,6),sharex=True)
    for run, run_history in histories:
        axes[0].plot(run_history.elapsed_h,run_history.temperature,label=run)
        axes[1].plot(run_history.elapsed_h,run_history.illumination,label=run)
    axes[0].set(ylabel='Temperature (°C)',title='Preceding-hour environmental means')
    axes[0].legend()
    axes[1].set(xlabel='Elapsed time (h)',ylabel='Illumination (recorded units)')
    save(fig,'environment.png')
    fig, axes = plt.subplots(1,2,figsize=(12,6),sharey=True)
    for ax, (horizon, horizon_scores) in zip(axes,scores.groupby('horizon')):
        labels = horizon_scores.model + ' / ' + horizon_scores.features
        ax.barh(labels, horizon_scores.MAE * 1000)
        ax.set(title=f'{horizon} h',xlabel='MAE × 1000')
    axes[0].invert_yaxis()
    save(fig,'model_comparison.png')
    selected = predictions[(predictions.model.isin(['Linear', 'KNN', 'GBR'])) &
                           (predictions.features == 'Optical + environment')]
    panels = {key: rows for key, rows in selected.groupby(['model', 'horizon'])}
    empty_panel = selected.iloc[:0]
    fig, axes = plt.subplots(3, 2, figsize=(10, 11), sharex="col", sharey="col")
    for row, name in enumerate(['Linear', 'KNN', 'GBR']):
        for col, horizon in enumerate([1, 6]):
            ax = axes[row, col]
            panel = panels.get((name, horizon), empty_panel)
            for run, run_predictions in panel.groupby('run'):
                ax.scatter(run_predictions.delta, run_predictions.prediction, label=run, s=13, alpha=.7)
            # Use identical limits for observed and predicted changes across models.
            values = selected.loc[selected.horizon == horizon, ['delta', 'prediction']]
            lower_limit = values.min().min()
            upper_limit = values.max().max()
            ax.plot([lower_limit, upper_limit], [lower_limit, upper_limit], 'k--')
            ax.set(title=f'{name} / {horizon} h', xlabel='Observed change', ylabel='Predicted change')
            ax.set_aspect('equal', adjustable='box')
    save(fig, 'observed_predicted.png', axes[0, 0])
    fig, axes = plt.subplots(3, 2, figsize=(11, 8), sharex="col", sharey="col")
    for row, name in enumerate(['Linear', 'KNN', 'GBR']):
        for col, horizon in enumerate([1, 6]):
            ax = axes[row, col]
            panel = panels.get((name, horizon), empty_panel)
            for run, run_predictions in panel.groupby('run'):
                errors = run_predictions.prediction - run_predictions.delta
                ax.scatter(pd.to_datetime(run_predictions.origin), errors, label=run, s=16, alpha=.75)
            ax.axhline(0, color='black', linewidth=.8)
            ax.set(title=f'{name} / {horizon} h', ylabel='Prediction minus observed')
            ax.set_xticks(panel.groupby('run').origin.min().map(pd.Timestamp).tolist())
            ax.xaxis.set_major_formatter(DateFormatter('%d %b'))
            if row == 2:
                ax.set_xlabel('Forecast origin (2025)')
    save(fig, 'residuals.png', axes[0, 0])
    return paths


if __name__ == '__main__':
    cohort = load_data()
    scores, predictions = fit_models(cohort)
    plot_results(cohort, scores, predictions)
    print(scores.to_string(index=False))
