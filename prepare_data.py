"""Extract historical features and future optical targets from three extracted culture CSVs."""
import argparse
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd

RUNS = ('04-15-2025', '04-25-2025', '06-03-2025')
HORIZONS = (1, 6)


def _read_sensor_log(path, run):
    raw = pd.read_csv(path)
    required = {
        'datetime', 'red_intensity', 'green_intensity', 'blue_intensity',
        'Temperature (C)', 'pH',
    }
    missing = required.difference(raw.columns)
    if missing:
        raise ValueError(f'{run}: missing source columns {sorted(missing)}')
    light_columns = [name for name in raw if name.startswith('Light Intensity')]
    if not light_columns:
        raise ValueError(f'{run}: missing illumination column')

    # The header occupies line 1. Preserve original references before sorting.
    raw['source_row'] = np.arange(len(raw)) + 2
    raw['time'] = pd.to_datetime(raw['datetime'], errors='raise')
    raw = raw.sort_values('time', kind='stable').reset_index(drop=True)
    # Preserve the first matching channel when a log contains several.
    return raw, light_columns[0]


def _optical_events(raw, run):
    rgb = ['red_intensity', 'green_intensity', 'blue_intensity']
    events = raw.loc[raw.red_intensity.notna()].copy()
    if events.empty:
        raise ValueError(f'{run}: no optical readings')
    if (events.red_intensity <= 0).any():
        raise ValueError(f'{run}: non-positive optical intensity')
    # Consecutive identical RGB readings within one minute are repeated events.
    repeated = events[rgb].eq(events[rgb].shift()).all(axis=1) & (events.time.diff().dt.total_seconds() < 60)
    events = events.loc[~repeated].reset_index(drop=True)
    events['attenuation'] = np.log10(events.red_intensity.iloc[0] / events.red_intensity)
    events['elapsed_h'] = (events.time - events.time.iloc[0]).dt.total_seconds() / 3600
    events['run'] = run
    columns = ['run', 'source_row', 'time', 'red_intensity', 'attenuation', 'elapsed_h']
    return events[columns], int(repeated.sum())


def _forecast_rows(raw, events, light_column, run):
    times = raw.time.to_numpy(dtype='datetime64[ns]')
    rows = []
    for i in range(1, len(events)):
        current, previous = events.iloc[i], events.iloc[i - 1]
        previous_interval_h = (current.time - previous.time).total_seconds() / 3600
        if not 0.75 <= previous_interval_h <= 1.25:
            continue
        # Only records from the preceding hour, including the forecast origin.
        left = times.searchsorted(np.datetime64(current.time - pd.Timedelta(hours=1)), side='right')
        right = times.searchsorted(np.datetime64(current.time), side='right')
        history = raw.iloc[left:right]
        temperature, illumination = history['Temperature (C)'].mean(), history[light_column].mean()
        if not np.isfinite([temperature, illumination]).all():
            continue
        future_intervals = (events.time.iloc[i + 1:] - current.time).dt.total_seconds() / 3600
        if future_intervals.empty:
            continue
        for horizon in HORIZONS:
            target_index = (future_intervals - horizon).abs().idxmin()
            actual_h = float(future_intervals.loc[target_index])
            if abs(actual_h - horizon) > 0.25:
                continue
            future = events.loc[target_index]
            rows.append(dict(
                run=run,
                origin_row=int(current.source_row),
                target_row=int(future.source_row),
                origin=current.time,
                target_time=future.time,
                horizon=horizon,
                actual_h=actual_h,
                elapsed_h=current.elapsed_h,
                attenuation=current.attenuation,
                recent_rate=(current.attenuation - previous.attenuation) / previous_interval_h,
                temperature=temperature,
                illumination=illumination,
                delta=future.attenuation - current.attenuation,
            ))
    return rows


def prepare(source, destination):
    """Read each culture subdirectory and create a new output directory."""
    source = Path(source)
    destination = Path(destination).resolve()
    protected = (Path(__file__).resolve().parent / 'data').resolve()
    if destination == protected or protected in destination.parents:
        raise ValueError('data/ is read-only. Choose a separate output directory.')
    if destination.exists():
        raise FileExistsError(f'Choose a new output directory: {destination}')
    rows, audit, optical_rows = [], [], []
    for run in RUNS:
        path = source / f'{run} culture' / 'combined_dataset.csv'
        with path.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        raw, light_column = _read_sensor_log(path, run)
        events, duplicates = _optical_events(raw, run)
        optical_rows.append(events)
        run_rows = _forecast_rows(raw, events, light_column, run)
        rows.extend(run_rows)
        audit.append(dict(
            run=run,
            source=str(path),
            sha256=digest,
            records=len(raw),
            optical_raw=len(events) + duplicates,
            duplicates=duplicates,
            optical_distinct=len(events),
            missing_pH=int(raw.pH.isna().sum()),
            forecast_rows=len(run_rows),
        ))
    destination.mkdir(parents=True)
    pd.DataFrame(rows).to_csv(destination/'forecast_data.csv', index=False)
    pd.concat(optical_rows, ignore_index=True).to_csv(destination/'optical_events.csv', index=False)
    print(json.dumps(audit, indent=2))
    return audit


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='Directory containing the three dated culture folders')
    parser.add_argument('--destination', type=Path, required=True)
    args = parser.parse_args()
    prepare(args.source, args.destination)
