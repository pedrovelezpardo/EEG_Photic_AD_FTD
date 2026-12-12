Table: Supplementary Table S1. Software and versions.

| Software | Version |
|---|---|
| Python | 3.11.4 |
| mne | 1.13.2 |
| numpy | 2.4.6 |
| scipy | 1.17.1 |
| pandas | 2.3.3 |
| scikit-learn | 1.9.1 |
| xgboost | 3.2.0 |
| matplotlib | 3.11.2 |
| R | 4.6.1 |
| lme4 | 2.0.6 |
| lmerTest | 3.2.1 |
| emmeans | 2.0.4 |
| nlme | 3.1.169 |
| glmmTMB | 1.1.15.2 |
| clubSandwich | 0.7.0 |
| quantreg | 6.1 |
| DHARMa | 0.5.1 |
| effectsize | 1.0.3 |
| car | 3.1.5 |
| sandwich | 3.1.3 |
| lmtest | 0.9.40 |
| dplyr | 1.2.1 |
| tidyr | 1.3.2 |

All analyses ran on macOS with a fixed random seed.

Table: Supplementary Table S2. Features used for classification.

| Feature | Condition | Region | Measure |
|---|---|---|---|
| rest_post_P_delta | Resting state, eyes closed (ds004504) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, delta band (1-4 Hz) |
| rest_post_Prel_delta | Resting state, eyes closed (ds004504) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, delta band (1-4 Hz) over 1-45 Hz |
| rest_post_P_theta | Resting state, eyes closed (ds004504) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, theta band (4-8 Hz) |
| rest_post_Prel_theta | Resting state, eyes closed (ds004504) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, theta band (4-8 Hz) over 1-45 Hz |
| rest_post_P_alpha | Resting state, eyes closed (ds004504) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, alpha band (8-13 Hz) |
| rest_post_Prel_alpha | Resting state, eyes closed (ds004504) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, alpha band (8-13 Hz) over 1-45 Hz |
| rest_post_P_beta | Resting state, eyes closed (ds004504) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, beta band (13-30 Hz) |
| rest_post_Prel_beta | Resting state, eyes closed (ds004504) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, beta band (13-30 Hz) over 1-45 Hz |
| rest_post_P_gamma | Resting state, eyes closed (ds004504) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, gamma band (30-45 Hz) |
| rest_post_Prel_gamma | Resting state, eyes closed (ds004504) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, gamma band (30-45 Hz) over 1-45 Hz |
| rest_post_tar | Resting state, eyes closed (ds004504) | posterior (O1, O2, P3, P4, Pz, P7, P8) | theta/alpha power ratio |
| rest_post_sfr | Resting state, eyes closed (ds004504) | posterior (O1, O2, P3, P4, Pz, P7, P8) | slow/fast ratio, (delta + theta)/(alpha + beta) |
| rest_post_IAF | Resting state, eyes closed (ds004504) | posterior (O1, O2, P3, P4, Pz, P7, P8) | individual alpha frequency, spectral peak in 7-13 Hz |
| rest_post_alpha_peak_amp | Resting state, eyes closed (ds004504) | posterior (O1, O2, P3, P4, Pz, P7, P8) | power at the alpha peak |
| rest_cent_P_delta | Resting state, eyes closed (ds004504) | central (C3, C4, Cz) | absolute power, delta band (1-4 Hz) |
| rest_cent_Prel_delta | Resting state, eyes closed (ds004504) | central (C3, C4, Cz) | relative power, delta band (1-4 Hz) over 1-45 Hz |
| rest_cent_P_theta | Resting state, eyes closed (ds004504) | central (C3, C4, Cz) | absolute power, theta band (4-8 Hz) |
| rest_cent_Prel_theta | Resting state, eyes closed (ds004504) | central (C3, C4, Cz) | relative power, theta band (4-8 Hz) over 1-45 Hz |
| rest_cent_P_alpha | Resting state, eyes closed (ds004504) | central (C3, C4, Cz) | absolute power, alpha band (8-13 Hz) |
| rest_cent_Prel_alpha | Resting state, eyes closed (ds004504) | central (C3, C4, Cz) | relative power, alpha band (8-13 Hz) over 1-45 Hz |
| rest_cent_P_beta | Resting state, eyes closed (ds004504) | central (C3, C4, Cz) | absolute power, beta band (13-30 Hz) |
| rest_cent_Prel_beta | Resting state, eyes closed (ds004504) | central (C3, C4, Cz) | relative power, beta band (13-30 Hz) over 1-45 Hz |
| rest_cent_P_gamma | Resting state, eyes closed (ds004504) | central (C3, C4, Cz) | absolute power, gamma band (30-45 Hz) |
| rest_cent_Prel_gamma | Resting state, eyes closed (ds004504) | central (C3, C4, Cz) | relative power, gamma band (30-45 Hz) over 1-45 Hz |
| rest_cent_tar | Resting state, eyes closed (ds004504) | central (C3, C4, Cz) | theta/alpha power ratio |
| rest_cent_sfr | Resting state, eyes closed (ds004504) | central (C3, C4, Cz) | slow/fast ratio, (delta + theta)/(alpha + beta) |
| rest_cent_IAF | Resting state, eyes closed (ds004504) | central (C3, C4, Cz) | individual alpha frequency, spectral peak in 7-13 Hz |
| rest_cent_alpha_peak_amp | Resting state, eyes closed (ds004504) | central (C3, C4, Cz) | power at the alpha peak |
| rest_front_P_delta | Resting state, eyes closed (ds004504) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, delta band (1-4 Hz) |
| rest_front_Prel_delta | Resting state, eyes closed (ds004504) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, delta band (1-4 Hz) over 1-45 Hz |
| rest_front_P_theta | Resting state, eyes closed (ds004504) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, theta band (4-8 Hz) |
| rest_front_Prel_theta | Resting state, eyes closed (ds004504) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, theta band (4-8 Hz) over 1-45 Hz |
| rest_front_P_alpha | Resting state, eyes closed (ds004504) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, alpha band (8-13 Hz) |
| rest_front_Prel_alpha | Resting state, eyes closed (ds004504) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, alpha band (8-13 Hz) over 1-45 Hz |
| rest_front_P_beta | Resting state, eyes closed (ds004504) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, beta band (13-30 Hz) |
| rest_front_Prel_beta | Resting state, eyes closed (ds004504) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, beta band (13-30 Hz) over 1-45 Hz |
| rest_front_P_gamma | Resting state, eyes closed (ds004504) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, gamma band (30-45 Hz) |
| rest_front_Prel_gamma | Resting state, eyes closed (ds004504) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, gamma band (30-45 Hz) over 1-45 Hz |
| rest_front_tar | Resting state, eyes closed (ds004504) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | theta/alpha power ratio |
| rest_front_sfr | Resting state, eyes closed (ds004504) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | slow/fast ratio, (delta + theta)/(alpha + beta) |
| rest_front_IAF | Resting state, eyes closed (ds004504) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | individual alpha frequency, spectral peak in 7-13 Hz |
| rest_front_alpha_peak_amp | Resting state, eyes closed (ds004504) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | power at the alpha peak |
| photic_post_5Hz_P_delta | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, delta band (1-4 Hz) |
| photic_post_5Hz_Prel_delta | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, delta band (1-4 Hz) over 1-45 Hz |
| photic_post_5Hz_P_theta | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, theta band (4-8 Hz) |
| photic_post_5Hz_Prel_theta | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, theta band (4-8 Hz) over 1-45 Hz |
| photic_post_5Hz_P_alpha | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, alpha band (8-13 Hz) |
| photic_post_5Hz_Prel_alpha | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, alpha band (8-13 Hz) over 1-45 Hz |
| photic_post_5Hz_P_beta | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, beta band (13-30 Hz) |
| photic_post_5Hz_Prel_beta | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, beta band (13-30 Hz) over 1-45 Hz |
| photic_post_5Hz_P_gamma | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, gamma band (30-45 Hz) |
| photic_post_5Hz_Prel_gamma | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, gamma band (30-45 Hz) over 1-45 Hz |
| photic_post_5Hz_tar | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | theta/alpha power ratio |
| photic_post_5Hz_sfr | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | slow/fast ratio, (delta + theta)/(alpha + beta) |
| photic_post_5Hz_IAF | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | individual alpha frequency, spectral peak in 7-13 Hz |
| photic_post_5Hz_di | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | driving index at the stimulation frequency |
| photic_post_5Hz_h2 | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | driving index at the second harmonic |
| photic_post_5Hz_h3 | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | driving index at the third harmonic |
| photic_cent_5Hz_P_delta | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | absolute power, delta band (1-4 Hz) |
| photic_cent_5Hz_Prel_delta | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | relative power, delta band (1-4 Hz) over 1-45 Hz |
| photic_cent_5Hz_P_theta | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | absolute power, theta band (4-8 Hz) |
| photic_cent_5Hz_Prel_theta | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | relative power, theta band (4-8 Hz) over 1-45 Hz |
| photic_cent_5Hz_P_alpha | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | absolute power, alpha band (8-13 Hz) |
| photic_cent_5Hz_Prel_alpha | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | relative power, alpha band (8-13 Hz) over 1-45 Hz |
| photic_cent_5Hz_P_beta | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | absolute power, beta band (13-30 Hz) |
| photic_cent_5Hz_Prel_beta | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | relative power, beta band (13-30 Hz) over 1-45 Hz |
| photic_cent_5Hz_P_gamma | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | absolute power, gamma band (30-45 Hz) |
| photic_cent_5Hz_Prel_gamma | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | relative power, gamma band (30-45 Hz) over 1-45 Hz |
| photic_cent_5Hz_tar | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | theta/alpha power ratio |
| photic_cent_5Hz_sfr | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | slow/fast ratio, (delta + theta)/(alpha + beta) |
| photic_cent_5Hz_IAF | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | individual alpha frequency, spectral peak in 7-13 Hz |
| photic_cent_5Hz_di | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | driving index at the stimulation frequency |
| photic_cent_5Hz_h2 | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | driving index at the second harmonic |
| photic_cent_5Hz_h3 | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | driving index at the third harmonic |
| photic_front_5Hz_P_delta | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, delta band (1-4 Hz) |
| photic_front_5Hz_Prel_delta | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, delta band (1-4 Hz) over 1-45 Hz |
| photic_front_5Hz_P_theta | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, theta band (4-8 Hz) |
| photic_front_5Hz_Prel_theta | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, theta band (4-8 Hz) over 1-45 Hz |
| photic_front_5Hz_P_alpha | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, alpha band (8-13 Hz) |
| photic_front_5Hz_Prel_alpha | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, alpha band (8-13 Hz) over 1-45 Hz |
| photic_front_5Hz_P_beta | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, beta band (13-30 Hz) |
| photic_front_5Hz_Prel_beta | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, beta band (13-30 Hz) over 1-45 Hz |
| photic_front_5Hz_P_gamma | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, gamma band (30-45 Hz) |
| photic_front_5Hz_Prel_gamma | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, gamma band (30-45 Hz) over 1-45 Hz |
| photic_front_5Hz_tar | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | theta/alpha power ratio |
| photic_front_5Hz_sfr | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | slow/fast ratio, (delta + theta)/(alpha + beta) |
| photic_front_5Hz_IAF | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | individual alpha frequency, spectral peak in 7-13 Hz |
| photic_front_5Hz_di | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | driving index at the stimulation frequency |
| photic_front_5Hz_h2 | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | driving index at the second harmonic |
| photic_front_5Hz_h3 | Photic stimulation at 5 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | driving index at the third harmonic |
| photic_post_10Hz_P_delta | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, delta band (1-4 Hz) |
| photic_post_10Hz_Prel_delta | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, delta band (1-4 Hz) over 1-45 Hz |
| photic_post_10Hz_P_theta | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, theta band (4-8 Hz) |
| photic_post_10Hz_Prel_theta | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, theta band (4-8 Hz) over 1-45 Hz |
| photic_post_10Hz_P_alpha | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, alpha band (8-13 Hz) |
| photic_post_10Hz_Prel_alpha | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, alpha band (8-13 Hz) over 1-45 Hz |
| photic_post_10Hz_P_beta | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, beta band (13-30 Hz) |
| photic_post_10Hz_Prel_beta | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, beta band (13-30 Hz) over 1-45 Hz |
| photic_post_10Hz_P_gamma | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, gamma band (30-45 Hz) |
| photic_post_10Hz_Prel_gamma | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, gamma band (30-45 Hz) over 1-45 Hz |
| photic_post_10Hz_tar | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | theta/alpha power ratio |
| photic_post_10Hz_sfr | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | slow/fast ratio, (delta + theta)/(alpha + beta) |
| photic_post_10Hz_IAF | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | individual alpha frequency, spectral peak in 7-13 Hz |
| photic_post_10Hz_di | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | driving index at the stimulation frequency |
| photic_post_10Hz_h2 | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | driving index at the second harmonic |
| photic_post_10Hz_h3 | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | driving index at the third harmonic |
| photic_cent_10Hz_P_delta | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | absolute power, delta band (1-4 Hz) |
| photic_cent_10Hz_Prel_delta | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | relative power, delta band (1-4 Hz) over 1-45 Hz |
| photic_cent_10Hz_P_theta | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | absolute power, theta band (4-8 Hz) |
| photic_cent_10Hz_Prel_theta | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | relative power, theta band (4-8 Hz) over 1-45 Hz |
| photic_cent_10Hz_P_alpha | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | absolute power, alpha band (8-13 Hz) |
| photic_cent_10Hz_Prel_alpha | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | relative power, alpha band (8-13 Hz) over 1-45 Hz |
| photic_cent_10Hz_P_beta | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | absolute power, beta band (13-30 Hz) |
| photic_cent_10Hz_Prel_beta | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | relative power, beta band (13-30 Hz) over 1-45 Hz |
| photic_cent_10Hz_P_gamma | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | absolute power, gamma band (30-45 Hz) |
| photic_cent_10Hz_Prel_gamma | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | relative power, gamma band (30-45 Hz) over 1-45 Hz |
| photic_cent_10Hz_tar | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | theta/alpha power ratio |
| photic_cent_10Hz_sfr | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | slow/fast ratio, (delta + theta)/(alpha + beta) |
| photic_cent_10Hz_IAF | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | individual alpha frequency, spectral peak in 7-13 Hz |
| photic_cent_10Hz_di | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | driving index at the stimulation frequency |
| photic_cent_10Hz_h2 | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | driving index at the second harmonic |
| photic_cent_10Hz_h3 | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | driving index at the third harmonic |
| photic_front_10Hz_P_delta | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, delta band (1-4 Hz) |
| photic_front_10Hz_Prel_delta | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, delta band (1-4 Hz) over 1-45 Hz |
| photic_front_10Hz_P_theta | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, theta band (4-8 Hz) |
| photic_front_10Hz_Prel_theta | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, theta band (4-8 Hz) over 1-45 Hz |
| photic_front_10Hz_P_alpha | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, alpha band (8-13 Hz) |
| photic_front_10Hz_Prel_alpha | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, alpha band (8-13 Hz) over 1-45 Hz |
| photic_front_10Hz_P_beta | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, beta band (13-30 Hz) |
| photic_front_10Hz_Prel_beta | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, beta band (13-30 Hz) over 1-45 Hz |
| photic_front_10Hz_P_gamma | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, gamma band (30-45 Hz) |
| photic_front_10Hz_Prel_gamma | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, gamma band (30-45 Hz) over 1-45 Hz |
| photic_front_10Hz_tar | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | theta/alpha power ratio |
| photic_front_10Hz_sfr | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | slow/fast ratio, (delta + theta)/(alpha + beta) |
| photic_front_10Hz_IAF | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | individual alpha frequency, spectral peak in 7-13 Hz |
| photic_front_10Hz_di | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | driving index at the stimulation frequency |
| photic_front_10Hz_h2 | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | driving index at the second harmonic |
| photic_front_10Hz_h3 | Photic stimulation at 10 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | driving index at the third harmonic |
| photic_post_15Hz_P_delta | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, delta band (1-4 Hz) |
| photic_post_15Hz_Prel_delta | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, delta band (1-4 Hz) over 1-45 Hz |
| photic_post_15Hz_P_theta | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, theta band (4-8 Hz) |
| photic_post_15Hz_Prel_theta | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, theta band (4-8 Hz) over 1-45 Hz |
| photic_post_15Hz_P_alpha | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, alpha band (8-13 Hz) |
| photic_post_15Hz_Prel_alpha | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, alpha band (8-13 Hz) over 1-45 Hz |
| photic_post_15Hz_P_beta | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, beta band (13-30 Hz) |
| photic_post_15Hz_Prel_beta | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, beta band (13-30 Hz) over 1-45 Hz |
| photic_post_15Hz_P_gamma | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, gamma band (30-45 Hz) |
| photic_post_15Hz_Prel_gamma | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, gamma band (30-45 Hz) over 1-45 Hz |
| photic_post_15Hz_tar | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | theta/alpha power ratio |
| photic_post_15Hz_sfr | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | slow/fast ratio, (delta + theta)/(alpha + beta) |
| photic_post_15Hz_IAF | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | individual alpha frequency, spectral peak in 7-13 Hz |
| photic_post_15Hz_di | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | driving index at the stimulation frequency |
| photic_post_15Hz_h2 | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | driving index at the second harmonic |
| photic_cent_15Hz_P_delta | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | absolute power, delta band (1-4 Hz) |
| photic_cent_15Hz_Prel_delta | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | relative power, delta band (1-4 Hz) over 1-45 Hz |
| photic_cent_15Hz_P_theta | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | absolute power, theta band (4-8 Hz) |
| photic_cent_15Hz_Prel_theta | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | relative power, theta band (4-8 Hz) over 1-45 Hz |
| photic_cent_15Hz_P_alpha | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | absolute power, alpha band (8-13 Hz) |
| photic_cent_15Hz_Prel_alpha | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | relative power, alpha band (8-13 Hz) over 1-45 Hz |
| photic_cent_15Hz_P_beta | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | absolute power, beta band (13-30 Hz) |
| photic_cent_15Hz_Prel_beta | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | relative power, beta band (13-30 Hz) over 1-45 Hz |
| photic_cent_15Hz_P_gamma | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | absolute power, gamma band (30-45 Hz) |
| photic_cent_15Hz_Prel_gamma | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | relative power, gamma band (30-45 Hz) over 1-45 Hz |
| photic_cent_15Hz_tar | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | theta/alpha power ratio |
| photic_cent_15Hz_sfr | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | slow/fast ratio, (delta + theta)/(alpha + beta) |
| photic_cent_15Hz_IAF | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | individual alpha frequency, spectral peak in 7-13 Hz |
| photic_cent_15Hz_di | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | driving index at the stimulation frequency |
| photic_cent_15Hz_h2 | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | driving index at the second harmonic |
| photic_front_15Hz_P_delta | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, delta band (1-4 Hz) |
| photic_front_15Hz_Prel_delta | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, delta band (1-4 Hz) over 1-45 Hz |
| photic_front_15Hz_P_theta | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, theta band (4-8 Hz) |
| photic_front_15Hz_Prel_theta | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, theta band (4-8 Hz) over 1-45 Hz |
| photic_front_15Hz_P_alpha | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, alpha band (8-13 Hz) |
| photic_front_15Hz_Prel_alpha | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, alpha band (8-13 Hz) over 1-45 Hz |
| photic_front_15Hz_P_beta | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, beta band (13-30 Hz) |
| photic_front_15Hz_Prel_beta | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, beta band (13-30 Hz) over 1-45 Hz |
| photic_front_15Hz_P_gamma | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, gamma band (30-45 Hz) |
| photic_front_15Hz_Prel_gamma | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, gamma band (30-45 Hz) over 1-45 Hz |
| photic_front_15Hz_tar | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | theta/alpha power ratio |
| photic_front_15Hz_sfr | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | slow/fast ratio, (delta + theta)/(alpha + beta) |
| photic_front_15Hz_IAF | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | individual alpha frequency, spectral peak in 7-13 Hz |
| photic_front_15Hz_di | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | driving index at the stimulation frequency |
| photic_front_15Hz_h2 | Photic stimulation at 15 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | driving index at the second harmonic |
| photic_post_20Hz_P_delta | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, delta band (1-4 Hz) |
| photic_post_20Hz_Prel_delta | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, delta band (1-4 Hz) over 1-45 Hz |
| photic_post_20Hz_P_theta | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, theta band (4-8 Hz) |
| photic_post_20Hz_Prel_theta | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, theta band (4-8 Hz) over 1-45 Hz |
| photic_post_20Hz_P_alpha | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, alpha band (8-13 Hz) |
| photic_post_20Hz_Prel_alpha | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, alpha band (8-13 Hz) over 1-45 Hz |
| photic_post_20Hz_P_beta | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, beta band (13-30 Hz) |
| photic_post_20Hz_Prel_beta | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, beta band (13-30 Hz) over 1-45 Hz |
| photic_post_20Hz_P_gamma | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | absolute power, gamma band (30-45 Hz) |
| photic_post_20Hz_Prel_gamma | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | relative power, gamma band (30-45 Hz) over 1-45 Hz |
| photic_post_20Hz_tar | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | theta/alpha power ratio |
| photic_post_20Hz_sfr | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | slow/fast ratio, (delta + theta)/(alpha + beta) |
| photic_post_20Hz_IAF | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | individual alpha frequency, spectral peak in 7-13 Hz |
| photic_post_20Hz_di | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | driving index at the stimulation frequency |
| photic_post_20Hz_h2 | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | posterior (O1, O2, P3, P4, Pz, P7, P8) | driving index at the second harmonic |
| photic_cent_20Hz_P_delta | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | absolute power, delta band (1-4 Hz) |
| photic_cent_20Hz_Prel_delta | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | relative power, delta band (1-4 Hz) over 1-45 Hz |
| photic_cent_20Hz_P_theta | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | absolute power, theta band (4-8 Hz) |
| photic_cent_20Hz_Prel_theta | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | relative power, theta band (4-8 Hz) over 1-45 Hz |
| photic_cent_20Hz_P_alpha | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | absolute power, alpha band (8-13 Hz) |
| photic_cent_20Hz_Prel_alpha | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | relative power, alpha band (8-13 Hz) over 1-45 Hz |
| photic_cent_20Hz_P_beta | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | absolute power, beta band (13-30 Hz) |
| photic_cent_20Hz_Prel_beta | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | relative power, beta band (13-30 Hz) over 1-45 Hz |
| photic_cent_20Hz_P_gamma | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | absolute power, gamma band (30-45 Hz) |
| photic_cent_20Hz_Prel_gamma | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | relative power, gamma band (30-45 Hz) over 1-45 Hz |
| photic_cent_20Hz_tar | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | theta/alpha power ratio |
| photic_cent_20Hz_sfr | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | slow/fast ratio, (delta + theta)/(alpha + beta) |
| photic_cent_20Hz_IAF | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | individual alpha frequency, spectral peak in 7-13 Hz |
| photic_cent_20Hz_di | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | driving index at the stimulation frequency |
| photic_cent_20Hz_h2 | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | central (C3, C4, Cz) | driving index at the second harmonic |
| photic_front_20Hz_P_delta | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, delta band (1-4 Hz) |
| photic_front_20Hz_Prel_delta | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, delta band (1-4 Hz) over 1-45 Hz |
| photic_front_20Hz_P_theta | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, theta band (4-8 Hz) |
| photic_front_20Hz_Prel_theta | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, theta band (4-8 Hz) over 1-45 Hz |
| photic_front_20Hz_P_alpha | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, alpha band (8-13 Hz) |
| photic_front_20Hz_Prel_alpha | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, alpha band (8-13 Hz) over 1-45 Hz |
| photic_front_20Hz_P_beta | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, beta band (13-30 Hz) |
| photic_front_20Hz_Prel_beta | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, beta band (13-30 Hz) over 1-45 Hz |
| photic_front_20Hz_P_gamma | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | absolute power, gamma band (30-45 Hz) |
| photic_front_20Hz_Prel_gamma | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | relative power, gamma band (30-45 Hz) over 1-45 Hz |
| photic_front_20Hz_tar | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | theta/alpha power ratio |
| photic_front_20Hz_sfr | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | slow/fast ratio, (delta + theta)/(alpha + beta) |
| photic_front_20Hz_IAF | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | individual alpha frequency, spectral peak in 7-13 Hz |
| photic_front_20Hz_di | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | driving index at the stimulation frequency |
| photic_front_20Hz_h2 | Photic stimulation at 20 Hz, eyes-closed segments (ds006036) | frontal (Fp1, Fp2, F3, F4, F7, F8, Fz) | driving index at the second harmonic |

