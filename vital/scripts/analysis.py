import parser
import yaml
import numpy as np
from scipy.interpolate import PchipInterpolator, interp1d
import pandas as pd

# separate each signal
ecg_signal = parser.df['SNUADC/ECG_II'].values
pleth_signal = parser.df['SNUADC/PLETH'].values

def introduce_nan(signal, percentage=10):
    '''Create a function to introduce missing values randomly.
    To test and improve algorithms for cleaning, imputing, or analyzing .'''
    signal_copy = np.copy(signal)
    n_samples = len(signal)
    n_missing = int(n_samples * (percentage / 100))
    missing_indices = np.random.choice(n_samples, n_missing, replace=False)
    signal_copy[missing_indices] = np.nan
    return signal_copy

# Introduce 10% missing values in both signals
ecg_signal_nan = introduce_nan(ecg_signal, percentage=10)
pleth_signal_nan = introduce_nan(pleth_signal, percentage=10)

# Interpolate the ECG signal using PCHIP
time = np.arange(len(ecg_signal_nan))
valid_ecg_indices = np.where(~np.isnan(ecg_signal_nan))[0]
ecg_interp_func = PchipInterpolator(time[valid_ecg_indices], ecg_signal_nan[valid_ecg_indices])
ecg_interpolated = ecg_interp_func(time)

# Interpolate the PLETH signal using PCHIP
valid_pleth_indices = np.where(~np.isnan(pleth_signal_nan))[0]
pleth_interp_func = PchipInterpolator(time[valid_pleth_indices], pleth_signal_nan[valid_pleth_indices])
pleth_interpolated = pleth_interp_func(time)

# Create DataFrames for original, NaN-introduced, and interpolated signals
ecg_df = pd.DataFrame({
    'Original': ecg_signal,
    'With_NaN': ecg_signal_nan,
    'Interpolated': ecg_interpolated
})

pleth_df = pd.DataFrame({
    'Original': pleth_signal,
    'With_NaN': pleth_signal_nan,
    'Interpolated': pleth_interpolated
})

# to find outliers
def outlier_plot(signal_name):
    signal = df_selected[signal_name]

    # Calculate IQR for outlier detection
    Q1 = signal.quantile(0.25)
    Q3 = signal.quantile(0.75)
    IQR = Q3 - Q1

    # Identify outliers
    outliers = (signal < (Q1 - 1.5 * IQR)) | (signal > (Q3 + 1.5 * IQR))



# outliers interpolation and smoothing
# Outlier detection and replacement with NaN
def replace_outliers_with_nan(signal, threshold=3):
    mean = np.nanmean(signal)
    std = np.nanstd(signal)
    outlier_indices = np.where(np.abs((signal - mean) / std) > threshold)[0]
    signal_copy = np.copy(signal)
    signal_copy[outlier_indices] = np.nan
    return signal_copy

# Apply outlier replacement
ecg_signal_no_outliers = replace_outliers_with_nan(ecg_signal)
pleth_signal_no_outliers = replace_outliers_with_nan(pleth_signal)

# Interpolation function
def interpolate_signal(signal):
    time = np.arange(len(signal))
    valid_indices = np.where(~np.isnan(signal))[0]
    if len(valid_indices) > 0:
        interp_func = PchipInterpolator(time[valid_indices], signal[valid_indices])
        interpolated_signal = interp_func(time)
    else:
        interpolated_signal = np.full(len(signal), np.nan)  # All values are NaN
    return interpolated_signal

# Apply interpolation
ecg_interpolated = interpolate_signal(ecg_signal_no_outliers)
pleth_interpolated = interpolate_signal(pleth_signal_no_outliers)

# Smoothing function
def smooth_signal(signal, kernel_size=11):
    smoothed_signal = medfilt(signal, kernel_size)
    return smoothed_signal

# Apply smoothing
ecg_smoothed = smooth_signal(ecg_interpolated)
pleth_smoothed = smooth_signal(pleth_interpolated)
