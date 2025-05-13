# ⚕️ Biomedical Signal Processing with ECG & PLETH Data
## Overview
This project focuses on preprocessing biomedical time-series signals—specifically ECG-II and PLETH signals—extracted from a 
```.vital``` file format. The ECG-II signal reflects the electrical activity of the heart, commonly used to monitor heart rhythms and detect abnormalities. The PLETH signal, on the other hand, represents blood volume changes in peripheral circulation and is widely used in pulse oximetry.

The project consists of four main steps:

Missing Data Simulation and Reconstruction: Introduced missing values in the signals and applied interpolation methods such as PCHIP to reconstruct them.
Outlier Detection and Correction: Identified and corrected abnormal values to enhance the quality of the signals.
Signal Smoothing: Applied median filtering to reduce noise while preserving essential waveform features.
Visualization: Plotted both raw and processed signals using static and interactive charts for better analysis and interpretation.
This workflow provides a foundation for building robust signal processing pipelines in biomedical applications, especially where clean and reliable data are crucial for accurate monitoring and diagnosis.

## Libraries and modules used
- yaml: Parses external config files in YAML format.
- vitaldb: Loads and handles .vital biomedical signal files.
- pandas: Manages and processes tabular data.
- numpy: Performs numerical operations on arrays.
- matplotlib.pyplot: Plots static signal visualizations.
- scipy.interpolate: Interpolates missing signal values.
- plotly.express: Creates quick, interactive plots.
- Dash: Builds interactive web dashboards.
- ipywidgets: Adds interactive controls to notebooks.
- plotly.graph_objs: Enables detailed, custom plots.
- medfilt (from scipy.signal): Applies median filter to smooth signals.

## Installation
```bash
git clone https://github.com/aliakhlaghiii/Programming-III.git
```

## Setup virtual environment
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
## Install dependencies
```bash
pip install yaml vitaldb pandas numpy matplotlib.pyplot scipy.interpolate plotly.express Dash ipywidgets plotly.graph_objs scipy.signal
```
## Files and modules
### logbook
- config.yaml: Configuration file with data path
- logbook.ipynb: A notebook with inspections and analysis 
### scripts
- scripts/parser.py: Load, clean and reformat the data
- scripts/analysis.py: Functions and methods to analyse the data
### results
plots.pdf: Generated plots
### REPORT.md
Small report with research question, method explanation and results

## Reference
- https://www.nature.com/articles/s41597-022-01411-5/tables/3
- https://physionet.org/content/vitaldb/1.0.0
- https://vitaldb.net/dataset/#h.y1yyuwuwpa9c
- http://chatgpt.com
- https://fileinfo.com/extension/vital
  
## Contact
- **Author:** Ali Akhlaghi
- **Email:** a.akhlaghi@st.hanze.nl
