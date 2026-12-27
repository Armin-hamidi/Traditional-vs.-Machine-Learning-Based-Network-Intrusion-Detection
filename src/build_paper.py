"""Rebuild the fixed evidence release from checked-in measured data and chart files."""
from pathlib import Path
from xml.sax.saxutils import escape
import json
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER,TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Table,TableStyle,Image,KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT=Path(__file__).resolve().parents[1];RESULT=ROOT/'experiments/results/fixture';FIG=ROOT/'figures'
NAVY=colors.HexColor('#18364B');TEAL=colors.HexColor('#176D74');GRAY=colors.HexColor('#53616A');LIGHT=colors.HexColor('#E9F0F2')
W,H=A4;M=19*mm;CW=W-2*M
styles={
 'title':ParagraphStyle('title',fontName='Helvetica-Bold',fontSize=29,leading=34,textColor=NAVY,spaceAfter=18),
 'subtitle':ParagraphStyle('subtitle',fontName='Helvetica',fontSize=14,leading=21,textColor=GRAY,spaceAfter=20),
 'h1':ParagraphStyle('h1',fontName='Helvetica-Bold',fontSize=20,leading=24,textColor=NAVY,spaceAfter=12),
 'h2':ParagraphStyle('h2',fontName='Helvetica-Bold',fontSize=12,leading=16,textColor=TEAL,spaceBefore=9,spaceAfter=5),
 'body':ParagraphStyle('body',fontName='Times-Roman',fontSize=11,leading=15.4,textColor=colors.HexColor('#17212A'),spaceAfter=8),
 'small':ParagraphStyle('small',fontName='Helvetica',fontSize=8.5,leading=11,textColor=GRAY,spaceAfter=6),
 'caption':ParagraphStyle('caption',fontName='Helvetica',fontSize=9,leading=12,textColor=GRAY,spaceAfter=10),
 'cell':ParagraphStyle('cell',fontName='Helvetica',fontSize=8,leading=10.5,textColor=colors.HexColor('#17212A')),
 'headcell':ParagraphStyle('headcell',fontName='Helvetica-Bold',fontSize=8,leading=10.5,textColor=colors.white),
 'ref':ParagraphStyle('ref',fontName='Times-Roman',fontSize=9.5,leading=12.5,spaceAfter=7,splitLongWords=True),
}
story=[]
def p(t,sty='body'):story.append(Paragraph(t,styles[sty]))
def h(t):p(t,'h2')
def page(t):
    if story:story.append(PageBreak())
    p(t,'h1')
def table(rows,widths=None):
    cells=[[Paragraph(escape(str(x)),styles['headcell' if j==0 else 'cell']) for x in row] for j,row in enumerate(rows)]
    t=Table(cells,colWidths=widths or [CW/len(rows[0])]*len(rows[0]),repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),NAVY),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,LIGHT]),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LINEBELOW',(0,0),(-1,0),.8,TEAL)]));story.append(t);story.append(Spacer(1,8))
def chart(name,caption,max_h=250):
    from PIL import Image as PILImage
    path=FIG/(name+'.png');x,y=PILImage.open(path).size;w=min(CW,max_h*x/y);im=Image(str(path),width=w,height=w*y/x);im.hAlign='CENTER';story.append(im);p(caption,'caption')
def fmt(x):return f'{x:.3f}'

