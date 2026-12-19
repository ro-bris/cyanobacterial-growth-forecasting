# Data licence and attribution

## Licence

The two prepared datasets listed below are available under the [Creative Commons Attribution 4.0 International licence (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

Ingie Baho confirmed permission to use the data with citation. After consulting Ingie Baho, Yitong Tseo confirmed that CC BY 4.0 applies to the research data used here.

CC BY 4.0 permits copying, redistribution and adaptation, including commercial use, subject to appropriate attribution, a link to the licence and an indication of changes. Reuse must not imply endorsement by the original authors, and no additional legal or technological restrictions may be imposed that prevent exercise of the licensed rights.

The [full licence text](https://creativecommons.org/licenses/by/4.0/legalcode.en) governs reuse.

## Original source and attribution

Baho, I., Tseo, Y., Zu, Y., Padia, V. and Hunter, I. (2025). An Open-Source Modular Bioreactor Platform for Cultivation of *Synechocystis* sp. PCC 6803 and Extraction of Intracellular Glucose. *Processes*, 13(9), 2985. [DOI 10.3390/pr13092985](https://doi.org/10.3390/pr13092985) · [PubMed record](https://pubmed.ncbi.nlm.nih.gov/41958457/)

The [published article](https://www.mdpi.com/2227-9717/13/9/2985) 2025 by the authors carries its own [CC BY 4.0 notice](https://creativecommons.org/licenses/by/4.0/).

Both prepared datasets derive from three sensor logs in [ingie-baho/bioreactor-machine-learning](https://github.com/ingie-baho/bioreactor-machine-learning).

- [`cyano_culture_datasets/04-15-2025 culture/combined_dataset.csv`](https://github.com/ingie-baho/bioreactor-machine-learning/blob/867d5a54b178a146d25c728afdb2016bbc14d2cc/cyano_culture_datasets/04-15-2025%20culture/combined_dataset.csv)
- [`cyano_culture_datasets/04-25-2025 culture/combined_dataset.csv`](https://github.com/ingie-baho/bioreactor-machine-learning/blob/867d5a54b178a146d25c728afdb2016bbc14d2cc/cyano_culture_datasets/04-25-2025%20culture/combined_dataset.csv)
- [`cyano_culture_datasets/06-03-2025 culture/combined_dataset.csv`](https://github.com/ingie-baho/bioreactor-machine-learning/blob/867d5a54b178a146d25c728afdb2016bbc14d2cc/cyano_culture_datasets/06-03-2025%20culture/combined_dataset.csv)

See the [source notes](REFERENCES.md) for the one authorship discrepancy I found and links to the original analysis.

## Files covered

| File (relative to repository root) | Contents | Data rows |
| --- | --- | ---: |
| [`data/optical_events.csv`](data/optical_events.csv) | Selected optical measurements and derived relative attenuation and elapsed time | 504 |
| [`data/forecast_data.csv`](data/forecast_data.csv) | Historical predictors and future attenuation-change targets for one-hour and six-hour forecasting | 973 |

I derived both tables from measurements recorded during the runs beginning on 15 April, 25 April and 3 June 2025. No synthetic measurements were introduced.

## Changes to the original data

The [preparation script](prepare_data.py) reads the three original `combined_dataset.csv` files directly and leaves them unchanged. It performs the following steps.

- Parse and sort timestamps, retain source-row identifiers and select records with red optical intensity measurements.
- Remove 21 repeated optical events with identical consecutive RGB readings less than 60 seconds apart.
- Calculate relative optical attenuation as `log10(I_first / I_current)`, elapsed time and recent attenuation-change rate.
- Calculate mean temperature and illumination over the preceding hour, excluding the start of the interval and including the forecast origin.
- For each one-hour and six-hour horizon, select the observation nearest in time to the nominal target time. Accept it only if it falls within 15 minutes of that time. Subtract current attenuation from attenuation at the selected observation. Require a preceding optical interval of 45–75 minutes and finite environmental averages.
- Retain the original row identifiers for forecast origins and targets.

The forecast table contains 495 one-hour and 478 six-hour forecast examples. Relative attenuation describes the optical signal. Estimating biomass would require separate calibration. The forecasting analysis and its conclusions are independent of the original authors' analysis.

## Suggested attribution for reuse

> Adapted from the [experimental data](https://github.com/ingie-baho/bioreactor-machine-learning) accompanying [Baho et al. (2025), *Processes*, 13(9), 2985](https://doi.org/10.3390/pr13092985). I (Rohan R) filtered repeated readings, calculated optical and environmental features and constructed forecast targets. The prepared datasets are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

When sharing the data, retain the applicable attribution and notices, including the record of earlier modifications. Identify any further changes you make.

## Software and other materials

This data licence notice covers only the two CSV files listed above. The [MIT licence](LICENSE) applies to the remaining original project materials. Third-party materials retain their respective licences.

The data are provided without warranties, subject to the terms of CC BY 4.0.
