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
yaml
vitaldb
pandas
numpy
matplotlib.pyplot
scipy.interpolate
plotly.express
Dash
ipywidgets
plotly.graph_objs
from scipy.signal import medfilt
