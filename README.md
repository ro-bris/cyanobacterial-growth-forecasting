# Short-term forecasting of cyanobacterial optical attenuation

The sensor recorded the intensity of red light transmitted through each culture. Can temperature and illumination during the previous hour improve forecasts of the change in relative optical attenuation one and six hours ahead?

This independent analysis uses three *Synechocystis* sp. PCC 6803 runs from [Baho et al. (2025)](https://doi.org/10.3390/pr13092985). It compares linear regression, K-nearest neighbours (KNN) and gradient boosting regression (GBR) on later observations from each run.

**Main finding.** Adding temperature and illumination reduced pooled mean absolute error (MAE) for all four fitted methods. GBR had the lowest pooled MAE at both horizons. In June, adding temperature and illumination increased GBR MAE by 8.81% at one hour and 4.99% at six hours. At six hours, linear regression made smaller errors on average in two of the three runs.

The [notebook](cyanobacterial_growth_forecasting.ipynb) explains the analysis. Section 5 below summarises the saved results.

**Figures** · [Optical history](#figure-1-optical-history) · [Environmental history](#figure-2-environmental-history) · [Model comparison](#figure-3-model-comparison) · [Observed and predicted changes](#figure-4-observed-and-predicted-changes) · [Signed errors](#figure-5-signed-errors)

## 1. Data

The supplied `data/forecast_data.csv` is ready for analysis. Keep `data/` read-only. No download is needed to use the notebook.

Rohan R prepared [forecast_data.csv](data/forecast_data.csv) and [optical_events.csv](data/optical_events.csv) from the three sensor logs listed below. Both datasets are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [DATA_LICENSE.md](DATA_LICENSE.md) for attribution and a summary of the changes.

The authors of the associated paper and dataset confirmed use of the data with citation on 15 December 2026 after I got in touch with them.

### Optional independent preparation

I have included this to check the derivation independently, download the three CSVs below. Keep their dated parent folders together under `cyano_culture_datasets/` outside the project. Each link points to the same upstream revision.

- [`cyano_culture_datasets/04-15-2025 culture/combined_dataset.csv`](https://github.com/ingie-baho/bioreactor-machine-learning/blob/867d5a54b178a146d25c728afdb2016bbc14d2cc/cyano_culture_datasets/04-15-2025%20culture/combined_dataset.csv)
- [`cyano_culture_datasets/04-25-2025 culture/combined_dataset.csv`](https://github.com/ingie-baho/bioreactor-machine-learning/blob/867d5a54b178a146d25c728afdb2016bbc14d2cc/cyano_culture_datasets/04-25-2025%20culture/combined_dataset.csv)
- [`cyano_culture_datasets/06-03-2025 culture/combined_dataset.csv`](https://github.com/ingie-baho/bioreactor-machine-learning/blob/867d5a54b178a146d25c728afdb2016bbc14d2cc/cyano_culture_datasets/06-03-2025%20culture/combined_dataset.csv)

After setting up Python below, pass the directory containing the three dated folders and a **new** destination outside `data/`.

```sh
python prepare_data.py /path/to/cyano_culture_datasets --destination prepared
```

The script reads extracted CSVs directly, prints source hashes and counts, and creates `prepared/optical_events.csv` and `prepared/forecast_data.csv`. To analyse a rebuild independently, use a separate project copy with the generated folder as its initial `data/` directory. This repos current analysis and notebook continue to read the original tables.

## 2. Run locally

### Python environment

The saved notebook ran on Python 3.12.16 (Darwin arm64). Use the existing project interpreter if it already has the required packages. For a fresh Python 3.12 environment on macOS, run the following from the project directory.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### Train and predict

Run these commands from the project directory.

```sh
python analysis.py
python predict.py outputs/inference_1h.csv --horizon 1 --model linear
python predict.py outputs/inference_1h.csv --horizon 1 --model knn
python predict.py outputs/inference_1h.csv --horizon 1 --model gbr
python predict.py outputs/inference_6h.csv --horizon 6 --model linear
python predict.py outputs/inference_6h.csv --horizon 6 --model knn
python predict.py outputs/inference_6h.csv --horizon 6 --model gbr
```

Analysis writes the results, figures and 18 fitted models with combined inputs (six each for linear regression, KNN and GBR). The prediction commands print six example forecasts each. Running analysis again replaces the generated files. Train locally before loading models, especially when scikit-learn versions differ.

### Run the notebook

Open the notebook in Positron or another notebook editor. Select the project’s Python interpreter and set the working directory to the project root. Restart the kernel and run all cells in order. The notebook calls the same analysis and prediction functions as the scripts. Do not run the notebook and the standalone analysis at the same time because both write the same output files.

## 3. Inputs and outputs

All project paths are relative to this repository. The scripts locate their default data, output and model directories relative to their own location. The notebook uses its working directory.

| Path | Purpose |
| --- | --- |
| `prepare_data.py` | Reads three extracted CSVs, filters optical events and calculates forecasting features and targets. |
| `analysis.py` | Validates the prepared cohort, splits chronologically, trains and evaluates models and generates figures. |
| `predict.py` | Loads the requested locally trained linear, KNN or GBR model and prints forecasts. |
| `cyanobacterial_growth_forecasting.ipynb` | Interactive explanation and execution of the analysis. |
| `requirements.txt` | Reference dependency versions and installation input. |
| `data/optical_events.csv` | 504 distinct optical events with original red intensity, timestamp, source row and calculated attenuation and elapsed time. |
| `data/forecast_data.csv` | 973 derived forecast examples (495 one-hour and 478 six-hour examples). |
| `outputs/metrics.csv` | 22 pooled model comparisons. |
| `outputs/run_metrics.csv` | 66 individual cultivation-run evaluations. |
| `outputs/predictions.csv` | Observed and predicted changes for evaluated observations. |
| `outputs/split_manifest.csv` | Training and evaluation assignments. Purged boundary observations are omitted. |
| `outputs/inference_1h.csv`, `outputs/inference_6h.csv` | Example prediction inputs, two observations per run at each horizon. |
| `outputs/*.png` | Five figures: optical history, environment, model comparison, observed versus predicted change and residuals. |
| `models/<model>_<run>_<horizon>h.joblib` and corresponding `.json` | 18 fitted models with combined inputs and their metadata. |
| `REFERENCES.md` | Study, dataset and software references. |
| [DATA_LICENSE.md](DATA_LICENSE.md) | CC BY 4.0 terms, source files and attribution for the two prepared datasets. |
| [LICENSE](LICENSE) | MIT licence for all other original project materials. |

To trace a forecast back to the sensor, use `run` to select the source file. Match `origin_row` and `target_row` in `forecast_data.csv` to `source_row` in `optical_events.csv` for that run. The header counts as line 1. The timestamps and actual interval let you check the nominal horizon.

## 4. Make a prediction

After training, select `--model linear`, `--model knn` or `--model gbr`. Use one of the generated inference CSV files or a CSV with the same historical feature definitions. The input file needs the following columns.

| Column | Meaning |
| --- | --- |
| `run` | One of `04-15-2025`, `04-25-2025`, `06-03-2025`. |
| `recent_rate` | Most recent change in relative attenuation divided by the preceding optical interval in hours. |
| `attenuation` | Current dimensionless relative attenuation. |
| `elapsed_h` | Hours since the first optical event in the run. |
| `temperature` | Mean temperature in the preceding hour (°C). |
| `illumination` | Mean illumination in the preceding hour, in the source's recorded units. |

The optional `horizon` column must agree with `--horizon`. The `origin` column can be retained for identification. Supply only observations from the known culture after its training period, with predictors available at the origin. No future target is required. The output includes `predicted_delta` (future change) and `predicted_attenuation` (current attenuation plus predicted change).

## 5. Methods and results

### From red intensity to the forecast target

The three source files contain 1,892,154 sensor records. Sorting by timestamp and collapsing 21 consecutive identical RGB readings less than 60 seconds apart leaves 504 optical events. The script requires positive red intensities. For each run it calculates relative attenuation as `log10(first red intensity / current red intensity)`. The target is attenuation at the observation nearest in time to the nominal horizon minus current attenuation. A positive change means less red light reached the detector. A seperate calibration would be needed for stimating biomass.

The preceding optical interval must be 45–75 minutes. The nearest reading to the target time must fall within 15 minutes of it. The script retains the recorded timestamps and omits examples without a qualifying target. Temperature and illumination are arithmetic means over the preceding hour, excluding its start and including the forecast origin. The 25 April file lacks 182,917 pH readings. Dissolved oxygen labels differ across files. Excluding both variables avoids imputing pH or assuming that the oxygen channels are equivalent. Illumination retains the recorded scale because the area unit is ambiguous.

#### Figure 1. Optical history

![Relative attenuation against elapsed hours for three cultures. The June run reaches the highest attenuation.](outputs/optical_history.png)

Each curve shows relative attenuation at [eligible one-hour forecast origins](data/forecast_data.csv). The 15 April curve dips below zero when the detector receives more red light than it did at the first reading. Each run has its own reference intensity.

#### Figure 2. Environmental history

![Preceding-hour temperature and illumination against elapsed hours. Illumination varies in April and stays constant in June.](outputs/environment.png)

At the same origins, mean illumination in June stayed at 400 in the recorded units. Temperature varied throughout the run. With no variation in illumination at these origins, the June one-hour model cannot use illumination to distinguish one observation from another.

### Evaluation within each run

For each run and horizon, the last roughly 30% of eligible origins form the test set. Training targets must precede the first test origin. The [split manifest](outputs/split_manifest.csv) records the retained rows.

| Horizon | Eligible | Training | Excluded at boundary | Test |
| --- | ---: | ---: | ---: | ---: |
| 1 h | 495 | 342 | 3 | 150 |
| 6 h | 478 | 315 | 18 | 145 |

The 295 evaluation cases (150 at 1 h and 145 at 6 h) represent 160 distinct forecast origins across three runs. Both horizons share 135 origins. Repeated measurements within a run and overlapping forecast intervals mean that these cases cannot count as 295 independent experimental replicates.

Persistence predicts zero change. Recent trend extends the previous hourly rate over the forecast horizon. The training mean uses the average change in the training set.

Each fitted method uses the same test origins twice. The optical inputs are current attenuation, its most recent rate of change and elapsed time. The combined set adds temperature and illumination. Ordinary least squares, ridge regression (α = 1) and KNN (five equally weighted neighbours) use training means and standard deviations for scaling. GBR uses the original scales and 100 trees with learning rate 0.05, maximum depth 2, at least 10 observations per leaf and random state 42. All settings stay fixed.

### Saved results

The [pooled scores](outputs/metrics.csv) give each test observation equal weight within its horizon. Mean absolute error (MAE) and root mean squared error (RMSE) use dimensionless attenuation units. R² compares squared error with that of a constant equal to the test mean.

| Model | Inputs | 1 h MAE | 1 h RMSE | 1 h R² | 6 h MAE | 6 h RMSE | 6 h R² |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Persistence | baseline | 0.001652 | 0.002350 | -0.444271 | 0.008316 | 0.010991 | -1.097441 |
| Recent trend | baseline | 0.001450 | 0.002523 | -0.664073 | 0.006632 | 0.010833 | -1.037537 |
| Training mean | baseline | 0.001452 | 0.002059 | -0.108617 | 0.006879 | 0.008583 | -0.279110 |
| Linear | Optical | 0.001596 | 0.002356 | -0.451537 | 0.013030 | 0.016430 | -3.686926 |
| Ridge | Optical | 0.001376 | 0.002143 | -0.200507 | 0.009237 | 0.012199 | -1.584088 |
| KNN | Optical | 0.001475 | 0.002054 | -0.103393 | 0.006462 | 0.008285 | -0.191928 |
| GBR | Optical | 0.001293 | 0.001906 | 0.050455 | 0.005447 | 0.007030 | 0.141809 |
| Linear | Combined | 0.001299 | 0.001954 | 0.001692 | 0.008884 | 0.012805 | -1.847064 |
| Ridge | Combined | 0.001255 | 0.001915 | 0.041322 | 0.007387 | 0.010238 | -0.819969 |
| KNN | Combined | 0.001276 | 0.001873 | 0.082424 | 0.005271 | 0.006565 | 0.251768 |
| GBR | Combined | 0.001209 | 0.001855 | 0.099995 | 0.004800 | 0.006080 | 0.358119 |

Adding temperature and illumination reduced pooled MAE for all four fitted methods. GBR with both measurements had the lowest MAE at one hour (0.001209) and six hours (0.004800). These errors were 6.44% and 11.88% lower than for optical-only GBR and 5.23% and 8.95% lower than for KNN with the same five inputs. We report MAE, RMSE and R² to six decimal places and percentage changes to two. We calculate percentage changes from unrounded scores relative to the comparator.

#### Figure 3. Model comparison

![Horizontal bars showing pooled MAE for all 11 configurations at each horizon. Combined GBR has the shortest bar in both panels.](outputs/model_comparison.png)

Compare bar lengths within each panel because the horizontal scales differ. Divide the plotted values by 1,000 to recover the dimensionless MAE in the table. At six hours, adding environmental history reduced linear regression’s MAE from 0.013030 to 0.008884. Combined GBR still had the lowest MAE at 0.004800.

### Why the ranking changes by run

At six hours, linear regression had lower MAE than GBR in the 25 April run (0.001948 versus 0.002445) and the 3 June run (0.002482 versus 0.004446). Both models used all five inputs. In the 15 April run, the gap favoured GBR by a much larger margin (0.006952 for GBR versus 0.020087 for linear regression). That run accounted for 54 of the 145 test observations and reversed the pooled ranking. See [all 66 run-level comparisons](outputs/run_metrics.csv).

Figures 4 and 5 show dimensionless changes and signed errors, respectively. Within each horizon, the models share axis limits. Positive errors indicate overprediction.

#### Figure 4. Observed and predicted changes

![Predicted change against observed change for linear regression, KNN and GBR. Many six-hour linear forecasts for 15 April fall below the diagonal.](outputs/observed_predicted.png)

The dashed diagonal marks perfect agreement. In the upper-right panel, the linear model underestimated many of the larger six-hour increases in the 15 April run. The vertical distance below the line shows how much of each increase the model missed.

#### Figure 5. Signed errors

![Prediction minus observation by forecast date. Most six-hour GBR errors in the June run lie above zero.](outputs/residuals.png)

The lower-right panel shows a persistent tendency to overpredict in June. Combined GBR predicted a larger change than observed at 44 of the 49 six-hour origins. Its mean signed error was +0.004311, close to its MAE of 0.004446. Both values come from the [individual predictions](outputs/predictions.csv).

### Limits of the comparison

Earlier feasibility work examined these observations. Adjacent six-hour windows overlap, so their errors can be correlated. Temperature and illumination may track elapsed time or changes in sensor response. The comparison cannot isolate a causal effect of either variable. Testing transfer would require holding out entire runs.


## 6. References and licensing

Baho, I., Tseo, Y., Zu, Y., Padia, V. and Hunter, I. (2025). An Open-Source Modular Bioreactor Platform for Cultivation of *Synechocystis* sp. PCC 6803 and Extraction of Intracellular Glucose. *Processes*, 13(9), 2985. [DOI 10.3390/pr13092985](https://doi.org/10.3390/pr13092985) · [PubMed record](https://pubmed.ncbi.nlm.nih.gov/41958457/)

The [original data and research code](https://github.com/ingie-baho/bioreactor-machine-learning) accompany the study. See [REFERENCES.md](REFERENCES.md) for publication and software links.

- **Prepared datasets.** When sharing the two CSVs under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), credit the creators, link to the licence and identify changes. [DATA_LICENSE.md](DATA_LICENSE.md) provides a suggested attribution.
- **Other original project materials.** The [MIT licence](LICENSE) applies to the code, notebook and remaining original project materials.
- **Third-party materials** retain their respective licences.