def make():
    global story;story=[]
    metrics=pd.read_csv(RESULT/'summary_metrics.csv');allm=metrics[metrics.scenario=='all'];resources=pd.read_csv(RESULT/'summary_resources.csv');cats=pd.read_csv(RESULT/'category_metrics.csv');dist=pd.read_csv(RESULT/'distribution.csv');refs=json.loads((ROOT/'literature_review/references.json').read_text());env=json.loads((RESULT/'environment.json').read_text());cfg=json.loads((RESULT/'run_config.json').read_text());audit=json.loads((RESULT/'data_audit.json').read_text())
    # PAGE 1
    story.append(Spacer(1,26*mm));p('INDEPENDENT RESEARCH REPORT  /  CONTROLLED METHOD STUDY','small');story.append(Spacer(1,14*mm))
    p('Beyond Signatures: A Comparative Evaluation of Traditional and Machine Learning-Based Network Intrusion Detection Systems','title')
    p('Detection Accuracy, False Positives, Generalization, and Computational Resource Consumption','subtitle');story.append(Spacer(1,13*mm))
    table([['Evidence status','Scope'],['Measured','Five ML models and two baselines on 8,989 retained synthetic UDP events; three timing repetitions.'],['Not measured','Public benchmark data, genuine Suricata alerts and full-engine comparative resource cost.'],['Publication type','Preliminary independent technical report; not peer-reviewed.']],[38*mm,CW-38*mm]);story.append(Spacer(1,14*mm));p('December 2026  •  Version 0.1.0','small');p('No institutional affiliation or authorship identity is asserted.','small')
    # PAGE 2
    page('Abstract')
    p('Network intrusion detection systems must recognize suspicious activity without creating an unmanageable volume of false alerts. Signature-based systems match known conditions; machine-learning systems infer patterns from examples or from a reference distribution. This report investigates their trade-offs through a reproducible controlled method study and a literature-based design for a subsequent real-traffic benchmark. Five models (logistic regression, decision tree, random forest, XGBoost and isolation forest) were compared with a literal-marker rule and an always-normal reference on 9,000 generated UDP datagrams. The datagrams contained harmless text, not malicious traffic. Eleven duplicate feature vectors were removed, yielding 8,989 observations, of which 1,799 formed the held-out test partition. A fourth positive pattern was absent from training and validation. The decision tree achieved the highest all-test F1-score (0.678); isolation forest had the highest accuracy (0.837). Logistic regression identified 93.4% of the held-out category but flagged 23.3% of normal test events. The marker rule recognized 86.9% of its intended category and none of the held-out category. Timing and memory measurements were collected in three repeat runs. Public data retrieval failed and Suricata was unavailable, so neither actual intrusion detection nor full-engine performance was established. The results demonstrate trade-offs and validate the experimental pipeline; they do not establish that machine learning outperforms operational signature-based IDS. The accompanying repository preserves measurements and provides a procedure for extending the study to authorized, labeled captures.')
    p('<b>Keywords:</b> network intrusion detection; signature matching; machine learning; anomaly detection; false positives; reproducibility; benchmark design; unseen categories.','small')
    h('Contents')
    table([['Section','Page'],['1. Introduction, research questions and objectives','3'],['2. Background and related work','4–5'],['3. Dataset assessment and selection','6'],['4. Methodology and experimental integrity','7'],['5. Experimental environment and implementation','8'],['6. Results: detection, generalization and computation','9–14'],['7. Discussion, limitations and future work','15–16'],['8. Conclusion','16'],['References','17–19']],[CW-22*mm,22*mm])
    # PAGE 3
    page('1. Introduction')
    p('Intrusion detection is a decision problem under uncertainty. A sensor observes packets or derived records and raises alerts that analysts must investigate. An alert does not automatically mean that a host was compromised. Likewise, the absence of an alert does not establish that a connection was safe. The central engineering question is not simply which detector reports the highest accuracy, but which combination of detection coverage, false-alert burden and computational requirements is acceptable in a particular environment.')
    p('Traditional systems are attractive because a known signature has an interpretable reason for matching. Statistical classifiers can assign a high score to observations that do not contain an explicitly known pattern. Yet models depend on how data are generated and labeled; apparent success in a closed dataset may disappear when traffic changes [1–5]. It is important to measure the advantages of both families rather than assume that newer techniques dominate established tools.')
    h('1.1 Research questions')
    p('<b>RQ1.</b> How do fixed-pattern rules and learned models differ in accuracy, precision, recall, F1, false positives and false negatives on a shared evaluation population?<br/><b>RQ2.</b> How does detection vary by positive category, including one category not present during training or validation?<br/><b>RQ3.</b> What are the measured computational costs of fitting and scoring, and which parts of a real IDS pipeline are excluded?<br/><b>RQ4.</b> What evidence is necessary before findings from a laboratory comparison can be generalized to operational network intrusion detection?')
    h('1.2 Objectives and contributions')
    p('The first objective is to establish a reproducible measurement framework, with fixed partitions, recorded parameters, raw predictions and resource timing. The second is to compare five representative learning algorithms with an interpretable rule baseline and a trivial classifier. The third is to document a realistic future benchmark involving Suricata and a public dataset, including the conditions required for a fair comparison. The distinction between the intended and executed studies is essential: only the controlled fixture was measured in this release.')
    # PAGE 4
    page('2. Background and related work')
    h('2.1 Signature-based detection')
    p('A network signature specifies conditions such as a protocol property or content pattern. The engine inspects traffic and emits an alert if a rule matches. NIST describes signatures and anomaly techniques as distinct detection approaches [2]. Roesch’s Snort paper [3] illustrates how a lightweight rule-oriented network detector can operate on packet traffic. The benefit is direct traceability: an analyst can identify the rule responsible for an alert. Rule maintenance, sensor placement and visibility determine how much useful activity the engine can inspect.')
    p('Suricata adds protocol-aware analysis and configurable event output. Its offline capture mode can process stored packet data, while EVE JSON enables reproducible alert extraction [6, 7]. A rule-management utility helps obtain and update signatures [8]. For benchmarking, the rule set must be frozen: changing a rule snapshot changes both the detection task and the computational workload. Tuning also changes inspection and thread behavior [32]. A mature engine is therefore not equivalent to a single substring search.')
    h('2.2 Machine learning in security')
    p('Supervised learning uses labeled examples to estimate a decision boundary. Anomaly detection, by contrast, may learn what is common without requiring a representative sample of every positive category. The resulting anomaly score is not the probability that an intrusion occurred. An operational threshold is needed to translate scores into alerts. Liu and Lang [1] provide a useful taxonomy of intrusion detection and learning methods. Their survey supports the selection of algorithms and evaluation dimensions, but is not direct evidence about the superiority of any method in this experiment.')
    p('Sommer and Paxson [4] discuss the gap between machine-learning research and operational network intrusion detection. Arp and colleagues [5] identify evaluation pitfalls in security applications, including inappropriate test assumptions. These considerations motivated the decision to separate groups, prevent label-derived features and retain a complete manifest of evaluation records.')
    h('2.3 Data quality as a research variable')
    p('The CICIDS2017 dataset paper [9] was designed to improve the realism and utility of network benchmarks. Later studies [13, 14] found problems in capture construction, feature extraction and labeling for CICIDS2017 and CSE-CIC-IDS2018. A clean-looking CSV is therefore insufficient evidence of valid ground truth. The selected benchmark version, extraction tool and label construction must be recorded. This report does not pool published accuracy numbers from incompatible studies.')
    # PAGE 5
    page('2. Background and related work (continued)')
    h('2.4 Five learning algorithms')
    table([['Algorithm','Decision mechanism','Relevant trade-off'],['Logistic regression [15]','Regularized linear log-odds; sigmoid maps score to a probability-like value.','Simple, fast; limited nonlinear interactions.'],['Decision tree [16]','Greedy recursive feature splits.','Readable and fast; sensitive to data changes.'],['Random forest [17]','Average of many randomized trees.','Reduced instability; more memory and scoring work.'],['XGBoost [18]','Sequential additive trees fit loss gradients.','Flexible nonlinear model; tuning and workload affect cost.'],['Isolation forest [19]','Short isolation paths indicate unusual observations.','Can learn normal-only data; threshold and normal coverage matter.']],[36*mm,73*mm,CW-109*mm])
    p('The supervised methods are fitted to the same binary labels. Logistic regression is standardized because scale affects its optimization and regularization. Tree-based methods learn threshold partitions and do not require that transformation. Isolation forest instead fits normal observations and uses the normal validation distribution to set a threshold. The scikit-learn framework [20] provides consistent preprocessing and evaluation interfaces. The selected hyperparameters are deliberately modest; they are not a search for the globally best model.')
    h('2.5 Metrics and computational performance')
    p('ROC analysis [21] studies ranking across thresholds, while precision–recall analysis is particularly useful when positive events are rare [22, 23]. Metric definitions follow the software documentation [24]. Axelsson’s base-rate analysis [33] shows why false alarms can dominate even when nominal error rates look small. A meaningful benchmark should give the confusion counts, not only a single headline score.')
    p('Resource comparisons require a common workload, stated configuration and repeated timing. RFC 9411 [25] describes reproducible device benchmarking, but explicitly excludes learning and behavioral systems; it is used here for general measurement discipline rather than claimed compliance. The psutil and Python time documentation [26, 27] define the measurements used for memory, CPU and elapsed time. Network capture and alert logging must be included before end-to-end claims can be made.')
    # PAGE 6
    page('3. Dataset assessment and selection')
    table([['Corpus','Published size and features','Quality, access and suitability'],['CICIDS2017 [9,10,13,28]','~2.83M original ML CSV rows; ~80 features; full archive ~48.4 GB packed.','Five-day lab capture. Unequal classes; documented extraction/label issues. A corrected, small capture is preferred for a paired follow-up.'],['CSE-CIC-IDS2018 [11,14,29,31]','~16M common CSV rows; ~80 features; ~220 GB packed.','Seven scenarios and larger host environment. Data errors; full download exceeds VM storage. Choose a single file.'],['UNSW-NB15 [12,30]','2,540,044 original records, 49 full-set features; published train/test 175,341 / 82,332; full captures ~100 GB.','Nine attack families. Generated lab traffic; compact official CSV split suitable for first public ML run.']],[39*mm,64*mm,CW-103*mm])
    p('CICIDS2017 and CSE-CIC-IDS2018 include benign traffic and categories such as denial of service, brute force, botnet and web activity; UNSW-NB15 includes Fuzzers, Analysis, Backdoors, DoS, Exploits, Generic, Reconnaissance, Shellcode and Worms. These labels are not interchangeable. Class frequencies and missing/non-finite values depend on the specific release; none of the public files was downloaded or audited here. Corrected CIC versions [34] have different record counts from the original. The size estimates refer to full corpus archives, not necessarily the smaller flow-only CSVs.')
    h('3.1 Selection and licensing')
    p('UNSW-NB15 is the proposed primary public-flow benchmark because its two published split files avoid large capture downloads. A corrected CICIDS2017 subset is preferred for independent methodological validation and future same-capture comparison. The 2018 corpus is deferred. UNB requests citation for CICIDS2017 and explicitly permits CSE-CIC-IDS2018 redistribution with attribution and an AWS link [10, 11, 31]. UNSW academic-use permission is reported; verify the original terms before redistribution. No public raw datasets are included.')
    h('3.2 Actual evidence obtained')
    p('The container could not resolve an external host; web retrieval of two candidate CSV URLs failed, and the Suricata executable was absent. The executed fallback is a generated offline UDP fixture with known inspection-policy labels. This removes the dependency on external downloads but substantially limits external validity. The public-data measurements and engine comparison remain pending.')
    # PAGE 7
    page('4. Methodology and experimental integrity')
    h('4.1 Controlled traffic fixture')
    p('The generator creates 60 groups of 150 UDP datagrams with harmless random text and a shared group-level length shift. A normal category forms the negative class. The marked category tends to contain an inspection marker; the bulk category tends to contain longer and more digit-heavy content; the novel category tends to have more uppercase characters and is generated only in test. Category labels are assigned by the generator, not by the detector. Some normal events contain the marker, some marked events do not, and positive distributions overlap. The labels are artificial policy labels, not attacks.')
    p('Every datagram is serialized into an Ethernet/IPv4/UDP packet in a PCAP using documentation IP addresses. No packets are sent. A unique source port maps packets to the manifest; this identifier is deliberately excluded from model inputs. The fixed rule searches for the literal marker in the payload. The learning algorithms receive only six numeric statistics: payload length, byte entropy, digit fraction, space fraction, unique-byte fraction and uppercase fraction. The marker itself is excluded, although it can indirectly affect statistics. Byte entropy is H = −Σ p(b) log<sub>2</sub> p(b), where p(b) is the observed byte frequency.')
    h('4.2 Partitioning and preprocessing')
    p('Groups 0–35 are training, 36–47 validation, and 48–59 test. The novel category occurs only in the final partition. Exact feature-vector duplicates are removed in temporal order without reference to labels. The audit records 11 removed vectors, no duplicate payloads, and no missing features. This leaves 5,392 training, 1,798 validation and 1,799 test observations. No group crosses partitions. The retained manifest, rather than all packets in the capture, defines the scoring denominator.')
    p('Median imputation is fitted on training data; logistic regression additionally fits a standard scaler. The three balanced supervised estimators use inverse-frequency class weights. XGBoost is unweighted. Fixed hyperparameters are used, with no test-set tuning. Supervised scores are thresholded at 0.5. Isolation forest is fitted only to normal training events; its threshold is the 95th percentile of benign validation anomaly scores. These are distinct operating points, not comparisons at equal false-positive rates.')
    h('4.3 Generalization protocol')
    p('Three evaluation views are computed: the complete test population, seen categories with normal events, and the unseen category with normal events. The last view is a category holdout under the same synthetic generator. It is not a zero-day exploit experiment. Repeating the fixed seed three times checks timing repeatability; it does not provide independent confidence intervals for detection quality.')
    # PAGE 8
    page('5. Experimental environment and implementation')
    table([['Item','Measured environment / fixed setting'],['Operating system',env['platform']],['Processor',env['cpu_model']+'; 5 logical CPUs visible, 1 numerical worker requested'],['Memory',f"{env['visible_ram_mib']:.1f} MiB visible to process; shared execution container"],['Python',env['python'].split(' (')[0]],['Libraries',', '.join(f'{k} {v}' for k,v in env['versions'].items())],['Repetitions','3 fits at seed 42; 10 warm scoring batches per repetition; 100 individual calls'],['Suricata','Not installed or executed; local reproduction instructions and fixture-only rule provided.']],[39*mm,CW-39*mm])
    h('5.1 Planned user environment')
    p('The intended target is a Windows 11 Enterprise host (16 GB RAM) with a Kali Linux VM (2 vCPUs, 5 GB RAM, 100 GB virtual disk). The controlled fixture and capped CSV workload should fit this setup. The recorded measurements were collected in a different Linux container, not on that VM. Absolute timing and memory results should be remeasured locally. The repository includes isolated Python installation and verification instructions.')
    h('5.2 Model configurations')
    table([['Method','Fixed parameters'],['Logistic regression','500 iterations maximum; balanced weights; standard scaling'],['Decision tree','Depth 8; minimum leaf 15; balanced weights'],['Random forest','80 trees; depth 12; minimum leaf 5; balanced weights'],['XGBoost','80 trees; depth 4; learning rate 0.1; row/column subsample 0.9; hist'],['Isolation forest','80 trees; normal-only fit; validation threshold'],['Marker / always normal','No fitting; one literal pattern / no positive predictions']],[40*mm,CW-40*mm])
    p('All settings, versions, raw predictions and logs are preserved. An offline Suricata rule and EVE evaluator are supplied for the fixture; only the evaluator’s mock-input test has been executed. On public captures the tuple/time join must be validated separately.','small')
    # PAGE 9
    page('6. Results: dataset and evaluation metrics')
    h('6.1 Retained dataset distribution')
    piv=dist.pivot(index='split',columns='category',values='count').fillna(0).reindex(['train','validation','test'])
    table([['Split','Normal','Marked','Bulk','Novel','Total']]+[[s]+[int(piv.loc[s,k]) for k in ['normal','marked','bulk','novel']]+[int(piv.loc[s].sum())] for s in piv.index],[37*mm]+[(CW-37*mm)/5]*5)
    chart('01_distribution','Fig. 1. The test set contains 515 positive and 1,284 normal events. The novel category appears only in test.',235)
    h('6.2 Definitions')
    p('TP is a positive event correctly flagged; TN is a normal event correctly unflagged; FP is a normal event flagged; FN is a positive event missed. With N = TP + TN + FP + FN:')
    table([['Metric','Equation'],['Accuracy','(TP + TN) / N'],['Precision','TP / (TP + FP)'],['Recall / TPR','TP / (TP + FN)'],['F1','2 × precision × recall / (precision + recall)'],['False-positive rate','FP / (FP + TN)'],['False-negative rate','FN / (FN + TP)']],[55*mm,CW-55*mm])
    p('Undefined precision when no alerts occur is set to zero as an explicit software convention. ROC-AUC and average precision are reported for continuous-score models; binary baselines have no continuous curve.','small')
    # PAGE 10
    page('6. Results: overall detection')
    rows=[['Method','Acc.','Prec.','Recall','F1','FPR','FNR']]+[[x.model]+[fmt(getattr(x,k)) for k in ['accuracy','precision','recall','f1','fpr','fnr']] for x in allm.itertuples()]
    table(rows,[44*mm]+[(CW-44*mm)/6]*6)
    chart('02_detection','Fig. 2. All-test classification metrics. Scores are medians across three identical-seed runs; the test set is unchanged.',238)
    p('The decision tree has the highest F1 (0.678). Isolation forest has the highest accuracy (0.837), but its recall is 0.501. Logistic regression obtains the highest recall (0.777), accompanied by 299 false positives. The marker rule produces F1 = 0.521 and precision = 0.808. XGBoost achieves precision = 0.921 and the lowest nontrivial false-positive rate (0.013), but detects only 198 of the 515 positives. An always-normal classifier has 71.4% accuracy despite missing every positive event. The result makes clear why accuracy alone is an inadequate criterion.')
    p('These comparisons use the same held-out events but different representations and thresholds. They are descriptive results for generated policy patterns, not a benchmark of real attack detection. The fixed weights and threshold choices affect the observed ranking; a comparison at equal FPR could produce different conclusions.','small')
    # PAGE 11
    page('6. Results: error profiles and confusion counts')
    chart('03_errors','Fig. 3. False positive versus false negative rates. Lower is desirable for both, but operational priorities determine the acceptable trade-off.',230)
    chart('05_confusion','Fig. 4. Confusion-matrix cells for all 1,799 held-out events. The values are actual counts, not estimated percentages.',250)
    p('The marker rule produced 47 false positives and 317 false negatives. The decision tree reduced misses to 126 but increased false positives to 243. XGBoost produced 17 false positives and 317 misses. Isolation forest detected 258 positives with 36 false positives. The selection of an operating point depends on the cost of each type of error, the alert-review capacity and the underlying prevalence. No cost function is assumed here.')
    # PAGE 12
    page('6. Results: category-level generalization')
    chart('04_categories','Fig. 5. Fraction flagged in each category; for normal events this is FPR, while for marked, bulk and novel events it is recall.',245)
    catp=cats.pivot(index='model',columns='category',values='positive_rate').reindex(allm.model)
    table([['Method','Normal FPR','Marked recall','Bulk recall','Novel recall']]+[[s]+[fmt(catp.loc[s,k]) for k in ['normal','marked','bulk','novel']] for s in catp.index],[44*mm]+[(CW-44*mm)/4]*4)
    p('The marker rule is strongest in the marked category (86.9% recall), and it has zero coverage of novel events by construction. Logistic regression flags 127 of 136 novel events (93.4%), but 299 normal events as well. Isolation forest flags 120 novel events (88.2%) with 36 false positives. XGBoost flags only 13 novel events. The bulk category is readily distinguishable by the supervised statistical models in this generator. These are differences in pattern coverage, not proof of real-world unseen-attack detection.')
    # PAGE 13
    page('6. Results: ranking and feature importance')
    chart('06_roc','Fig. 6. ROC curves for continuous-score models; legend values are ROC-AUC.',218)
    chart('07_pr','Fig. 7. Precision–recall curves; legend values are average precision (AP). The dashed line is test positive prevalence.',218)
    p('XGBoost has the highest ROC-AUC (0.878), narrowly ahead of logistic regression (0.875); logistic regression has the highest AP (0.827). The curves show that ranking and thresholded classification are different questions. The binary baselines are excluded rather than assigned invented continuous scores. The curves use the full test population and do not imply that its prevalence matches a production network.')
    # PAGE 14
    page('6. Results: computational resources')
    fit=resources[resources.phase=='fit'].set_index('model');score=resources[resources.phase=='score'].set_index('model')
    table([['Method','Fit s','Score s / batch','Events/s','p95 µs','CPU s / 10','Fit peak MiB']]+[[s, f'{fit.loc[s,"wall_s"]:.3f}' if s in fit.index else 'N/A', f'{score.loc[s,"wall_s"]/10:.5f}', f'{score.loc[s,"throughput_rows_s"]:,.0f}',f'{score.loc[s,"single_p95_us"]:.1f}',f'{score.loc[s,"cpu_s"]:.4f}',f'{fit.loc[s,"rss_peak_mib"]:.1f}' if s in fit.index else 'N/A'] for s in score.index if s!='Always normal'],[37*mm,19*mm,26*mm,25*mm,23*mm,22*mm,CW-152*mm])
    chart('08_training','Fig. 8. Median model fitting time, including fitted preprocessing.',182)
    chart('09_throughput','Fig. 9. Median warm batch scoring throughput; excludes PCAP parsing and feature extraction. Logarithmic axis.',182)
    p('Random forest requires the longest fitting time in this run. The literal marker is cheap to score, while the forest methods perform more work per event. Resource measurements are microbenchmarks of prepared inputs, not network throughput. Fit cost and score cost are separate; the rule has no fitted model.','small')
    # PAGE 15
    page('7. Discussion: latency, resources and interpretation')
    chart('10_latency','Fig. 10. p95 of 100 individual scoring calls per repeat, summarized by the median of three repetitions. Logarithmic axis.',163)
    chart('11_cpu','Fig. 11. Process CPU seconds for ten warmed scoring batches (logarithmic scale).',163)
    chart('12_ram','Fig. 12. Sampled absolute peak process RSS during fitting. Includes interpreter, libraries, data and retained allocations.',163)
    p('The CPU measurement uses process CPU time; the wall-time denominator is monotonic elapsed time. CPU utilization can exceed 100% of one core due to measurement overhead or other process threads. Sampled RSS is not isolated per-model memory because all methods share one interpreter. The latency measurement is scoring-call latency, not packet-to-alert latency. No production engine comparison follows from these charts.','small')
    # PAGE 16
    page('7. Discussion, limitations and future work')
    chart('13_importance','Fig. 13. Random forest permutation importance measured on validation data, as mean F1 decrease. Correlated features can share importance; this is not causal evidence.',150)
    h('7.1 Answers to the research questions')
    p('RQ1: learned classifiers recover some positive fixture patterns missed by the marker but differ substantially in false alerts. RQ2: the unseen category is detectable by some statistical models and missed by the literal rule; the result is specific to the generator. RQ3: compact models can score quickly on prepared arrays, whereas ensembles can have higher costs. A mature IDS engine includes additional work, so a comparative operational cost is not established. RQ4: a credible real-traffic comparison requires trustworthy ground truth, a frozen rule snapshot, consistent representation, equivalent observations and hardware measurements.')
    h('7.2 Limitations and next work')
    p('The synthetic dataset has only one packet per event, no malicious content, no encryption or protocol state, and limited distribution shift. Its categories deliberately reflect statistical structure. There is no independent external validation, no equal-FPR tuning, and no confidence interval for accuracy. Repetitions reuse the same dataset and seed. Public data and Suricata were inaccessible, and mock tests do not validate real engine behavior. Future work should use the official UNSW split for public-flow ML, then a small corrected CICIDS2017 capture for a true paired study. Validate flow/alert joining, exclude identifier leakage, measure feature extraction and alert logging, run separate processes and report throughput under controlled loads. A novel-category result should never be called genuine zero-day detection without suitable external evidence.')
    h('8. Conclusion')
    p('The controlled experiment shows that rules and learned statistical scores have different strengths, and that no single accuracy number describes their utility. The best fixture F1 came from a small decision tree, while the marker rule retained targeted coverage and low scoring cost. These findings justify further paired testing, not an operational superiority claim. The repository makes the measured evidence, its limitations, and the next reproducible experiments explicit.')
    # PAGES 17–19: fixed references sections
    for start,end in [(0,12),(12,24),(24,len(refs))]:
        page('References' if start==0 else 'References (continued)')
        for i in range(start,end):
            key,author,title,year,venue,url,kind,why=refs[i];p(f'[{i+1}] {escape(author)}, “{escape(title)},” {escape(venue)}, {escape(year)}. [Online]. Available: <link href="{escape(url)}" color="#176D74">{escape(url)}</link>.','ref')
        if end==len(refs):p('Reference metadata was checked using publisher, institutional and official documentation records. Documentation pages with no stated publication year are marked n.d. The accompanying annotated bibliography explains relevance and source type.','small')
    def header(canvas,doc):
        canvas.setTitle('Beyond Signatures — Controlled method study');canvas.setAuthor('Independent research report');canvas.setSubject('Reproducible controlled network IDS method study; public benchmark pending')
        if doc.page>1:
            canvas.setStrokeColor(TEAL);canvas.setLineWidth(.7);canvas.line(M,H-15*mm,W-M,H-15*mm);canvas.setFont('Helvetica',8);canvas.setFillColor(GRAY);canvas.drawString(M,H-12*mm,'BEYOND SIGNATURES  /  CONTROLLED METHOD STUDY')
        canvas.setStrokeColor(colors.HexColor('#D4E0E3'));canvas.line(M,15*mm,W-M,15*mm);canvas.setFont('Helvetica',8);canvas.setFillColor(GRAY);canvas.drawString(M,10*mm,'Independent research report  •  v0.1.0');canvas.drawRightString(W-M,10*mm,f'{doc.page}')
    doc=SimpleDocTemplate(str(ROOT/'paper/research_paper.pdf'),pagesize=A4,leftMargin=M,rightMargin=M,topMargin=23*mm,bottomMargin=21*mm,title='Beyond Signatures')
    doc.build(story,onFirstPage=header,onLaterPages=header)
if __name__=='__main__':make()
