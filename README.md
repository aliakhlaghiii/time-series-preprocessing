# ⚕️ Biomedical Signal Processing with ECG & PLETH Data

## Overview
This project cleans two physiological signals from one surgery recording in the open [VitalDB](https://vitaldb.net) dataset (case 0340, sampled at 500 Hz):

- **ECG-II**: the electrical activity of the heart.
- **PLETH**: the optical pulse signal of a pulse oximeter, which follows blood volume changes in the finger.

The steps are:

1. **Outlier removal**: values far outside the height of a normal heartbeat are marked as missing.
2. **Reconstruction**: gaps of at most 50 ms are filled with PCHIP interpolation. This is tested by hiding 10% of the samples and comparing the result with the true values.
3. **Smoothing**: a median filter, 3 samples for the ECG and 11 for PLETH.
4. **Visualization**: static plots and an interactive Dash viewer.

## Results

![ECG before and after cleaning, first version and this version](vital/results/ecg_r_peaks.png)

The first version of this project used a z-score limit for outliers. That limit marked 98% of the ECG's R peaks as outliers and left them at 69% of their height. The R peak is the main feature of an ECG, so the outlier step and the filter length were redesigned.

| | First version | This version |
| --- | --- | --- |
| Median R peak height kept | 68.6% | 99.1% |

The 6784 R peaks used for this check give a heart rate within 5 bpm of the bedside monitor in 103 of 104 minutes. The method, the reconstruction errors and the limits are in the [report](vital/REPORT.md).

## Installation
```bash
git clone https://github.com/aliakhlaghiii/time-series-preprocessing.git
cd time-series-preprocessing
```

### Virtual environment
#### Windows
```bash
python -m venv venv
venv\Scripts\activate
```

#### Mac/Linux
```bash
python3 -m venv venv
source venv/bin/activate
```

### Dependencies
```bash
pip install -r requirements.txt
```

### Get the data
Download the recording (4.5 MB) from the PhysioNet copy of VitalDB:

```bash
mkdir vital/data
curl -o vital/data/0340.vital https://physionet-open.s3.amazonaws.com/vitaldb/1.0.0/vital_files/0340.vital
```

To use another location, change `path` in `vital/scripts/config.yaml` and `vital/logbook/config.yaml`.

## Usage
```bash
cd vital/scripts
python analysis.py     # print the results and write the plots
python dashboard.py    # interactive viewer on http://127.0.0.1:8050
```

The tests use a synthetic ECG and do not need the recording:

```bash
pytest vital/tests
```

## Files
- `vital/scripts/parser.py`: loads the signals from the `.vital` file
- `vital/scripts/analysis.py`: cleaning functions, checks and plots
- `vital/scripts/dashboard.py`: Dash viewer
- `vital/logbook/logbook.ipynb`: the analysis step by step
- `vital/tests/`: tests for the cleaning functions
- `vital/results/`: generated plots
- `vital/REPORT.md`: method, results and limits

## Reference
- Lee, H.-C. et al. VitalDB, a high-fidelity multi-parameter vital signs database in surgical patients. *Scientific Data* 9, 279 (2022). https://www.nature.com/articles/s41597-022-01411-5
- VitalDB on PhysioNet, version 1.0.0 (CC BY 4.0): https://physionet.org/content/vitaldb/1.0.0
- https://vitaldb.net/dataset/#h.y1yyuwuwpa9c
- http://chatgpt.com
- https://fileinfo.com/extension/vital

## Contact
- **Author:** Ali Akhlaghi
- **Email:** a.akhlaghi@st.hanze.nl
