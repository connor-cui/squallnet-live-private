**AI-assisted (Claude), 2026-12-26, see ai_log.md — background research, not Connor's interpretation.**

*Update, 2026-12-26 09:05, after the report was written: protocol section 13 is committed and round 7 is scored (it repairs the night bias but does not improve ranking). Round 5 is scored for seed 0 only: no gain, and its mechanism check fails. See `docs/experiments/campaign_2026-12-10.md`.*

# SquallNet finds bands, misjudges their severity

**The radar model's top alarms fail mainly because it can see that echo is coming but not whether that echo will collapse visibility.** Among its 200 highest 60-minute forecasts, 171 were false alarms. In 39% of those, echo was at the station but visibility stayed above 1 mile. In another 27%, visibility fell to 1 mile or less without a strict onset. No echo appeared in 19%, and only 8% were near misses in time or place. Published work gives a physical reason: at one snowfall rate, visibility can differ several-fold with crystal type, and night readings run higher than day readings. Reflectivity carries neither fact. The best next inputs are therefore about severity: what the band already did at stations it crossed, day or night, wind and fresh snow, and visibility estimated from radar snowfall rate. Better motion tracking comes later. Two cautions limit all of this. Radar adds **+0.021 average precision (AP) at 60 minutes over the same learner without radar, with a 95% interval of −0.011 to +0.051, which includes zero**, and part of that gain may come from the label's own radar rule. Five winters also cannot confirm small gains, so each new idea needs a mechanism check as well as an AP score.

**Where the numbers come from.** Project numbers are exploratory. Claude ran them on the development winters 2020–21 to 2024–25, and Connor needs to rerun any he wants to use. AP scores a ranked list of forecasts; a random list would score the event rate, about 0.00007 at 60 minutes. Sources carry the notes' evidence labels:

- **[read]**: the text was read, often through a summarising web tool, so check quotes at the source.
- **[abstract]**: only the abstract or record page was read.
- **[extract]**: only a search-engine extract was seen. Open the source before citing it.
- **[earlier note]**: carried over from the 10 December notes.

"My arithmetic" marks sums done for this report.

## Two-thirds of the top false alarms had echo or low visibility, but no squall

The table counts what followed the 200 highest 60-minute forecasts of each model (`results/challengers/false_alarm_anatomy_2026-12-26.json`). The last column asks what precision would become if `lgbm_radar` lost only that group of alarms and changed nothing else (my arithmetic).

| What followed the alarm | v1 | `lgbm_radar` | Precision if removed (now 14.5%) |
|---|---|---|---|
| Strict onset (a hit) | 18 | 29 | — |
| Echo at the station, visibility stayed above 1 mi | 52 | 67 | 21.8% |
| Visibility 1 mi or less, not a strict onset | 52 | 45 | 18.7% |
| No echo seen | 28 | 32 | 17.3% |
| Onset within 50 km, or 1–3 h later | 18 | 13 | 15.5% |
| Visibility already 1 mi or less at issue | 22 | 6 | 14.9% |
| Unknown | 10 | 8 | 15.1% |

Compared with v1, `lgbm_radar` has more hits and far fewer alarms at stations already in low visibility. It also has *more* alarms on echo that did nothing, 67 against 52. The two models differ in learner as well as inputs, so radar cannot take all the credit or blame.

The severity reading needs three qualifications.

**It depends on how far down the list you look.** At about 1,780 alarms, echo without a collapse is still the largest group (42%), but "no echo seen" grows from 19% to 28%. Arrival errors matter more for the weaker alarms.

**The sorting is coarse.** "Echo at the station" means echo covered 15% of the 10 km disk at the issue time or exactly one hour later. Echo already overhead counts, and a narrow band can cross between the two snapshots and be filed as "no echo". Visibility comes from routine and special reports that stop 50 minutes after the issue, so a collapse in the last 10 minutes is missed (`battery.py`, `features.py`).

**The 27% group is mostly not a label problem.** Only 16 of the 171 false alarms had a catalogued collapse that failed the strict rules (`label_strictness_2026-12-26.json`). So at least 29 of the 45 cases at 1 mile or less never entered the catalogue, which requires a quick fall to half a mile with new snow. Many were probably partial or slow falls, though gaps in the 1-minute data could explain some. The learning notes treated this whole group as "collapsed but not strict", which overstates what a better strict-versus-non-strict classifier could fix. Those notes also put precision at the median onset near 0.10. The battery file gives 0.051, so this report uses the counts above instead of the notes' stage table.

