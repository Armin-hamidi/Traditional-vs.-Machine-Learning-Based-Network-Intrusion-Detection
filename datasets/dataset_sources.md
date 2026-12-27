# Public dataset assessment

All reported counts below describe published distributions, not files inspected here. Exact counts depend on release and cleaning. No public dataset is bundled or measured in this release.

| Dataset | Published scale / representation | Coverage | Data quality and feasibility |
|---|---|---|---|
| CICIDS2017 | About 2.83 million rows in the commonly used original ML CSV variant; ~80 features; full packed corpus ~48.4 GB (COMIDDS) | Benign; brute force, DoS/DDoS, botnet, scan, web, infiltration, Heartbleed | Unequal classes and capture-day associations. Corrected labels and extraction are recommended [13, 14, 34]. Download one day or corrected subset, not full PCAPs. |
| CSE-CIC-IDS2018 | About 16 million rows in common published CSV descriptions; ~80 features; ~220 GB packed (COMIDDS) | Benign plus seven attack scenarios | Imbalance, labeling and feature errors [14]; large enough to exceed VM storage. Select individual day/file only. |
| UNSW-NB15 | 2,540,044 original records; 49 derived features in full representation, official train/test subsets 175,341 / 82,332 (reported release counts); ~100 GB full packet archive | Nine attack families: Fuzzers, Analysis, Backdoors, DoS, Exploits, Generic, Reconnaissance, Shellcode, Worms | Lab-generation and distribution artifacts; split lacks session IDs, and feature-vector dedup cannot ensure session independence. Two CSVs are practical; full PCAPs are not. |

**Missing values and imbalance:** CIC correction studies [13,14] document feature and labeling errors. Do not treat a published count or a cleaned mirror as an audit of your selected version. Report per-class counts, missing/non-finite cells, contradictory labels and duplicate vectors before and after preprocessing. UNSW raw corpus is heavily benign-dominated; subset proportions differ. For the two official split CSVs, the loader writes a missing-value audit and final distribution. Missing values and exact class frequencies for the chosen public files remain unmeasured here.

## Acquisition

- CICIDS2017: https://www.unb.ca/cic/datasets/ids-2017.html — follow the provider download form. Original flow and PCAP downloads are separate. The corrected release and its version notes are at https://intrusion-detection.distrinet-research.be/WTMC2021/tools_datasets.html and https://intrusion-detection.distrinet-research.be/CNS2022/index.html. Cite both original and correction papers. The official page makes data available for research and requests citation; verify redistribution rights separately.
- CSE-CIC-IDS2018: https://www.unb.ca/cic/datasets/ids-2018.html and https://registry.opendata.aws/cse-cic-ids2018/. The provider permits redistribution with attribution and an AWS registry link. Use AWS CLI only if you choose this dataset; list objects first, select a small file, and record the key, size and SHA-256. Do not sync the whole bucket.
- UNSW-NB15: https://research.unsw.edu.au/projects/unsw-nb15-dataset (provider page unavailable during this session); alternate institutional catalog https://fkie-cad.github.io/COMIDDS/content/datasets/unsw_nb15/ links the university-hosted download. Original paper https://doi.org/10.1109/MilCIS.2015.7348942. Obtain the official header-bearing `UNSW_NB15_training-set.csv` and `UNSW_NB15_testing-set.csv`, not the four raw CSV files. Academic research permission is reported for this dataset; review provider terms before reuse and do not commit the CSVs.

### Decisions
Primary public ML benchmark planned: UNSW-NB15 official split, numeric common features, approximately 60k training-source and 40k test records maximum after deterministic category sampling. Corrected CICIDS2017 is the preferred independent *method validation* and paired IDS follow-up. Its different feature schema means cross-dataset model transfer requires a shared feature extractor; not implemented. CSE-CIC-IDS2018 is deferred. The actually executed experiment instead uses a synthetic, harmless UDP fixture to exercise the full ML/rule comparison plumbing.

### Access log
- Python/container network: DNS lookup of raw.githubusercontent.com failed.
- Public UNSW small mirror CSV URLs opened through web retrieval returned inaccessible; direct download rejected because the URL could not be retrieved. No dataset file obtained.
- Suricata executable not present in the environment. No installation attempted because external network retrieval was unavailable.
- No claims of public corpus missing-value counts, class distribution measurements, or genuine engine alerts are made.

References: see numbered [bibliography](../literature_review/annotated_bibliography.md), particularly [9–14, 28–31, 34].