Spectral features were computed from the mean power spectral density of the clean 2-s epochs of each region.

Table: Supplementary Table S3. Stimulation trains and eye-state markers in the photic recordings.

| Frequency | Trains | Duration, s | Trains with an eye-state change | Time to eye opening, s | Time to eye closure, s | Eyes-closed time per recording, s | Eyes-open time per recording, s | Trains without any eye marker |
|---|---|---|---|---|---|---|---|---|
| 5 Hz | 122 | 10.0 (10.0–10.0) | 114 | 2.3 (2.0–2.6) | 5.7 (5.3–6.3) | 6.3 (5.4–11.3) | 3.8 (2.9–5.5) | 3 |
| 10 Hz | 97 | 9.9 (9.9–10.0) | 90 | 1.9 (1.7–2.2) | 5.4 (4.9–5.8) | 5.6 (5.1–6.0) | 3.0 (2.7–3.5) | 2 |
| 15 Hz | 94 | 10.0 (10.0–10.0) | 87 | 1.9 (1.6–2.2) | 5.3 (4.9–5.8) | 5.6 (5.2–5.9) | 3.0 (2.7–3.3) | 4 |
| 20 Hz | 88 | 9.9 (9.9–10.0) | 84 | 1.8 (1.6–2.1) | 5.3 (4.9–5.7) | 5.5 (5.2–5.8) | 3.0 (2.6–3.2) | 3 |

