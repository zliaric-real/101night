# Supplementary Material

## Supplementary Table S1

Supplementary Table S1. Feature groups extracted per 30-second epoch.

| Group                | Description                                                                                                                                                                                  | Source    | Approx. Features |
| :------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :-------- | :--------------- |
| PSD band power       | Normalised power in the five feature-extraction bands (delta 0.5–4, theta 4–8, alpha 8–13, beta 13–30, gamma 30–45 Hz; effective upper limit 40 Hz after low-pass filtering) computed via Welch method (6 s windows); mean and SD per band | E21       | 10               |
| Spectral entropy     | Entropy of the normalized power spectrum                                                                                                                                                     | E21       | 1                |
| Hjorth parameters    | Mobility and complexity                                                                                                                                                                      | E21, E248 | 4 (2 × 2)        |
| Statistical          | Mean, variance, skewness, kurtosis, RMS, line length, zero-crossing rate                                                                                                                     | E21, E248 | 14 (7 × 2)       |
| Entropy              | Sample entropy, permutation entropy, approximate entropy (via antropy)                                                                                                                       | E21, E248 | 6 (3 × 2)        |
| Complexity / Fractal | Lempel-Ziv complexity, Higuchi fractal dimension, detrended fluctuation analysis (DFA)                                                                                                       | E21, E248 | 6 (3 × 2)        |
| catch22              | 22 canonical time-series features (via pycatch22)                                                                                                                                            | E21, E248 | 44 (22 × 2)      |
| Wavelet              | Mean power in 5 frequency bands from discrete wavelet decomposition                                                                                                                          | E21, E248 | 10 (5 × 2)       |
| RQA                  | Recurrence quantification analysis: recurrence rate (RR), determinism (DET), laminarity (LAM), max/mean diagonal line length (L_max, L_mean), trapping time (TT), entropy (ENTR)             | E21, E248 | 14 (7 × 2)       |
| Advanced spectral    | Spectral centroid, spread, skewness, kurtosis, SEF50/90/95, theta/beta ratio, delta/alpha ratio, alpha/beta ratio                                                                            | E21, E248 | 20 (10 × 2)      |
| Autocorrelation      | ACF zero-crossing, first minimum, decay rate, lag-1, lag-10                                                                                                                                  | E21, E248 | 10 (5 × 2)       |
| tsfresh              | Comprehensive time-series feature library; all available features computed without pre-filtering (~770 per channel)                                                                          | E21, E248 | ~1,540           |
| SSSM waves           | Counts of 7 characteristic-wave types per epoch (see above)                                                                                                                                   | E21       | 7                |

Note. RMS, root mean square; SEF, spectral edge frequency; ACF, autocorrelation function; RQA, recurrence quantification analysis; DFA, detrended fluctuation analysis.

In total, approximately 1,688 features were extracted per 30-second epoch, spanning frequency-domain, time-domain, complexity, entropy, fractal, recurrence, and microstructural event domains.
