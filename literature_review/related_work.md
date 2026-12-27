# Related work

## Review method
Targeted searches of NIST, IEEE, ACM, USENIX, journal publisher records, university dataset sites and official manuals covered five themes. The supplied Liu and Lang survey [1] is useful for orienting the research question but cannot establish the superiority of any detector. This review does not aggregate heterogeneous published benchmark scores; different samples, attack prevalence, features, thresholds and split strategies invalidate a simple leaderboard.

## A. Traditional detection [2, 3, 6, 7, 8, 32]
A signature represents a pattern or condition that the engine can test against traffic. Snort's historical implementation illustrates the rule-centered design; Suricata supports protocol-aware rules and structured logs. Fixed rules can be audited and changed without refitting a model. Their coverage depends on the available rule set, the observation point, protocol decoding, and visibility of content. Rule management and configuration are experimental variables, not implementation details to omit. A signature match is an alert rather than proof of compromise.

## B. Machine learning in cybersecurity [1, 4, 5, 13, 14, 20]
Supervised methods estimate a decision rule from labeled observations; anomaly detectors rank deviations from a reference distribution. Sommer and Paxson emphasize the operational distance between a closed benchmark and real network security. Arp et al. explain how experimental design can undermine results. The CIC dataset correction studies make those issues concrete: errors can enter during capture, feature extraction and label construction. These sources support a conservative claim: ML has the potential to complement known-pattern rules, but measured performance requires a trustworthy test population.

## C. Algorithms [15, 16, 17, 18, 19, 20]
Logistic regression is a regularized linear classifier, a decision tree learns conditional partitions, random forest aggregates randomized trees, XGBoost builds additive trees, and isolation forest scores observations by how readily they are isolated. The first four are supervised in this experiment. Isolation forest sees only normal training records and uses a benign validation quantile to set its operating point. Algorithm names alone do not determine recall or speed; feature representation, model depth and operating threshold matter.

## D. Metrics [21, 22, 23, 24, 33]
Accuracy can hide failures under imbalance. Precision quantifies the fraction of alerts that are correct and recall quantifies the fraction of positive examples detected. ROC curves describe discrimination across thresholds; PR curves expose alert precision under the evaluation prevalence. The base-rate problem explains why seemingly low false positive rates can still overwhelm operators. A binary rule has only an operating point; it is not ranked alongside continuous-score models using artificial AUC values.

## E. Computational cost [6, 18, 19, 25, 26, 27, 32]
Separate model fitting, scoring, parsing, and logging. Wall time and process CPU time are different quantities, and RSS includes libraries and other retained allocations. Batch throughput is not network throughput, and single-call latency is not packet-to-alert delay. RFC 9411 is useful for configuration discipline and repeatability but expressly excludes ML/behavioral systems; this study does not claim compliance. Suricata tuning guidance shows why engine version and rules affect cost. Repeat timings on the actual deployment hardware before making a procurement or capacity decision.

## Dataset selection [9–14, 28–31, 34]
The three datasets cover useful but historically fixed lab environments. CICIDS2017 is the preferred future paired packet/flow benchmark if corrected labels and join keys can be obtained. UNSW-NB15's official CSV splits are the most practical first public-data ML experiment on a 5 GB VM. CSE-CIC-IDS2018 is a larger follow-up; downloading a full archive is not justified for initial development. No public-data measurement was obtained in the supplied run.

See the numbered [annotated bibliography](annotated_bibliography.md) and [BibTeX](references.bib).
