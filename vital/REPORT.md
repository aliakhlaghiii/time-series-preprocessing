# Report: Processing and Visualization of ECG and PLETH Signals 

## Objective 

The objective of this project was to preprocess and visualize biomedical waveform signals specifically ECG (Electrocardiogram) 
and PLETH (Plethysmography)—by handling missing data, detecting and replacing outliers, and applying signal smoothing techniques. 
A dynamic dashboard was also developed for interactive exploration of the signals. 

## Data Acquisition 

The waveform data was obtained from a VitalDB .vital file, accessed via a YAML-configured path. The data was sampled at a 
high frequency (500 Hz), and relevant signal tracks were extracted and converted to a pandas DataFrame. 

## Methodology 

NaN Introduction and Visualization 
To simulate missing data, 10% of values in both ECG and PLETH signals were randomly replaced with NaNs. The signals were visualized 
to demonstrate the effect of missing data. 
 
Interpolation 
Missing values were interpolated using the Piecewise Cubic Hermite Interpolating Polynomial (PCHIP)method, which preserved 
the monotonicity and shape of the original signals. 
 
Outlier Detection and Replacement 
Outliers were identified using both IQR (Interquartile Range) and Z-score-based thresholds. 
Detected outliers were replaced with NaN, and interpolation was re-applied to reconstruct the signals. 
 
Smoothing 
Median filtering (medfilt) was used to smooth the interpolated signals and reduce noise, resulting in cleaner visualizations
suitable for further analysis or monitoring. 

Visualization 
The original, NaN-affected, interpolated, and smoothed versions of the signals were visualized for both full signals and short windows. 
Outliers were also plotted and highlighted for a clear understanding of their distribution. 
 
Interactive Dashboard 
A Dash app was created, allowing users to adjust the window size dynamically and view the original vs. processed 
signals interactively. Plotly was used for enhanced visualization. 
 
## Results 

The preprocessing pipeline effectively restored missing segments in the ECG and PLETH signals. 
Outlier removal followed by interpolation significantly improved signal quality. 
Smoothing further enhanced clarity by reducing high-frequency noise. 
The Dash dashboard enabled real-time, adjustable viewing of both signals for deeper insight. 
 
## Conclusion 

This project demonstrated a complete preprocessing and visualization pipeline for biomedical signals, combining practical 
techniques such as NaN handling, outlier detection, interpolation, and filtering. The approach provides a strong foundation 
for future work in physiological signal monitoring, real-time analytics, or health diagnostics. 