Medians (P25–P75). Times to eye opening and closure are measured from the onset of each train. Eyes-closed and eyes-open times are summed over the trains of each frequency, after the margins (0.5 s after train onset and 0.25 s around each change of eye state) and before artifact rejection. The first eye-state marker was an opening in 84 of 86 recordings with markers.

Table: Supplementary Table S4. Clean posterior eyes-closed epochs (2 s) by stimulation frequency and group.

| Frequency | Group | Participants with data | Clean epochs, median (P25–P75) | Range | With ≥ 2 epochs | Eyes-closed time before rejection, s, median (P25–P75) |
|---|---|---|---|---|---|---|
| 5 Hz | CN | 27 | 4 (2–5) | 1–6 | 26 | 6.3 (5.8–11.3) |
|  | AD | 34 | 2 (2–5) | 1–7 | 29 | 6.2 (4.9–11.7) |
|  | FTD | 20 | 2 (2–5) | 1–10 | 18 | 5.7 (4.2–10.4) |
| 10 Hz | CN | 29 | 2 (2–3) | 2–7 | 29 | 5.7 (5.5–6.4) |
|  | AD | 32 | 2 (2–2) | 1–7 | 29 | 5.5 (5.0–5.9) |
|  | FTD | 21 | 2 (2–2) | 1–5 | 20 | 5.3 (4.7–5.7) |
| 15 Hz | CN | 29 | 2 (2–2) | 2–7 | 29 | 5.7 (5.3–5.9) |
|  | AD | 33 | 2 (2–2) | 1–5 | 31 | 5.6 (5.1–6.0) |
|  | FTD | 20 | 2 (2–2) | 1–9 | 19 | 5.4 (4.9–5.7) |
| 20 Hz | CN | 28 | 2 (2–2) | 2–5 | 28 | 5.5 (5.2–5.7) |
|  | AD | 34 | 2 (2–2) | 1–4 | 33 | 5.5 (5.0–5.9) |
|  | FTD | 21 | 2 (2–2) | 2–4 | 21 | 5.4 (5.1–5.5) |

