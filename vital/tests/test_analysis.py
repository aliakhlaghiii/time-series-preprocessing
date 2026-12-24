'''Tests on a synthetic ECG, so they run without the VitalDB recording.'''
import numpy as np
import pytest

import analysis
from parser import SAMPLING_RATE

BEAT_TIMES = np.arange(0.5, 60, 0.8)


@pytest.fixture
def ecg():
    '''60 s of heartbeats at 75 bpm: a narrow R wave of 1 mV and a wide T wave of 0.4 mV.'''
    time = np.arange(60 * SAMPLING_RATE) / SAMPLING_RATE
    signal = np.random.default_rng(1).normal(0, 0.005, len(time))
    for beat in BEAT_TIMES:
        signal += 1.0 * np.exp(-0.5 * ((time - beat) / 0.010) ** 2)
        signal += 0.4 * np.exp(-0.5 * ((time - beat - 0.3) / 0.040) ** 2)
    return signal


def test_r_peaks_are_found_and_t_waves_are_not(ecg):
    peaks = analysis.find_r_peaks(ecg)
    assert len(peaks) == len(BEAT_TIMES)
    assert np.allclose(peaks / SAMPLING_RATE, BEAT_TIMES, atol=0.01)


def test_outlier_step_keeps_r_peaks_and_removes_artifacts(ecg):
    ecg[[1000, 5000]] = -5.0
    ecg[9000] = 5.0
    removed = np.where(np.isnan(analysis.replace_outliers_with_nan(ecg)))[0]
    assert removed.tolist() == [1000, 5000, 9000]


def test_cleaning_keeps_r_peak_height(ecg):
    peaks = analysis.find_r_peaks(ecg)
    kernel_size = analysis.KERNEL_SIZE[analysis.ECG]
    kept = analysis.r_peak_height_kept(ecg, analysis.clean_signal(ecg, kernel_size), peaks)
    assert kept.min() > 0.95


def test_first_version_cut_the_r_peaks(ecg):
    peaks = analysis.find_r_peaks(ecg)
    kept = analysis.r_peak_height_kept(ecg, analysis.first_version(ecg), peaks)
    assert np.median(kept) < 0.9


def test_only_short_inner_gaps_are_filled(ecg):
    ecg[:100] = np.nan
    ecg[1000:1010] = np.nan
    ecg[2000:2100] = np.nan
    ecg[-5:] = np.nan
    filled = analysis.interpolate_signal(ecg, max_gap=25)
    assert np.isnan(filled[:100]).all()
    assert not np.isnan(filled[1000:1010]).any()
    assert np.isnan(filled[2000:2100]).all()
    assert np.isnan(filled[-5:]).all()


@pytest.mark.parametrize('gap_length', [1, 10])
def test_introduce_nan_removes_the_requested_share(ecg, gap_length):
    with_nan = analysis.introduce_nan(ecg, percentage=10, gap_length=gap_length)
    assert np.isnan(with_nan).mean() == pytest.approx(0.10, abs=0.001)
    assert not np.isnan(ecg).any()


def test_smoothing_does_not_spread_gaps(ecg):
    ecg[1000:1100] = np.nan
    smoothed = analysis.smooth_signal(ecg, 3)
    assert np.array_equal(np.isnan(smoothed), np.isnan(ecg))


def test_even_kernel_size_is_rejected(ecg):
    with pytest.raises(ValueError):
        analysis.smooth_signal(ecg, 4)
