# Sources

Baho, I., Tseo, Y., Zu, Y., Padia, V. and Hunter, I. (2025). An Open-Source Modular Bioreactor Platform for Cultivation of *Synechocystis* sp. PCC 6803 and Extraction of Intracellular Glucose. *Processes*, 13(9), 2985. [DOI 10.3390/pr13092985](https://doi.org/10.3390/pr13092985) · [PubMed record](https://pubmed.ncbi.nlm.nih.gov/41958457/)

The citation follows the five authors listed by the [publisher](https://www.mdpi.com/2227-9717/13/9/2985) and [Crossref](https://www.mdpi.com/2227-9717/13/9/2985). [PubMed](https://pubmed.ncbi.nlm.nih.gov/41958457/) also lists Gregory Stephanopoulos.

## Data and original analysis

- [`cyano_culture_datasets/04-15-2025 culture/combined_dataset.csv`](https://github.com/ingie-baho/bioreactor-machine-learning/blob/867d5a54b178a146d25c728afdb2016bbc14d2cc/cyano_culture_datasets/04-15-2025%20culture/combined_dataset.csv)
- [`cyano_culture_datasets/04-25-2025 culture/combined_dataset.csv`](https://github.com/ingie-baho/bioreactor-machine-learning/blob/867d5a54b178a146d25c728afdb2016bbc14d2cc/cyano_culture_datasets/04-25-2025%20culture/combined_dataset.csv)
- [`cyano_culture_datasets/06-03-2025 culture/combined_dataset.csv`](https://github.com/ingie-baho/bioreactor-machine-learning/blob/867d5a54b178a146d25c728afdb2016bbc14d2cc/cyano_culture_datasets/06-03-2025%20culture/combined_dataset.csv)

- [Sensor summaries for the 15 April record](https://github.com/ingie-baho/bioreactor-machine-learning/blob/867d5a54b178a146d25c728afdb2016bbc14d2cc/data_preprocessing.ipynb)
- [Sensor summaries for the 3 June record](https://github.com/ingie-baho/bioreactor-machine-learning/blob/867d5a54b178a146d25c728afdb2016bbc14d2cc/data_preprocessing_06.03.2025.ipynb)
- [Light/dark regression](https://github.com/ingie-baho/bioreactor-machine-learning/blob/867d5a54b178a146d25c728afdb2016bbc14d2cc/regressors_onoff.ipynb)
- [Continuous-light regression](https://github.com/ingie-baho/bioreactor-machine-learning/blob/867d5a54b178a146d25c728afdb2016bbc14d2cc/regressors_cont.ipynb)

In the preprocessing notebooks, `process_sensor_data` summarises measurements during the interval whose change the authors estimate. The regression notebooks use shuffled ten-fold cross-validation. See also [Figure 5 of the paper](https://www.mdpi.com/2227-9717/13/9/2985). Here, predictors stop at the forecast origin and evaluation uses later observations in each run. The errors address different questions and cannot rank the studies directly.

Data repository — [ingie-baho/bioreactor-machine-learning](https://github.com/ingie-baho/bioreactor-machine-learning)

I adapted the three sensor logs into two datasets under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [DATA_LICENSE.md](DATA_LICENSE.md) for the source files, modifications and suggested attribution.

## Statistical software

Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, 12, 2825–2830. [JMLR article](https://jmlr.org/papers/v12/pedregosa11a.html)
