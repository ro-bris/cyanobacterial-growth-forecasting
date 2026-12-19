"""Predict optical change using a trusted locally trained forecasting model."""
import argparse
import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
import sklearn

ROOT = Path(__file__).resolve().parent


def predict(path, horizon, model_name="knn"):
    """Validate the horizon, version and historical features before prediction."""
    if model_name not in ("linear", "knn", "gbr"):
        raise ValueError("Unknown model; choose linear, knn or gbr")
    if horizon not in (1, 6):
        raise ValueError('Horizon must be 1 or 6 hours')
    inference_data = pd.read_csv(path)
    if inference_data.empty or 'run' not in inference_data or inference_data['run'].isna().any():
        raise ValueError('Known cultivation run required')
    if 'horizon' in inference_data and not inference_data.horizon.eq(horizon).all():
        raise ValueError('Input horizon mismatch')
    forecasts = []
    for run, run_inputs in inference_data.groupby('run', sort=False):
        if run not in ('04-15-2025', '04-25-2025', '06-03-2025'):
            raise ValueError('Unknown cultivation run; transfer is outside scope')
        stem = f'{model_name}_{run}_{horizon}h'
        metadata = json.loads((ROOT / 'models' / f'{stem}.json').read_text())
        if metadata['sklearn_version'] != sklearn.__version__:
            raise ValueError('Retrain with analysis.py for this scikit-learn version')
        if (metadata['run'] != run or metadata['horizon'] != horizon
                or metadata['model'].lower() != model_name):
            raise ValueError('Model metadata does not match requested forecast')
        features = metadata['features']
        missing = set(features).difference(run_inputs.columns)
        if missing:
            raise ValueError(f'{run}: missing historical features {sorted(missing)}')
        feature_values = run_inputs[features].apply(pd.to_numeric, errors='raise')
        invalid = ~np.isfinite(feature_values).all()
        if invalid.any():
            raise ValueError(f'{run}: non-finite features {invalid.index[invalid].tolist()}')

        # Joblib is pickle-based. Load only trusted local models.
        model_path = ROOT / 'models' / f'{stem}.joblib'
        model = joblib.load(model_path)
        predicted_change = model.predict(feature_values)
        forecasts.append(run_inputs.assign(
            predicted_delta=predicted_change,
            predicted_attenuation=feature_values.attenuation + predicted_change,
        ))
    return pd.concat(forecasts).sort_index()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--horizon', type=int, choices=[1, 6], required=True)
    parser.add_argument('--model', choices=['linear', 'knn', 'gbr'], default='knn')
    args = parser.parse_args()
    print(predict(args.input, args.horizon, args.model).to_string(index=False))