Epochs were rejected when the peak-to-peak amplitude in a posterior channel reached 150 µV.

Table: Supplementary Table S5. Distribution of the residuals and participant intercepts of the mixed model on the raw and log scales.

|  | Shapiro–Wilk W | p | Skewness | Excess kurtosis | Levene p | Fligner–Killeen p | SD, CN/AD/FTD |
|---|---|---|---|---|---|---|---|
| Residuals, raw scale | 0.758 | < 0.001 | 3.02 | 16.38 | 0.051 | 0.022 | 8.21/4.47/6.34 |
| Residuals, log scale | 0.996 | 0.567 | −0.18 | −0.08 | 0.211 | 0.197 | 0.64/0.69/0.76 |
| Participant intercepts, raw scale | 0.791 | < 0.001 | 1.84 | 3.26 | 0.658 | 0.562 | 4.30/2.96/3.43 |
| Participant intercepts, log scale | 0.987 | 0.539 | 0.13 | −0.53 | 0.688 | 0.602 | 0.45/0.53/0.53 |

Likelihood-ratio test of group-specific residual variances (nlme): raw scale, χ² = 38.88, p < 0.001; log scale, χ² = 2.52, p = 0.283. Skewness and excess kurtosis are moment estimates.

Table: Supplementary Table S6. Group differences in the driving index with the planned model on the raw scale.

