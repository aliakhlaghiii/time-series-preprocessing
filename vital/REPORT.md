# Report: Processing and Visualization of ECG and PLETH Signals

## Objective

Clean an ECG (electrocardiogram) and a PLETH (plethysmography) signal by handling missing data, removing outliers and smoothing, without changing the shape of the heartbeat. A Dash viewer shows the original and cleaned signals next to each other.

## Data

One recording from VitalDB (case 0340), 6799 seconds at 500 Hz, with 3,399,507 samples per signal. Both signals miss 967 samples: 961 near the start and 6 later on. After about 6000 seconds the sensors are moved and then taken off.

## Method

**Outliers.** The signal is split into 2-second windows. The median of the window minima and maxima gives a typical beat. Values more than one full beat height below or above it are removed. The limits are -1.34 to 2.21 mV for the ECG and -7.1 to 91.3 for PLETH.

**Interpolation.** Gaps of at most 50 ms are filled with PCHIP (Piecewise Cubic Hermite Interpolating Polynomial). Longer gaps and gaps at the start or end stay missing.

**Smoothing.** A median filter of 3 samples (6 ms) for the ECG and 11 samples (22 ms) for PLETH.

**Checks.** R peaks are found as tall peaks of at most 70 ms wide. The heart rate they give is compared with the bedside monitor track in the same file. The height of each R peak is measured before and after cleaning. For the reconstruction test, 10% of the samples are hidden and the error is measured on those samples only, for the part before 6000 seconds.

## Results

### Outliers

2074 ECG samples (0.061%) and 41 PLETH samples (0.001%) were removed. Most of them are from the end of the recording, when the ECG leads were taken off.

### R peaks

6784 R peaks were found. The heart rate per minute has a median difference of 0.6 bpm from the monitor and is within 5 bpm in 103 of 104 minutes. In the remaining minute the heart rate rises from about 50 to 90 bpm.

The first version of this project removed values more than 3 standard deviations from the mean and used 11 samples for both filters. An ECG is close to the baseline most of the time, so that limit marked 98.1% of the R peaks as outliers.

| R peak height kept | First version | This version |
| --- | --- | --- |
| Median | 68.6% | 99.1% |
| 5th percentile | 60.6% | 97.9% |

The filter length matters as well. With the new outlier step, the median height kept is:

| Filter length (samples) | 3 | 5 | 7 | 9 | 11 |
| --- | --- | --- | --- | --- | --- |
| R peak height kept | 99.1% | 97.4% | 95.4% | 92.4% | 88.8% |

### Reconstruction

Mean absolute error on the hidden samples:

| Gap length | ECG, PCHIP (mV) | ECG, linear (mV) | PLETH, PCHIP | PLETH, linear |
| --- | --- | --- | --- | --- |
| 2 ms | 0.0050 | 0.0051 | 0.187 | 0.180 |
| 20 ms | 0.0159 | 0.0198 | 0.318 | 0.254 |
| 50 ms | 0.0434 | 0.0506 | 0.542 | 0.493 |
| 100 ms | 0.0773 | 0.0858 | 1.153 | 1.315 |
| 200 ms | 0.1197 | 0.1268 | 2.946 | 3.352 |

For the ECG, PCHIP has a lower error than linear interpolation at every gap length. For PLETH, linear interpolation has the lower error up to 50 ms and PCHIP from 100 ms. The error grows quickly with the gap length, which is why longer gaps are not filled. RMSE values are in the logbook.

## Limits

- This is one recording of one patient. The settings are not tested on other people, arrhythmias or other devices.
- Noise that stays within the amplitude limits is not removed, for example the disturbance around 545 seconds.
- The signal after the leads are taken off is not marked as unusable.
- R peaks were not checked against beats marked by an expert, only against the heart rate of the monitor.

## Conclusion

A general outlier rule can remove the most important part of a physiological signal. Limits based on the heartbeat itself and a filter length chosen per signal remove the sensor dropouts and keep the R peaks at 99% of their height.
