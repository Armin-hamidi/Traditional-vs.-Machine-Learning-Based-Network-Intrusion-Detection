# Beyond Signatures
### Traditional and machine-learning network intrusion detection — controlled method study

![Scope](https://img.shields.io/badge/scope-controlled%20fixture-blue) ![Tests](https://img.shields.io/badge/tests-6%20passed-brightgreen)

A reproducible independent study of how known-pattern rules and statistical classifiers trade off coverage, false alerts, generalization and computation. Read the [research paper (PDF)](paper/research_paper.pdf), [methodology](documentation/methodology.md), and [annotated literature review](literature_review/annotated_bibliography.md).

**Evidence boundary:** the included experiments use generated harmless UDP inspection-policy events, not genuine attacks. The traditional baseline is a Python content rule, **not a measured Suricata run**. Public benchmark data and Suricata were inaccessible in the execution environment. The repository includes a local Suricata fixture workflow and a UNSW-NB15 loader, both tested only with mock inputs. No claim of production intrusion detection or zero-day performance is made. The paper is an independent research report, not a peer-reviewed publication.

## Questions

1. When a fixed rule has narrow coverage, do learned scores recover more positive cases?
2. What happens to false alerts, precision and category-specific recall?
3. What fitting and scoring costs accompany the differences?
4. What changes when a category is absent from fitting and validation?

## Methods and dataset

Generated 9,000 offline UDP events in 60 groups; after removing 11 duplicate feature vectors, 8,989 remained: 5,392 train, 1,798 validation, 1,799 test. No payload duplicates or missing features. Five ML models, a literal-marker rule and an always-normal reference. Novel category held out; fixed seed and 3 timing repeats. Six payload statistics (not the marker itself). See [data assessment](datasets/dataset_sources.md) for CICIDS2017, CSE-CIC-IDS2018 and UNSW-NB15.

## Measured results — controlled fixture only

| Method | Accuracy | Precision | Recall | F1 | FPR | FNR |
|---|---:|---:|---:|---:|---:|---:|
| Logistic regression | 0.770 | 0.572 | 0.777 | 0.659 | 0.233 | 0.223 |
| Decision tree | 0.795 | 0.616 | 0.755 | 0.678 | 0.189 | 0.245 |
| Random forest | 0.804 | 0.693 | 0.565 | 0.622 | 0.100 | 0.435 |
| XGBoost | 0.814 | 0.921 | 0.384 | 0.542 | 0.013 | 0.616 |
| Isolation forest | 0.837 | 0.878 | 0.501 | 0.638 | 0.028 | 0.499 |
| Marker rule | 0.798 | 0.808 | 0.384 | 0.521 | 0.037 | 0.616 |
| Always normal | 0.714 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 |

The decision tree produced the highest all-test F1 (0.678); isolation forest had the highest accuracy (0.837); logistic regression had the highest recall (0.777) but flagged 23.3% of normal events. The marker rule detected 86.9% of the marked category and none of the novel category. XGBoost had low false alarms but missed many positives. These observations depend on the fixture generator and fixed operating points.

![Measured detection comparison](figures/02_detection.png)

![Measured category alert rates](figures/04_categories.png)

![Measured throughput](figures/09_throughput.png)

The scoring cost excludes feature extraction, network input and logging. Read [raw results](experiments/results/fixture/), [summary metrics](experiments/results/fixture/summary_metrics.csv), and [resource summary](experiments/results/fixture/summary_resources.csv). Charts are 300 dpi. Rule training time is N/A, not zero. The report distinguishes category holdout from a real zero-day test.

## Quick start

Kali or compatible Linux, Python 3.13 recommended. From the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m src.train_models --out experiments/results/local_fixture
python -m src.visualization --results experiments/results/local_fixture --output figures/local_fixture
```

See [installation](documentation/installation.md) for Windows and Kali setup, and [reproduction guide](documentation/reproduction_guide.md) for the real Suricata command and public CSV workflow. New results have separate directories. The included PDF can be rebuilt with `python -m src.build_paper` from the checked-in fixture results.

## Layout

```text
paper/                       Research PDF (build source in src/)
src/                         Fixture, preprocessing, ML, scoring, charts, PDF
tests/                       Six automated checks
literature_review/           Review, annotated sources, BibTeX
datasets/                    Public data provenance and access
experiments/configurations/  Fixed settings and lab-only rule
experiments/results/fixture/ Generated PCAP, CSV, predictions, timings, logs
figures/                     13 measured charts
documentation/               Setup, methodology, reproduction
```

## Limitations and next work

The dataset is purpose-designed and cannot establish real attack detection. Three identical-seed repetitions do not provide independent statistical evidence. Process RAM is measured in one Python interpreter; wall-clock and CPU results vary by machine. Real paired flow/alert joins, rule coverage and cross-dataset validation are pending. The published literature documents substantial dataset quality risks; the corrected CIC dataset is preferable for a future paired study.

## References and citation

The starting reference is Liu and Lang (2019), [Machine Learning and Deep Learning Methods for Intrusion Detection Systems: A Survey](https://doi.org/10.3390/app9204396). Further sources are in [references.bib](literature_review/references.bib) and [annotated bibliography](literature_review/annotated_bibliography.md). Cite the original sources when using public data. Review authorship and licensing before public release; the project intentionally does not assert an institutional affiliation or publication venue.