| Contrast | Frequency | Difference (95% CI) | p | Adjusted p |
|---|---|---|---|---|
| AD − CN | 5 Hz | −0.25 (−4.64 to 4.13) | 0.909 | 0.909 |
|  | 10 Hz | −8.30 (−12.66 to −3.94) | < 0.001 | < 0.001 |
|  | 15 Hz | 1.83 (−2.50 to 6.16) | 0.405 | 0.811 |
|  | 20 Hz | −0.73 (−5.06 to 3.60) | 0.740 | 0.909 |
| FTD − CN | 5 Hz | −0.25 (−5.21 to 4.72) | 0.922 | 0.922 |
|  | 10 Hz | −8.20 (−13.05 to −3.34) | 0.001 | 0.004 |
|  | 15 Hz | 2.44 (−2.46 to 7.34) | 0.328 | 0.655 |
|  | 20 Hz | −0.94 (−5.81 to 3.93) | 0.704 | 0.922 |
| AD − FTD | 5 Hz | −0.01 (−4.78 to 4.76) | 0.998 | 0.998 |
|  | 10 Hz | −0.11 (−4.87 to 4.66) | 0.965 | 0.998 |
|  | 15 Hz | −0.61 (−5.41 to 4.19) | 0.804 | 0.998 |
|  | 20 Hz | 0.21 (−4.50 to 4.92) | 0.930 | 0.998 |

Group × frequency interaction, F(6, 237.1) = 3.68, p = 0.002. Adjustment with the Benjamini–Hochberg procedure across the four frequencies.

