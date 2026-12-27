# Installation on Kali Linux (recommended)

Use an isolated VMware Kali VM for consistent comparisons. Your 2 vCPUs, 5 GB RAM and 100 GB virtual disk are suitable for the fixture and limited CSV workflow. Keep Windows and the VM idle during measurements. Do not install everything globally with pip or use system Python as root. Open a terminal **inside the extracted repository**; use a normal user.

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git suricata time
python3 --version
suricata -V
git --version
/usr/bin/time --version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
python -c "import numpy,pandas,sklearn,xgboost,psutil,matplotlib,reportlab; print('Imports OK')"
```

The requirements record exact versions used in the Linux execution container (Python 3.13). Use Python 3.11–3.13 if the installed wheel versions support it; if Kali's current Python is incompatible, use a supported interpreter rather than modifying system packages. Python 3.13 is the closest reproduction. If pip fails, keep the log and do not silently change versions. Suricata is needed only for the local engine step, not Python tests.

| Tool | Purpose / official source |
|---|---|
| Python + venv + pip | Run isolated scripts; https://www.python.org/ |
| Git | Version control and upload; https://git-scm.com/ |
| Suricata | Offline signature engine; https://suricata.io/ |
| GNU time | Wall/CPU/RSS of entire offline engine run; https://www.gnu.org/software/time/ |
| NumPy, pandas | Numeric features and CSV processing; https://numpy.org/ ; https://pandas.pydata.org/ |
| scikit-learn | Baselines, preprocessing, metrics; https://scikit-learn.org/ |
| XGBoost | Boosted trees; https://xgboost.readthedocs.io/ |
| psutil | Process RSS and environment; https://psutil.readthedocs.io/ |
| Matplotlib | Measured plots; https://matplotlib.org/ |
| ReportLab | Rebuild paper PDF; https://www.reportlab.com/ |

## Optional Windows-only ML workflow
Install Python 3.13 from https://www.python.org/downloads/windows/ and Git from https://git-scm.com/download/win. In PowerShell from the project root:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m src.train_models --out experiments/results/local_fixture
.\.venv\Scripts\python.exe -m src.visualization --results experiments/results/local_fixture --output figures/local_fixture
```

Use Kali for Suricata. Windows results are not interchangeable with Kali results. For CSE-CIC-IDS2018 only, the AWS CLI official install guide is https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html ; verify `aws --version` and list the public bucket before selecting a single object. It is not required for the included experiment.