The strict label is not the main reason AP is low either. If the model were a good collapse forecaster marked down by a harsh label, its AP on plain collapses would be several times higher. It is lower: 0.045 for any fall to 1 mile and 0.021 for half a mile, against 0.069 for strict onsets. That broad target includes ordinary snow and fog, and the same test on catalogued collapses has not been run.

## Radar helps most when the band is not there yet, but its gain is unproven

The fair control for radar is `lgbm_tuned`, the same learner without radar inputs. These are AP differences with 95% day-bootstrap intervals (`radar_alt_targets_radar_vs_same_learner.json`).

| Target | Positives | Radar minus same learner |
|---|---|---|
| Strict, 60 min | 200 | +0.021 (−0.011 to +0.051) |
| Strict, 180 min | 662 | +0.005 (−0.006 to +0.016) |
| Strict, 60 min, no echo within 10 km at issue | 76 | +0.037 (+0.004 to +0.074) |
| Any strict onset within 50 km, 60 min | 435 | +0.022 (+0.001 to +0.042) |
| Label without its radar rule, 60 min | 253 | +0.016 (−0.019 to +0.055) |
| Only onsets the radar rule rejected, 60 min | 65 | −0.000 (−0.016 to +0.028) |

The pattern fits the idea that radar supplies arrival. The gain is larger at 60 than at 180 minutes, and clearest when the echo still has to travel to the station. The table does not settle whether the gain is weather or labelling. A strict onset must itself show radar echo, so a radar model can partly learn the label's rule. The gain shrinks when that rule is dropped, and it vanishes on the onsets the rule rejected. The intervals are also not corrected for the number of comparisons.

By winter, radar beat the same learner in four of five and lost 2023–24, 0.054 to 0.088 (`round5_blend.json`). The larger figure in the campaign log, +0.032 over v1, mixes the effect of radar with the effect of changing learner.

## The oracle tests do not contradict the severity finding

The oracle tests seem to point somewhere else. Telling `lgbm_radar` the right day barely helps (0.069 to 0.079). Telling it the right hour gives 0.21, and the right 150 km area gives 0.35 (`battery_v1_radar_first.json`). That looks like a place-and-time problem.

But "the right area" means an area where a strict onset *did* happen. The hint removes every band that passed over stations without collapsing visibility, so it reveals severity as well as place. The current oracles cannot separate the two. Two new ones could: tell the model only whether echo will arrive, then only whether visibility will fall. That costs no model fits and is part of experiment 1.