Table: Supplementary Table S7. Standardized group differences in the driving index at 10 Hz (Hedges' g).

| Contrast | Scale | n | g (95% CI) |
|---|---|---|---|
| AD − CN | Raw | 32/29 | −0.60 (−1.11 to −0.09) |
| FTD − CN | Raw | 21/29 | −0.53 (−1.10 to 0.03) |
| AD − FTD | Raw | 32/21 | −0.02 (−0.56 to 0.52) |
| AD − CN | Log | 32/29 | −0.76 (−1.27 to −0.24) |
| FTD − CN | Log | 21/29 | −0.82 (−1.39 to −0.24) |
| AD − FTD | Log | 32/21 | 0.08 (−0.47 to 0.62) |

The analysis plan stated H2 as a difference between AD and CN of at least 0.5 standard deviations.

Table: Supplementary Table S8. Group contrasts at 10 Hz with alternative estimators.

| Estimator | Effect | AD vs CN | FTD vs CN | AD vs FTD |
|---|---|---|---|---|
| Mixed model, raw scale (planned) | Difference | −8.30 (−12.66 to −3.94); < 0.001 | −8.20 (−13.05 to −3.34); 0.001 | −0.11 (−4.87 to 4.66); 0.965 |
| Mixed model, raw scale, group-specific variances | Difference | −8.42 (−12.92 to −3.92); < 0.001 | −8.33 (−13.63 to −3.03); 0.002 | −0.09 (−4.43 to 4.26); 0.968 |
| Mixed model, raw scale, CR2 cluster-robust SE | Difference | −8.30 (−15.63 to −0.97); 0.027 | −8.20 (−15.94 to −0.45); 0.039 | −0.11 (−4.22 to 4.01); 0.959 |
| Mixed model, log scale (primary) | Ratio | 0.46 (0.28 to 0.77); 0.003 | 0.43 (0.24 to 0.76); 0.004 | 1.07 (0.62 to 1.87); 0.799 |
| Mixed model, log scale, group-specific variances | Ratio | 0.46 (0.28 to 0.76); 0.003 | 0.43 (0.24 to 0.77); 0.005 | 1.07 (0.60 to 1.92); 0.807 |
| Gamma mixed model, log link, group-specific dispersion | Ratio | 0.48 (0.30 to 0.76); 0.002 | 0.50 (0.29 to 0.86); 0.013 | 0.96 (0.55 to 1.67); 0.885 |
| Median regression, bootstrap SE | Difference | −5.76 (−10.16 to −1.35); 0.012 | −4.93 (−9.54 to −0.32); 0.040 | −0.83 (−5.06 to 3.39); 0.701 |
| Freedman–Lane permutation, raw scale | Difference | p = 0.017 | p = 0.038 | p = 0.958 |
| Freedman–Lane permutation, log scale | Log difference | p = 0.015 | p = 0.008 | p = 0.728 |
| Mann–Whitney with Hodges–Lehmann difference, Bonferroni ×3 | Difference | −2.93 (−7.19 to −0.82); 0.029 | −3.31 (−7.80 to −1.06); 0.036 | 0.35 (−1.79 to 2.43); 1.000 |

Each cell shows the estimate (95% CI); p, unadjusted except for the Bonferroni correction of the Mann–Whitney tests. Freedman–Lane tests give p values only. Kruskal–Wallis test across the three groups, H = 9.06, p = 0.011.

Table: Supplementary Table S9. Sensitivity analyses of the group contrasts at 10 Hz, log scale (ratios of geometric means).

| Analysis | n | AD vs CN | FTD vs CN | AD vs FTD |
|---|---|---|---|---|
| Primary analysis | 85 | 0.46 (0.28 to 0.77); 0.012 | 0.43 (0.24 to 0.76); 0.014 | 1.07 (0.62 to 1.87); 0.960 |
| AD younger than 55 years excluded | 83 | 0.43 (0.26 to 0.71); 0.005 | 0.45 (0.26 to 0.78); 0.019 | 0.96 (0.55 to 1.67); 0.887 |
| FTD younger than 55 years excluded | 83 | 0.45 (0.27 to 0.75); 0.010 | 0.48 (0.27 to 0.85); 0.048 | 0.95 (0.54 to 1.69); 0.913 |
| FTD younger than 50 years excluded (plan) | 84 | 0.46 (0.28 to 0.77); 0.012 | 0.45 (0.25 to 0.80); 0.028 | 1.02 (0.58 to 1.79); 0.947 |
| AD with MMSE below 10 excluded | 82 | 0.45 (0.26 to 0.76); 0.012 | 0.43 (0.24 to 0.76); 0.015 | 1.05 (0.59 to 1.86); 0.982 |
| Men only | 43 | 0.66 (0.31 to 1.40); 0.717 | 0.40 (0.19 to 0.84); 0.062 | 1.64 (0.72 to 3.71); 0.469 |
| Women only | 42 | 0.37 (0.18 to 0.75); 0.025 | 0.49 (0.20 to 1.19); 0.229 | 0.75 (0.34 to 1.67); 0.968 |
| Three or fewer interpolated channels | 80 | 0.47 (0.28 to 0.81); 0.025 | 0.45 (0.25 to 0.82); 0.035 | 1.05 (0.59 to 1.87); 0.951 |
| Ten or fewer ICA components removed | 74 | 0.49 (0.29 to 0.83); 0.033 | 0.41 (0.23 to 0.74); 0.012 | 1.19 (0.67 to 2.11); 0.723 |
| No ICA | 85 | 0.54 (0.34 to 0.85); 0.031 | 0.53 (0.32 to 0.89); 0.066 | 1.00 (0.61 to 1.65); 0.989 |
| ICA without the protective rule | 85 | 0.47 (0.29 to 0.79); 0.016 | 0.42 (0.24 to 0.75); 0.012 | 1.12 (0.64 to 1.95); 0.910 |
| Number of epochs not adjusted for | 85 | 0.46 (0.28 to 0.76); 0.011 | 0.42 (0.24 to 0.74); 0.012 | 1.08 (0.62 to 1.89); 0.951 |
| Participant's total clean epochs as covariate | 85 | 0.49 (0.29 to 0.81); 0.022 | 0.45 (0.25 to 0.78); 0.020 | 1.09 (0.63 to 1.89); 0.915 |
| Participants with a DI at all four frequencies (plan) | 78 | 0.45 (0.26 to 0.76); 0.011 | 0.42 (0.23 to 0.76); 0.016 | 1.07 (0.61 to 1.88); 0.818 |
| Retention rule of the plan | 78 | 0.48 (0.28 to 0.80); 0.021 | 0.46 (0.26 to 0.81); 0.029 | 1.04 (0.59 to 1.85); 0.934 |
| 1-s epochs (plan) | 85 | 0.74 (0.55 to 0.98); 0.145 | 0.75 (0.55 to 1.03); 0.316 | 0.98 (0.72 to 1.34); 0.898 |
| 4-s epochs (plan) | 84 | 0.54 (0.30 to 0.96); 0.073 | 0.56 (0.29 to 1.06); 0.233 | 0.96 (0.50 to 1.83); 0.904 |
| Common average reference (plan) | 85 | 0.50 (0.31 to 0.81); 0.020 | 0.50 (0.29 to 0.84); 0.040 | 1.02 (0.60 to 1.71); 0.946 |
| 200 µV rejection threshold (plan) | 85 | 0.46 (0.28 to 0.77); 0.012 | 0.43 (0.24 to 0.75); 0.013 | 1.08 (0.62 to 1.88); 0.931 |
| Eyes open and closed (plan) | 85 | 0.51 (0.33 to 0.81); 0.016 | 0.50 (0.30 to 0.83); 0.031 | 1.02 (0.62 to 1.67); 0.937 |
| Rejection criteria of the plan | 85 | 0.52 (0.31 to 0.87); 0.055 | 0.45 (0.25 to 0.81); 0.030 | 1.15 (0.65 to 2.04); 0.737 |
| Authors' preprocessed derivatives (plan), same participants | 84 | 0.50 (0.27 to 0.92); 0.109 | 0.82 (0.42 to 1.59); 0.659 | 0.61 (0.32 to 1.17); 0.539 |
| Authors' preprocessed derivatives (plan), all participants with data | 86 | 0.48 (0.26 to 0.88); 0.074 | 0.74 (0.38 to 1.42); 0.727 | 0.65 (0.34 to 1.22); 0.712 |

Each cell shows the estimate (95% CI); p adjusted across the four frequencies. (plan), named in the analysis plan.

Table: Supplementary Table S10. Sensitivity analyses of the group contrasts at 10 Hz, raw scale (differences).

| Analysis | n | AD vs CN | FTD vs CN | AD vs FTD |
|---|---|---|---|---|
| Primary analysis | 85 | −8.30 (−12.66 to −3.94); < 0.001 | −8.20 (−13.05 to −3.34); 0.004 | −0.11 (−4.87 to 4.66); 0.998 |
| AD younger than 55 years excluded | 83 | −8.84 (−13.09 to −4.59); < 0.001 | −7.76 (−12.42 to −3.09); 0.005 | −1.09 (−5.75 to 3.57); 0.862 |
| FTD younger than 55 years excluded | 83 | −8.37 (−12.77 to −3.96); < 0.001 | −7.77 (−12.79 to −2.74); 0.010 | −0.60 (−5.56 to 4.36); 0.975 |
| FTD younger than 50 years excluded (plan) | 84 | −8.31 (−12.69 to −3.92); < 0.001 | −7.99 (−12.92 to −3.05); 0.006 | −0.32 (−5.17 to 4.53); 0.990 |
| AD with MMSE below 10 excluded | 82 | −8.24 (−12.78 to −3.70); 0.002 | −8.25 (−13.19 to −3.30); 0.005 | 0.00 (−4.95 to 4.96); 0.999 |
| Men only | 43 | −7.05 (−14.12 to 0.03); 0.204 | −8.83 (−15.63 to −2.03); 0.046 | 1.78 (−5.80 to 9.36); 0.930 |
| Women only | 42 | −9.05 (−14.75 to −3.36); 0.008 | −7.13 (−14.31 to 0.05); 0.206 | −1.92 (−8.25 to 4.41); 0.844 |
| Three or fewer interpolated channels | 80 | −8.23 (−12.85 to −3.60); 0.002 | −7.99 (−13.12 to −2.86); 0.010 | −0.24 (−5.25 to 4.78); 0.950 |
| Ten or fewer ICA components removed | 74 | −6.62 (−10.93 to −2.32); 0.011 | −8.62 (−13.43 to −3.82); 0.002 | 2.00 (−2.68 to 6.68); 0.840 |
| No ICA | 85 | −5.66 (−9.23 to −2.10); 0.008 | −5.75 (−9.74 to −1.77); 0.019 | 0.09 (−3.76 to 3.94); 0.963 |
| ICA without the protective rule | 85 | −8.62 (−13.12 to −4.12); < 0.001 | −8.58 (−13.61 to −3.54); 0.004 | −0.05 (−4.96 to 4.87); 0.990 |
| Number of epochs not adjusted for | 85 | −8.28 (−12.62 to −3.93); < 0.001 | −8.14 (−12.97 to −3.31); 0.004 | −0.14 (−4.89 to 4.62); 1.000 |
| Participant's total clean epochs as covariate | 85 | −8.03 (−12.40 to −3.66); 0.001 | −7.91 (−12.76 to −3.07); 0.006 | −0.12 (−4.87 to 4.63); 0.961 |
| Participants with a DI at all four frequencies (plan) | 78 | −9.18 (−13.73 to −4.63); < 0.001 | −9.05 (−14.17 to −3.93); 0.002 | −0.13 (−5.03 to 4.77); 0.958 |
| Retention rule of the plan | 78 | −8.14 (−12.77 to −3.50); 0.003 | −7.85 (−12.95 to −2.76); 0.011 | −0.28 (−5.39 to 4.82); 0.944 |
| 1-s epochs (plan) | 85 | −0.80 (−1.48 to −0.13); 0.077 | −0.73 (−1.48 to 0.02); 0.228 | −0.08 (−0.81 to 0.66); 0.884 |
| 4-s epochs (plan) | 84 | −11.75 (−19.53 to −3.96); 0.013 | −7.21 (−15.72 to 1.30); 0.386 | −4.53 (−13.12 to 4.05); 0.399 |
| Common average reference (plan) | 85 | −8.01 (−12.57 to −3.46); 0.002 | −7.64 (−12.73 to −2.54); 0.014 | −0.38 (−5.35 to 4.60); 0.989 |
| 200 µV rejection threshold (plan) | 85 | −8.30 (−12.65 to −3.95); < 0.001 | −8.20 (−13.05 to −3.36); 0.004 | −0.10 (−4.86 to 4.66); 0.985 |
| Eyes open and closed (plan) | 85 | −6.33 (−9.99 to −2.67); 0.003 | −4.70 (−8.77 to −0.64); 0.094 | −1.63 (−5.62 to 2.36); 0.914 |
| Rejection criteria of the plan | 85 | −7.05 (−11.49 to −2.62); 0.008 | −7.94 (−12.88 to −3.01); 0.007 | 0.89 (−3.95 to 5.72); 0.986 |
| Authors' preprocessed derivatives (plan), same participants | 84 | −7.27 (−12.51 to −2.03); 0.027 | −2.15 (−7.78 to 3.47); 0.866 | −5.12 (−10.63 to 0.40); 0.275 |
| Authors' preprocessed derivatives (plan), all participants with data | 86 | −7.36 (−12.48 to −2.23); 0.020 | −2.64 (−8.11 to 2.83); 0.855 | −4.72 (−10.02 to 0.58); 0.323 |
| log(1 + DI) | 85 | −0.62 (−1.01 to −0.23); 0.008 | −0.67 (−1.10 to −0.24); 0.011 | 0.05 (−0.37 to 0.48); 0.949 |
| DI winsorized at 5% and 95% | 85 | −4.25 (−7.18 to −1.31); 0.019 | −4.17 (−7.44 to −0.90); 0.051 | −0.08 (−3.29 to 3.13); 0.982 |

Each cell shows the estimate (95% CI); p adjusted across the four frequencies. (plan), named in the analysis plan.

Table: Supplementary Table S11. Group effect on the amplitude at the stimulation frequency (H1).

| Pipeline | Outcome | 5 Hz | 10 Hz | 15 Hz | 20 Hz |
|---|---|---|---|---|---|
| Primary pipeline | amplitude | 2.10; 0.250 | 18.00; < 0.001 | 0.31; 0.735 | 1.58; 0.278 |
| Primary pipeline | log amplitude | 0.45; 0.640 | 7.06; 0.005 | 1.86; 0.213 | 4.34; 0.030 |
| No ICA | log amplitude | 0.49; 0.612 | 9.58; < 0.001 | 1.00; 0.492 | 4.54; 0.023 |
| ICA without the protective rule | log amplitude | 0.43; 0.653 | 6.92; 0.005 | 1.81; 0.223 | 4.66; 0.022 |
| 1-s epochs | log amplitude | 0.47; 0.625 | 6.27; 0.010 | 1.86; 0.214 | 5.37; 0.011 |
| 4-s epochs | log amplitude | 1.75; 0.237 | 4.65; 0.045 | 0.71; 0.493 | 3.33; 0.077 |
| Common average reference | log amplitude | 1.61; 0.203 | 9.77; < 0.001 | 2.79; 0.086 | 6.38; 0.004 |
| 200 µV threshold | log amplitude | 0.44; 0.643 | 7.05; 0.005 | 1.93; 0.198 | 4.37; 0.029 |
| Eyes open and closed | log amplitude | 0.31; 0.737 | 5.83; 0.008 | 1.79; 0.228 | 6.31; 0.008 |
| Rejection criteria of the plan | log amplitude | 0.68; 0.511 | 6.34; 0.009 | 2.35; 0.132 | 3.86; 0.047 |

Each cell shows the F statistic of the group effect; p adjusted across the four frequencies.

Table: Supplementary Table S12. Driving index at 10 Hz during stimulation and in the control condition (endogenous alpha activity).

| Control condition | Contrast | Ratio in the control condition | Ratio during stimulation | Group × condition ratio (95% CI) | p | Ratio during stimulation adjusted for the control index; p |
|---|---|---|---|---|---|---|
| Periods without stimulation, same recording (n = 82 with both measures) | AD/CN | 0.52 (0.33 to 0.83) | 0.47 (0.30 to 0.74) | 0.89 (0.47 to 1.66) | 0.709 | 0.51 (0.27 to 0.97); 0.040 |
|  | FTD/CN | 0.70 (0.42 to 1.15) | 0.43 (0.26 to 0.71) | 0.61 (0.30 to 1.24) | 0.170 | 0.45 (0.23 to 0.89); 0.023 |
| Resting recording, ds004504 (n = 79 with both measures) | AD/CN | 0.49 (0.30 to 0.79) | 0.49 (0.30 to 0.79) | 1.00 (0.55 to 1.82) | 0.996 | 0.67 (0.36 to 1.24); 0.203 |
|  | FTD/CN | 0.76 (0.45 to 1.28) | 0.48 (0.29 to 0.82) | 0.64 (0.33 to 1.25) | 0.186 | 0.53 (0.28 to 1.01); 0.055 |

Mixed models of the log DI with condition, group and their interaction, age and sex, and a random intercept per participant. The group × condition ratio is the ratio during stimulation divided by the ratio in the control condition. The last column comes from a linear model of the log DI during stimulation with group, the log control index, age, sex and the number of clean epochs (HC3 standard errors).

Table: Supplementary Table S13. Theta/alpha ratio (TAR) and individual alpha frequency (IAF) compared with CN.

| Outcome | n | AD vs CN | FTD vs CN |
|---|---|---|---|
| TAR during 10-Hz stimulation | 82 | 0.73 (0.36 to 1.10); < 0.001 | 0.58 (0.09 to 1.07); 0.021 |
| TAR during 10-Hz stimulation, ratio to CN (log model) | 82 | 3.35 (2.06 to 5.46); < 0.001 | 2.30 (1.19 to 4.46); 0.014 |
| TAR during 10-Hz stimulation, adjusted for epochs | 82 | 0.74 (0.35 to 1.13); < 0.001 | 0.60 (0.09 to 1.12); 0.023 |
| Resting TAR | 85 | 1.26 (0.84 to 1.68); < 0.001 | 0.53 (0.07 to 1.00); 0.024 |
| Resting TAR, ratio to CN (log model) | 85 | 4.99 (3.14 to 7.92); < 0.001 | 2.42 (1.39 to 4.22); 0.002 |
| Resting IAF, Hz | 85 | −1.60 (−2.28 to −0.91); < 0.001 | −0.64 (−1.48 to 0.21); 0.140 |

Linear models adjusted for age and sex, with HC3 standard errors. Each cell shows the difference from CN, or the ratio to CN for the log models, with its 95% CI; p.

Table: Supplementary Table S14. Exploratory analysis of sex: group contrasts at 10 Hz within each sex and group × sex interaction, log scale.

| Model | Contrast | Ratio (95% CI) | p |
|---|---|---|---|
| Men, n = 43 | AD/CN | 0.66 (0.31 to 1.40) | 0.273 |
| Men, n = 43 | FTD/CN | 0.40 (0.19 to 0.84) | 0.015 |
| Men, n = 43 | AD/FTD | 1.64 (0.72 to 3.71) | 0.233 |
| Women, n = 42 | AD/CN | 0.37 (0.18 to 0.75) | 0.006 |
| Women, n = 42 | FTD/CN | 0.49 (0.20 to 1.19) | 0.114 |
| Women, n = 42 | AD/FTD | 0.75 (0.34 to 1.67) | 0.484 |
| Group × sex interaction | AD/CN | 0.55 (0.20 to 1.54) | 0.253 |
| Group × sex interaction | FTD/CN | 1.21 (0.38 to 3.79) | 0.748 |

The interaction is the ratio in women divided by the ratio in men. Exploratory analysis, not adjusted for multiplicity.

Table: Supplementary Table S15. Driving index at 10 Hz in the patients, with and without adjustment for MMSE.

| Model | Scale | Effect | n | Estimate (95% CI) | p |
|---|---|---|---|---|---|
| Not adjusted for MMSE | Raw | AD − FTD difference | 53 | −0.08 (−4.66 to 4.49) | 0.972 |
| Adjusted for MMSE | Raw | AD − FTD difference | 53 | −0.82 (−6.09 to 4.46) | 0.757 |
| Not adjusted for MMSE | Log | AD/FTD ratio | 53 | 1.14 (0.57 to 2.27) | 0.710 |
| Adjusted for MMSE | Log | AD/FTD ratio | 53 | 0.89 (0.40 to 1.99) | 0.772 |

Linear models with age, sex and the number of clean epochs, HC3 standard errors. Within AD, the DI at 10 Hz and the MMSE: Spearman ρ = −0.23, p = 0.211, n = 32; adjusted for age, partial ρ = −0.21, p = 0.252.

Table: Supplementary Table S16. Reliability of the log driving index.

| Condition | n | Odd/even halves, Spearman–Brown (95% CI) | Odd/even, bootstrap 95% CI | First/second halves, Spearman–Brown (95% CI) | Single-epoch ICC(1) (95% CI) | Median epochs | ICC at the median number of epochs (95% CI) | Epochs for 0.75 |
|---|---|---|---|---|---|---|---|---|
| 5 Hz | 73 | 0.72 (0.56 to 0.83) | 0.55 to 0.84 | 0.74 (0.59 to 0.84) | 0.51 (0.37 to 0.61) | 3 | 0.75 (0.64 to 0.82) | 2.9 |
| 10 Hz | 78 | 0.39 (0.04 to 0.61) | −0.03 to 0.66 | 0.36 (−0.01 to 0.59) | 0.25 (0.06 to 0.42) | 2 | 0.40 (0.11 to 0.59) | 9.0 |
| 15 Hz | 79 | 0.62 (0.40 to 0.76) | 0.40 to 0.76 | 0.61 (0.39 to 0.75) | 0.44 (0.25 to 0.57) | 2 | 0.61 (0.40 to 0.72) | 3.8 |
| 20 Hz | 82 | 0.42 (0.10 to 0.63) | 0.15 to 0.62 | 0.40 (0.07 to 0.62) | 0.26 (0.05 to 0.44) | 2 | 0.41 (0.10 to 0.61) | 8.5 |
| No stimulation, index at 10 Hz | 84 | 0.88 (0.81 to 0.92) | 0.79 to 0.93 | 0.75 (0.61 to 0.84) | 0.17 (0.11 to 0.22) | 18 | 0.78 (0.70 to 0.83) | 14.9 |

Split halves in participants with at least two clean epochs, confidence intervals from Fisher z and from bootstrap resamples of participants. ICC(1) from a one-way analysis of variance, confidence intervals from bootstrap resamples of participants.

Table: Supplementary Table S17. Classification with all models and with dimensionality reduction.

| Features | Input | Model | Balanced accuracy (95% CI) | Macro-F1 (95% CI) | AUC (95% CI) |
|---|---|---|---|---|---|
| Resting | All features | Elastic-net logistic regression | 0.425 (0.320 to 0.534) | 0.426 (0.321 to 0.533) | 0.620 (0.533 to 0.712) |
| Resting | All features | SVM-RBF | 0.541 (0.435 to 0.648) | 0.539 (0.430 to 0.647) | 0.651 (0.560 to 0.745) |
| Resting | All features | Random forest | 0.514 (0.407 to 0.623) | 0.510 (0.400 to 0.616) | 0.665 (0.577 to 0.754) |
| Resting | All features | Gradient boosting | 0.466 (0.362 to 0.572) | 0.463 (0.350 to 0.566) | 0.644 (0.554 to 0.740) |
| Resting | All features | XGBoost | 0.448 (0.353 to 0.545) | 0.437 (0.337 to 0.531) | 0.638 (0.547 to 0.727) |
| Resting | PCA 90% | Elastic-net logistic regression | 0.500 (0.392 to 0.608) | 0.492 (0.380 to 0.597) | 0.655 (0.563 to 0.746) |
| Resting | PCA 90% | SVM-RBF | 0.573 (0.466 to 0.679) | 0.567 (0.456 to 0.675) | 0.656 (0.566 to 0.754) |
| Photic | All features | Elastic-net logistic regression | 0.379 (0.279 to 0.481) | 0.383 (0.287 to 0.480) | 0.565 (0.476 to 0.653) |
| Photic | All features | SVM-RBF | 0.415 (0.318 to 0.513) | 0.407 (0.318 to 0.499) | 0.589 (0.504 to 0.674) |
| Photic | All features | Random forest | 0.472 (0.368 to 0.579) | 0.471 (0.363 to 0.573) | 0.680 (0.591 to 0.767) |
| Photic | All features | Gradient boosting | 0.515 (0.410 to 0.621) | 0.519 (0.401 to 0.627) | 0.714 (0.620 to 0.800) |
| Photic | All features | XGBoost | 0.502 (0.401 to 0.603) | 0.493 (0.383 to 0.598) | 0.698 (0.603 to 0.790) |
| Photic | PCA 90% | Elastic-net logistic regression | 0.369 (0.273 to 0.469) | 0.374 (0.279 to 0.467) | 0.613 (0.524 to 0.702) |
| Photic | PCA 90% | SVM-RBF | 0.379 (0.278 to 0.483) | 0.382 (0.282 to 0.473) | 0.593 (0.514 to 0.673) |
| Combined | All features | Elastic-net logistic regression | 0.356 (0.255 to 0.456) | 0.360 (0.262 to 0.455) | 0.513 (0.425 to 0.603) |
| Combined | All features | SVM-RBF | 0.497 (0.397 to 0.599) | 0.494 (0.390 to 0.592) | 0.627 (0.539 to 0.715) |
| Combined | All features | Random forest | 0.504 (0.398 to 0.609) | 0.500 (0.389 to 0.608) | 0.683 (0.590 to 0.773) |
| Combined | All features | Gradient boosting | 0.420 (0.327 to 0.513) | 0.408 (0.315 to 0.500) | 0.643 (0.550 to 0.738) |
| Combined | All features | XGBoost | 0.491 (0.393 to 0.591) | 0.482 (0.377 to 0.584) | 0.685 (0.590 to 0.775) |
| Combined | PCA 90% | Elastic-net logistic regression | 0.446 (0.344 to 0.551) | 0.444 (0.336 to 0.543) | 0.580 (0.491 to 0.670) |
| Combined | PCA 90% | SVM-RBF | 0.468 (0.362 to 0.576) | 0.470 (0.367 to 0.568) | 0.635 (0.550 to 0.724) |

PCA 90%, principal components explaining 90% of the variance, fitted within each training fold. Exact McNemar test, combined vs resting set: SVM-RBF, 8 participants classified correctly only with the combined set and 11 only with the resting set, exact p = 0.648; Elastic-net logistic regression, 8 participants classified correctly only with the combined set and 14 only with the resting set, exact p = 0.286.
