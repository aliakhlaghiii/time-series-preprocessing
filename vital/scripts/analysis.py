'''Clean ECG-II and PLETH signals and measure what the cleaning does to them.

Run `python analysis.py` to print the results and write the plots to results/.
'''
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import median_filter
from scipy.signal import find_peaks

from parser import ECG, MONITOR_HR, PLETH, SAMPLING_RATE, load_signals

RESULTS_DIR = Path(__file__).parents[1] / 'results'

# Median filter length per signal, in samples (2 ms each). An R peak is only a few samples
# wide at the top, so the ECG needs a much shorter filter than the slow PLETH wave.
KERNEL_SIZE = {ECG: 3, PLETH: 11}

# Longest gap that is filled in, in samples (25 samples = 50 ms).
MAX_GAP = 25


def _runs(mask):
    '''Start and end (exclusive) index of every run of True values.'''
    edges = np.diff(np.concatenate(([0], np.asarray(mask, dtype=int), [0])))
    return np.where(edges == 1)[0], np.where(edges == -1)[0]


# --- Missing data ---
def introduce_nan(signal, percentage=10, gap_length=1, seed=0):
    '''Remove about `percentage` % of the samples in random gaps of `gap_length` samples,
    to test how well the interpolation restores them. Gaps may touch each other.'''
    signal_copy = np.array(signal, dtype=float)
    n_gaps = int(len(signal_copy) * percentage / 100 / gap_length)
    rng = np.random.default_rng(seed)
    starts = rng.choice(len(signal_copy) // gap_length, n_gaps, replace=False) * gap_length
    for offset in range(gap_length):
        signal_copy[starts + offset] = np.nan
    return signal_copy


def interpolate_signal(signal, max_gap=MAX_GAP):
    '''Fill gaps of at most `max_gap` samples with PCHIP interpolation.
    Longer gaps, and gaps at the start or end, stay NaN: there is no way to know
    what the signal did there. Use max_gap=None to fill every gap between two samples.'''
    signal = np.asarray(signal, dtype=float)
    missing = np.isnan(signal)
    if not missing.any() or (~missing).sum() < 2:
        return signal.copy()

    time = np.arange(len(signal))
    interp_func = PchipInterpolator(time[~missing], signal[~missing], extrapolate=False)
    interpolated = signal.copy()
    interpolated[missing] = interp_func(time[missing])

    if max_gap is not None:
        for start, end in zip(*_runs(missing)):
            if end - start > max_gap:
                interpolated[start:end] = np.nan
    return interpolated


# --- Outliers ---
def outlier_limits(signal, margin=1.0, window=2 * SAMPLING_RATE):
    '''Amplitude limits based on the heartbeats themselves.

    Every 2-second window contains at least one beat at 30 bpm or more, so its minimum and
    maximum describe the height of a beat. The median over all windows gives a typical beat
    that a few artifacts cannot change. Values more than `margin` beat heights outside it
    are outliers.

    A z-score or IQR limit does not work on an ECG: the signal is near the baseline most of
    the time, so the R peaks are statistically rare and get marked as outliers.'''
    signal = np.asarray(signal, dtype=float)
    n_windows = len(signal) // window
    windows = signal[:n_windows * window].reshape(n_windows, window)
    windows = windows[~np.isnan(windows).any(axis=1)]
    if len(windows) == 0:
        raise ValueError(f'need at least one window of {window} samples without missing values')
    low = np.median(windows.min(axis=1))
    high = np.median(windows.max(axis=1))
    height = high - low
    return low - margin * height, high + margin * height


def replace_outliers_with_nan(signal, margin=1.0):
    '''Replace values outside `outlier_limits` with NaN.'''
    low, high = outlier_limits(signal, margin)
    signal_copy = np.array(signal, dtype=float)
    signal_copy[(signal_copy < low) | (signal_copy > high)] = np.nan
    return signal_copy


# --- Smoothing ---
def smooth_signal(signal, kernel_size):
    '''Median filter. Every part between two gaps is filtered on its own.'''
    if kernel_size % 2 == 0:
        raise ValueError('kernel_size must be odd')
    smoothed = np.array(signal, dtype=float)
    for start, end in zip(*_runs(~np.isnan(smoothed))):
        smoothed[start:end] = median_filter(smoothed[start:end], size=kernel_size, mode='nearest')
    return smoothed


def clean_signal(signal, kernel_size):
    '''Full pipeline: remove outliers, fill short gaps, smooth.'''
    return smooth_signal(interpolate_signal(replace_outliers_with_nan(signal)), kernel_size)


# --- Checks ---
def find_r_peaks(ecg):
    '''Indices of the R peaks: tall peaks that are narrow (at most 70 ms at half height),
    which separates them from the wider T waves.'''
    ecg = replace_outliers_with_nan(ecg)
    low, high = outlier_limits(ecg, margin=0)
    peaks, _ = find_peaks(
        np.where(np.isnan(ecg), low, ecg),
        prominence=0.5 * (high - low),
        width=(None, 0.07 * SAMPLING_RATE),
        distance=int(0.3 * SAMPLING_RATE),
    )
    return peaks


def r_peak_height_kept(original, processed, peaks):
    '''Height of each R peak after processing divided by its height before,
    both measured from the median of the original signal.'''
    baseline = np.nanmedian(original)
    # The highest point may move a few samples, so search 20 ms on both sides.
    around = np.arange(-10, 11)
    peaks = peaks[(peaks >= 10) & (peaks < len(original) - 10)]
    after = np.max(processed[peaks[:, None] + around], axis=1)
    return (after - baseline) / (original[peaks] - baseline)


def reconstruction_error(signal, gap_length, method='pchip', seed=0):
    '''Hide 10% of the samples, fill them in and compare with the true values.
    The error is measured on the hidden samples only.'''
    with_nan = introduce_nan(signal, gap_length=gap_length, seed=seed)
    if method == 'pchip':
        restored = interpolate_signal(with_nan, max_gap=None)
    else:
        restored = pd.Series(with_nan).interpolate('linear', limit_area='inside').to_numpy()
    error = (restored - signal)[np.isnan(with_nan)]
    return {'MAE': np.nanmean(np.abs(error)), 'RMSE': np.sqrt(np.nanmean(error ** 2))}


def longest_valid_part(signal):
    '''The longest stretch without missing values.'''
    starts, ends = _runs(~np.isnan(signal))
    longest = np.argmax(ends - starts)
    return signal[starts[longest]:ends[longest]]


def compare_heart_rate(peaks, monitor_hr, window=60 * SAMPLING_RATE):
    '''Heart rate per minute from the R peaks next to the bedside monitor.'''
    rows = []
    for start in range(0, len(monitor_hr) - window + 1, window):
        in_window = peaks[(peaks >= start) & (peaks < start + window)]
        reference = monitor_hr[start:start + window]
        if len(in_window) < 20 or np.isnan(reference).all():
            continue
        rows.append({
            'minute': start // window,
            'from_r_peaks': 60 * SAMPLING_RATE / np.median(np.diff(in_window)),
            'monitor': np.nanmedian(reference),
        })
    return pd.DataFrame(rows)


# The first version of this project, kept only to show what went wrong.
def first_version(signal, threshold=3, kernel_size=11):
    '''z-score outlier removal, PCHIP and an 11-sample median filter for both signals.'''
    z_scores = (signal - np.nanmean(signal)) / np.nanstd(signal)
    without_outliers = np.where(np.abs(z_scores) > threshold, np.nan, signal)
    return smooth_signal(interpolate_signal(without_outliers, max_gap=None), kernel_size)


def print_results(df, cleaned):
    ecg = df[ECG].to_numpy()
    for name in (ECG, PLETH):
        signal = df[name].to_numpy()
        low, high = outlier_limits(signal)
        removed = np.sum((signal < low) | (signal > high))
        print(f'{name}: limits {low:.2f} to {high:.2f}, '
              f'{removed} of {len(signal)} samples removed ({100 * removed / len(signal):.3f}%)')

    peaks = find_r_peaks(ecg)
    heart_rate = compare_heart_rate(peaks, df[MONITOR_HR].to_numpy())
    difference = (heart_rate['from_r_peaks'] - heart_rate['monitor']).abs()
    print(f'\n{len(peaks)} R peaks found. Heart rate per minute differs from the monitor by '
          f'{difference.median():.1f} bpm (median) and {difference.max():.1f} bpm (max) '
          f'over {len(heart_rate)} minutes')

    z_scores = np.abs(ecg - np.nanmean(ecg)) / np.nanstd(ecg)
    print(f'R peaks that a z-score limit of 3 removes: {100 * np.mean(z_scores[peaks] > 3):.1f}%')
    kept = pd.DataFrame({
        'first version': r_peak_height_kept(ecg, first_version(ecg), peaks),
        'this version': r_peak_height_kept(ecg, cleaned[ECG].to_numpy(), peaks),
    })
    print('\nR peak height kept after cleaning (1 = unchanged)')
    print(kept.quantile([0.05, 0.5, 0.95]).round(3).to_string())

    filled = interpolate_signal(replace_outliers_with_nan(ecg))
    print('\nMedian R peak height kept per median filter length, new outlier step')
    for kernel_size in (3, 5, 7, 9, 11):
        height = r_peak_height_kept(ecg, smooth_signal(filled, kernel_size), peaks)
        print(f'  {kernel_size:2d} samples: {np.nanmedian(height):.3f}')

    print('\nReconstruction of 10% hidden samples, error on the hidden samples')
    rows = []
    for name in (ECG, PLETH):
        # Stop at 6000 s: after that the sensors are taken off.
        signal = interpolate_signal(replace_outliers_with_nan(df[name].to_numpy()))
        signal = longest_valid_part(signal[:6000 * SAMPLING_RATE])
        for gap_length in (1, 10, 25, 50, 100):
            for method in ('pchip', 'linear'):
                rows.append({
                    'signal': name,
                    'gap (ms)': gap_length * 1000 // SAMPLING_RATE,
                    'method': method,
                    **reconstruction_error(signal, gap_length, method),
                })
    print(pd.DataFrame(rows).round(4).to_string(index=False))


# --- Plots ---
GREY, BLUE, RED = '#8a8984', '#257de0', '#ec4647'


def _style(ax, title, ylabel):
    ax.set_title(title, loc='left', fontsize=11)
    ax.set_xlabel('Time (s)')
    ax.set_ylabel(ylabel)
    ax.grid(True, color='#e5e4e0', linewidth=0.6)
    ax.spines[['top', 'right']].set_visible(False)


def plot_outliers(df, name):
    '''Full recording with the removed samples in red.'''
    import matplotlib.pyplot as plt

    signal = df[name]
    removed = np.isnan(replace_outliers_with_nan(signal)) & signal.notna()
    fig, ax = plt.subplots(figsize=(12, 4), layout='constrained')
    ax.plot(signal.index, signal, color=BLUE, linewidth=0.5, label='Signal', rasterized=True)
    ax.scatter(signal.index[removed], signal[removed], color=RED, s=10, zorder=3,
               label='Removed as outlier', rasterized=True)
    for limit in outlier_limits(signal):
        ax.axhline(limit, color='#52514e', linewidth=0.8, linestyle='--')
    _style(ax, f'{name}: full recording, dashed lines are the outlier limits', _unit(name))
    ax.legend(loc='upper left', bbox_to_anchor=(0, -0.12), ncols=2, frameon=False)
    return fig


def plot_before_after(df, cleaned, name, start, seconds=4):
    '''Short window of the original and the processed signal.'''
    import matplotlib.pyplot as plt

    window = slice(int(start * SAMPLING_RATE), int((start + seconds) * SAMPLING_RATE))
    fig, ax = plt.subplots(figsize=(12, 4), layout='constrained')
    ax.plot(df.index[window], df[name].iloc[window], color=GREY, linewidth=3, label='Original')
    ax.plot(df.index[window], cleaned[name].iloc[window], color=BLUE, linewidth=1.4,
            label='Processed')
    _style(ax, f'{name}: after cleaning', _unit(name))
    ax.legend(loc='upper left', bbox_to_anchor=(0, -0.12), ncols=2, frameon=False)
    return fig


def plot_reconstruction(df, name, start, seconds=1, gap_length=10):
    '''Hidden samples and the PCHIP reconstruction in a short window.'''
    import matplotlib.pyplot as plt

    window = slice(int(start * SAMPLING_RATE), int((start + seconds) * SAMPLING_RATE))
    signal = df[name].to_numpy()[window]
    time = df.index[window]
    with_nan = introduce_nan(signal, gap_length=gap_length)
    hidden = np.isnan(with_nan)
    fig, ax = plt.subplots(figsize=(12, 4), layout='constrained')
    ax.plot(time, interpolate_signal(with_nan), color=BLUE, linewidth=1.4,
            label='PCHIP reconstruction')
    ax.plot(time[hidden], signal[hidden], 'o', color=RED, markersize=4, label='Hidden samples')
    _style(ax, f'{name}: 10% of the samples hidden in {gap_length * 1000 // SAMPLING_RATE} ms gaps',
           _unit(name))
    ax.legend(loc='upper left', bbox_to_anchor=(0, -0.12), ncols=2, frameon=False)
    return fig


def plot_r_peaks(df, cleaned, start=1500, seconds=4):
    '''The same ECG window cleaned by the first version and by this version.'''
    import matplotlib.pyplot as plt

    window = slice(int(start * SAMPLING_RATE), int((start + seconds) * SAMPLING_RATE))
    versions = {
        'First version: R peaks cut off': first_version(df[ECG].to_numpy()),
        'This version: R peaks kept': cleaned[ECG].to_numpy(),
    }
    fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharex=True, sharey=True, layout='constrained')
    for ax, (title, processed) in zip(axes, versions.items()):
        ax.plot(df.index[window], df[ECG].iloc[window], color=GREY, linewidth=3, label='Original')
        ax.plot(df.index[window], processed[window], color=BLUE, linewidth=1.4, label='Processed')
        _style(ax, title, _unit(ECG))
    axes[0].set_xlabel('')
    axes[1].legend(loc='upper left', bbox_to_anchor=(0, -0.15), ncols=2, frameon=False)
    return fig