Better tracking has less to offer at this horizon. German rain nowcasts had a mean position error above 5 km after 60 minutes ([Ayzel record](https://agris.fao.org/search/en/records/674872e97625988a371c386c)) [abstract], small beside a one-hour window. Swapping optical-flow methods changed scores by under 2% ([Pulkkinen et al. 2019](https://gmd.copernicus.org/articles/12/4185/2019/gmd-12-4185-2019.html)) [read]. Both studies are of rain. No source in the notes measures arrival-time error for snow squalls.

## Echo strength cannot separate half a mile from two miles

**Snow type changes visibility at the same snowfall rate.** Visibility for one rate varied by a factor of 3 to 10, depending on crystal type, riming, clumping and wetness ([Rasmussen et al. 1999](https://impacts.ucar.edu/en/publications/the-estimation-of-snowfall-rate-using-visibility/)) [extract]. If radar's best guess is 1 mile and the real spread is a factor of 3, the outcome runs from about 0.3 to 3 miles. Some of this error cannot be removed, so the useful output is a probability of collapse.

**Echo aloft is not snow at the ground.** Over 264 Northeast storm days, only about one in four hours with widespread enhanced echo near a station had heavy surface snow ([ACP 2025](https://acp.copernicus.org/articles/25/9999/2025/acp-25-9999-2025.html)) [read]. That study left out winds of 5 m/s or more, so it excludes most squall-like hours.

**The published squall parameter fails the same way.** The Snow Squall Parameter's false-alarm ratio was 0.4–0.5 for visibility of half a mile. It dropped to 0.1–0.25 when 3 miles counted as a hit, and the authors called many false alarms near misses ([Banacos et al. 2014](https://www.weather.gov/media/btv/research/Snow%20Squalls%20Forecasting%20and%20Hazard%20Mitigation.pdf)) [earlier note, read in full].

Four inputs follow from this, cheapest first.

**Day or night.** Night visibility can be more than twice the day value for the same snow in the air ([Rasmussen et al. 1999](https://impacts.ucar.edu/en/publications/the-estimation-of-snowfall-rate-using-visibility/)) [extract]. The model has no clock or sun input, and its errors lean the expected way. With the sun more than 6° below the horizon, `lgbm_radar` forecasts 1.43 times the observed onsets at 60 minutes (interval 1.00 to 2.22) and 1.52 times at 180 minutes (1.08 to 2.36). The two models without radar lean the same way (`daylight_2026-12-26.json`). Weaker convection at night would look identical, so this is a lead to test, not a cause.

**Wind and fresh snow.** Snow starts to blow at about 7.7 m/s when dry and 9.9 m/s when wet, and the age of the snow matters too ([HESS 2021](https://hess.copernicus.org/articles/25/3783/2021/), [EarthRef record](https://earthref.org/ERR/52214)) [extract]. The model has gusts but no measure of fresh snow. Expect a modest effect: a process-based fix to model blowing-snow diagnostics gave only limited improvement in 12 Wyoming events ([Corrie et al. 2024](https://repository.library.noaa.gov/view/noaa/65901)) [abstract].

**What the band already did.** A station the band has crossed measured its real effect, snow type included. This is round 5, `lgbm_radar_impact`. The notes found no published test of the idea after a short search, which does not prove it is new. Expect less than the notes suggest, because the model already counts upwind stations with snow and low visibility. That count has a median of 3 for the best-ranked third of onsets and 0 for the worst-ranked third. Bands that have crossed no station get no help.

**Radar-derived visibility.** A 2025 method turns MRMS precipitation rate and surface pressure into extinction and then visibility, and it beat a reflectivity baseline ([Rosenow et al. 2025](https://repository.library.noaa.gov/view/noaa/72056)) [abstract, no scores given]. The rate product has its own bias: it read 77% low against western US snow gauges ([Wen et al. 2017](https://repository.library.noaa.gov/view/noaa/48300)) [abstract].

## Missed onsets are a separate problem

Fixing severity cleans up the top of the list. It does little for the onsets the model ranks worst. That third has a median low-level instability of −1.5, a Snow Squall Parameter of 0.87 and no low-visibility stations upwind. For 41 of the 200 onsets at 60 minutes, radar either showed nothing approaching or gave no usable motion.

The parameter is a product, so it shuts off when instability is negative, and it has no term for lift [earlier note]. A study of 56 Wyoming squalls also credited symmetric instability and frontogenesis, the sharpening of a temperature front ([Capella poster](https://www.ametsoc.org/2021/assets/File/Capella_CSTAR_SNSQ%20.pdf)) [extract]. Pressure and temperature changes between stations could add the missing lift signal from reports already on disk.

Overshoot may hide other bands. By the notes' arithmetic, the centre of the lowest beam clears a 2 km deep band beyond about 125 km. Against that, the one MRMS snowfall evaluation found no clear link between bias and beam height ([Wen et al. 2017](https://repository.library.noaa.gov/view/noaa/48300)) [abstract].

## Severity can be learned from far more cases than 200 onsets

Strict onsets are too few to teach severity well. There are two ways to borrow strength.

The first is to train on every band that reaches a station and ask how low visibility went. Falls to half a mile or less supply 8,336 station-hours across all weather, though the number that involve an arriving band has not been counted.

The second is to learn any catalogued collapse (about 1,220 events, 237 of them strict) and then allow a small, heavily restrained correction toward strict ones. Multiplying separate models does not help by itself. In online-shopping data, training the second stage only on clicked cases scored worst, and joint training scored best ([Ma et al. 2018](https://ar5iv.labs.arxiv.org/html/1804.07931)) [read]. That study had about 18,000 positives, so its gain will not carry over directly. An earlier version here, `lgbm_aux_x`, scored well in round 3, but its inputs had a leak, so that score is not evidence.

AP will struggle to judge any of this. The interval for the v1 + radar blend against `lgbm_radar` was about ±0.016 (+0.007, −0.010 to +0.021), and the one for radar against the same learner was about ±0.031. A new candidate probably needs a gain near +0.016 before its interval clears zero. Luck is a second problem. Rounds 4–7 now hold seven candidates besides `lgbm_radar`, all scored on the same 76 onset days. If all seven were equally good and independent, the best would still look about 0.011–0.022 better by chance, and less if they are correlated (my arithmetic from those intervals). The notes assumed smaller errors than these. When power is low, the gains that do look significant tend to be exaggerated ([van Zwet & Cator 2021](https://ar5iv.labs.arxiv.org/html/2009.09440)) [read].

## Six experiments, ranked

**The same rules apply to every fit.** Commit a new protocol section naming the candidates, inputs and checks before fitting. Use `lgbm_radar` with seeds 0, 1 and 2 as the reference, the same leave-one-winter-out folds, and the same 2,000 day resamples for every model. AP on strict onsets at 60 minutes is primary, and 180 minutes is secondary. "Better" means the whole interval is above zero, at least three of five winters are won, and the result survives Holm correction. The 0.005 margin only defines "not worse"; a gain of 0.005 cannot be detected here. Count candidates across rounds, because a separate Holm family of one per round does not correct for having seven. The false-alarm breakdown came from these same winters, so even a clear win is a hypothesis until unseen data tests it.

**Not now.** Motion ensembles come next if experiment 1 shows arrival errors dominate. Smoothed time labels gained 1 to 1.5 points on a base of 35–39 in hospital data ([Yèche et al. 2023](https://ar5iv.labs.arxiv.org/html/2208.13764)) [read], which would be invisible here. Satellite data costs about 31 GB with no measured lead time for squalls. One-minute station data arrives 18–36 hours late ([IEM](https://mesonet.agron.iastate.edu/request/asos/1min.phtml)) [extract], so it can check results but cannot feed a live model.

1. **Re-sort the false alarms with better measurements.**
   - *Mechanism:* tests the severity diagnosis before anything is built on it. Add the radar frame 40 minutes after issue and the 1-minute visibility record. Separate echo already overhead from echo that arrived, split by day and night, and count the storm days involved. Run the arrival-only and severity-only oracles.
   - *Data cost:* none new, and no fits.
   - *Proves it wrong:* "no echo" becomes larger than "echo without a collapse" in the top 200, or the arrival oracle raises AP more than the severity oracle.
   - *Fair comparison:* v1, `lgbm_tuned` and `lgbm_radar` at equal alarm counts, with day-bootstrap intervals on each share and definitions written down first. It selects no model, so the 0.005 margin does not apply.

2. **Finish round 5 exactly as registered (`lgbm_radar_impact`).**
   - *Mechanism:* stations behind the band have already measured its severity.
   - *Data cost:* none; the tables are built. No score was in the repository when this was written.
   - *Proves it wrong:* the registered check, that the share of top false alarms with echo but no collapse goes down. As an extra, report-only check, rows with no crossed station should show no gain.
   - *Fair comparison:* protocol section 11, unchanged. If it fails, report a null and do not retune the 40 km track or the time windows.

3. **Screen severity inputs on bands that arrive, starting with night.**
   - *Mechanism:* sun angle, gust with fresh snow, and the ratio of observed to radar-implied visibility upstream could each explain why equal echo gives unequal visibility. Round 7 (`lgbm_radar_night`) already covers a simple night offset. The screen adds what an offset cannot show: whether night matters at equal echo, which separates the visibility effect from weaker convection.
   - *Data cost:* none new; fresh snow would be a rough proxy built from station reports.
   - *Proves it wrong:* at equal echo, night bands reach half a mile as often as day bands. For any input, log loss does not improve with an interval clear of zero.
   - *Fair comparison:* score round 7 as registered in protocol section 13, and commit that section first, since it was still uncommitted when this was written. Run the screen on log loss with day resampling. Then register one AP candidate, `lgbm_radar` plus the winning input, and score it on all rows, including those where no band came.

4. **Run round 6 as registered: any collapse first, small strict correction second (`lgbm_radar_two_stage`).**
   - *Mechanism:* about five times as many events teach severity, and the restrained second stage keeps the strict target.
   - *Data cost:* none; the recipe is in `src/squallnet/twostage.py`.
   - *Proves it wrong:* the registered check, that the gain on the station-only label is at least as large as on the strict label. Two report-only checks would add detail: whether the inputs separate strict from non-strict collapses at ROC AUC 0.65 or better across held-out winters, and whether more of the top 200 alarms reach 1 mile or less.
   - *Fair comparison:* protocol section 12, unchanged. Report the first stage alone as a control; if it does as well, the correction learned nothing.

5. **Add visibility estimated from MRMS precipitation rate, moved along the band's motion.**
   - *Mechanism:* extinction is closer to what the visibility sensor measures than reflectivity is.
   - *Data cost:* 5–13 GB for the sampled days at three frames an hour, as a download Connor starts. Units, missing-value codes and any product changes since 2020 are unchecked.
   - *Proves it wrong:* on the experiment 3 screen, it adds nothing beyond the reflectivity columns. Try one winter first and stop there if so.
   - *Fair comparison:* `lgbm_radar` against `lgbm_radar` plus these columns, in its own registered section.

6. **Give stable-air squalls their own route.**
   - *Mechanism:* fronts can force squalls that the instability product scores as zero. Build temperature-front sharpening and pressure-change convergence from station reports.
   - *Data cost:* none new.
   - *Proves it wrong:* the 52 onsets with a Snow Squall Parameter of 1 or less do not move up the ranking.
   - *Fair comparison:* the common rules, with that rank check registered beside AP. It targets misses, so expect little change in the top alarms.