def _unit(name):
    return 'Amplitude (mV)' if name == ECG else 'Amplitude (no unit)'


def save_plots(df, cleaned, folder=RESULTS_DIR):
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages

    r_peaks = plot_r_peaks(df, cleaned)
    r_peaks.savefig(folder / 'ecg_r_peaks.png', dpi=120)
    figures = [
        plot_outliers(df, ECG),
        plot_outliers(df, PLETH),
        plot_reconstruction(df, ECG, start=1500),
        plot_reconstruction(df, PLETH, start=1500),
        r_peaks,
        plot_before_after(df, cleaned, PLETH, start=1500),
    ]
    with PdfPages(folder / 'plots.pdf') as pdf:
        for fig in figures:
            pdf.savefig(fig, dpi=150)
            plt.close(fig)


def clean_all(df):
    '''Clean both signals.'''
    return pd.DataFrame(
        {name: clean_signal(df[name].to_numpy(), KERNEL_SIZE[name]) for name in (ECG, PLETH)},
        index=df.index,
    )


if __name__ == '__main__':
    signals = load_signals()
    cleaned_signals = clean_all(signals)
    print_results(signals, cleaned_signals)
    save_plots(signals, cleaned_signals)
    print(f'\nPlots written to {RESULTS_DIR}')
