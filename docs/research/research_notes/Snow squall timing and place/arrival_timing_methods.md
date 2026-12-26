# Arrival-time and point-nowcast methods for narrow bands, 0–3 h

*AI-assisted (Claude), 2026-12-26 — background research notes, not Connor's interpretation. No sealed holdout or live-season file was opened.*

How each source was checked:

- **[READ]**: the page or PDF was opened. Web pages were read through a fetch tool that summarises, so check any quote against the page before citing it. PDFs marked "text read" were read directly.
- **[EXTRACT]**: only a search engine's extract of the source was seen. Open the source before citing it.
- **UNVERIFIED**: not confirmed in any source.

The network was unreliable during this session. Several primary papers could not be opened (listed under Gaps).

## 1. How large are motion, growth/decay and arrival-time errors at 30–180 min, and which fixes helped?

### Takeaway
Published position errors at 60 min run from about 5 km (tracked rain features, Germany) to 15–30 km (strongest cells, Sydney). None of them is for snow squalls. Changing the optical-flow method gains almost nothing on field scores (under 2%). What did help was smoothing out unpredictable small scales. No source found reports arrival-time error in minutes for a band.

### Cited Findings

**Position and motion error (all rain, not snow)**
- Mean location error of extrapolation nowcasts exceeds 5 km after 60 min and 10 km after 110 min, for all four models compared. At least 25% of forecasts exceed 5 km after 50 min and 10 km after 90 min. Even for the best models, at least 5% are off by more than 10 km after 45 min. [READ, abstract] — [Ayzel dissertation record, AGRIS](https://agris.fao.org/search/en/records/674872e97625988a371c386c)
- That study used one year (2016) of German radar composites and 376,125 feature tracks. "DIS-Lin1" and "LK-Lin4" were the most skilful, and skill "dramatically depends on the sinuosity of the observed tracks". [EXTRACT] — [Costa Tomaz de Souza, Ayzel & Heistermann 2020, DOAJ record](https://doaj.org/article/7661573f02bf4f9eb196a8f02ba228b1)
- Two of its four models extrapolate corner motion linearly. The other two use Dense Inverse Search vectors, one with linear and one with semi-Lagrangian extrapolation. [READ, abstract] — [AGRIS](https://agris.fao.org/search/en/records/674872e97625988a371c386c)
- Cell tracking placed the strongest cells with a mean error of about 15–30 km for a 1-h forecast (Sydney 2000 field trial, convection). [EXTRACT] — [Ebert et al., Sydney 2000](https://www.nssl.noaa.gov/users/brooks/public_html/papers/ebertetalS2K.pdf)
- WSR-88D SCIT tracks for 48 New York State storms: error grew with lead, smallest at 15 min and largest at 60 min, with a possible directional bias. The extract gave no kilometre values. [EXTRACT] — [AMS 2012 abstract](https://ams.confex.com/ams/92Annual/webprogram/Paper204125.html)

**Operational motion-error model (STEPS / pySTEPS)**
- pySTEPS perturbs motion along and across the flow with noise whose standard deviation is f(t) = a·t^b + c, t in minutes. Defaults are (10.88, 0.23, −7.68) along and (5.76, 0.31, −2.72) across. [READ] — [pysteps source, noise/motion.py](https://raw.githubusercontent.com/pySTEPS/pysteps/master/pysteps/noise/motion.py)
- The defaults are taken from Bowler, Pierce & Seed (2006). [READ] — [pysteps docs](https://pysteps.readthedocs.io/en/stable/generated/pysteps.noise.motion.initialize_bps.html)

**Growth and decay**
- One review of earlier work gives a Lagrangian-persistence limit of 20–30 min at fine scales. The authors' own earlier study extended it to about 1 h for stratiform and 30–45 min for convective storms. [READ] — [Shehu & Haberlandt 2022](https://hess.copernicus.org/articles/26/1631/2022/hess-26-1631-2022.html)
- A later Wilson paper calls the fast loss of accuracy "more a failure to forecast storm evolution rather than errors in extrapolation position". [EXTRACT; which of the returned documents says this was not confirmed] — [candidate: AMS 64215](https://ams.confex.com/ams/pdfpapers/64215.pdf)
- Squall lines and supercells can be extrapolated for longer than single cells. [EXTRACT; same caution] — [Wilson et al. 1998 record](https://data.ucar.edu/dataset/nowcasting-thunderstorms-a-status-report)
- Average decorrelation times for pySTEPS deterministic, over 1,533 Dutch events: 25 min for 1-h events, 40 min for 3-h, 56 min for 6-h and 116 min for 24-h. Winter mean absolute errors were three times lower than summer. [EXTRACT] — [Imhoff et al. 2020, TU Delft](https://research.tudelft.nl/en/publications/spatial-and-temporal-evaluation-of-radar-rainfall-nowcasting-tech)

**Which fixes were tested**

| Fix | Result found | Evidence |
|---|---|---|
| Different optical flow (Lucas–Kanade, VET, DARTS) | Differences under 2%; DARTS slightly worse | [READ] rain, [Pulkkinen et al. 2019](https://gmd.copernicus.org/articles/12/4185/2019/gmd-12-4185-2019.html) |
| More frames | DARTS uses nine frames, LK and VET use two; no gain for DARTS. Not a clean test of frame count | [READ] same |
| Dropping unpredictable scales (S-PROG) | After 2 h, about 20% higher CSI and 40% lower MAE than plain extrapolation, on MeteoSwiss events | [READ] same |
| Semi-Lagrangian paths | Standard in pySTEPS, chosen for low numerical diffusion. In the location-error study the two best models have "Lin" (linear) in their names | [READ] / [EXTRACT], as above |
| Smoothed dense flow | Smoothed Farnebäck stayed most skilful for 12+ mm/h in the first hour against ML nowcasts (Canada) | [EXTRACT] [EGU26-12781](https://meetingorganizer.copernicus.org/EGU26/EGU26-12781.html?pdf) |
| Blending toward NWP | Extrapolation beats HRRR on average at 0–2 h. MAPLE beat COSMO2 for the first 2.5 h. CoSPA's largest margin came at hours 3–5 | [text read] [Hwang et al. 2015](https://repository.library.noaa.gov/view/noaa/32133/noaa_32133_DS1.pdf) |
| Motion ensembles | See section 2 | |
| Wind-blended steering vector | No test found | Gap |

### Inferences
- **STEPS defaults imply far larger errors than the German study.** My arithmetic, reading the parameters as km/h because the code converts from km/h:

| Lead (min) | Along-flow speed SD | Cross-flow speed SD | Along-flow position SD | Same, as minutes at 15 m/s |
|---|---|---|---|---|
| 30 | 16 km/h | 14 km/h | 6–8 km | 6–9 |
| 60 | 20 km/h | 18 km/h | 15–20 km | 17–22 |
| 120 | 25 km/h | 23 km/h | 38–50 km | 42–56 |
| 180 | 28 km/h | 26 km/h | 65–85 km | 72–94 |

  The low end integrates the noise step by step with full correlation. The high end treats it as an error in mean velocity. Which reading matches Bowler et al. is UNVERIFIED.
- **The two numbers measure different things.** The German figure covers features that could still be tracked, so features that died are probably excluded. That makes 5 km at 60 min a likely lower bound.
- **ETA error scales with ETA.** For a band with normal speed Vn, ETA error ≈ ETA × (speed error / Vn). At 54 km/h, an error of 5 km/h gives about ±6 min at 60 min, and 16 km/h gives about ±18 min. Slow or grazing bands blow up, so Vn should be an input.
- **Two-frame rounding is not the main problem.** A whole-pixel peak on a 1 km grid over 20 min rounds speed by up to ±1.5 km/h, or 1.5 km at 60 min and 4.5 km at 180 min.
- **The aperture problem probably matters more.** Correlation on a long uniform line fixes only motion across the line. That component sets the ETA; the along-line part decides whether the band's end clips the station.
- **Recipe A, motion with a quality measure.** Use 4–6 frames over 30–60 min. Correlate each pair, take the median vector, and keep the spread, correlation peak and speed trend as features. The spread tells the trees when to distrust the ETA. Expect value from the spread more than from a better mean vector, given the under-2% result.
- **Recipe B, growth and decay.** Follow the band in its own moving frame. Record the change in area, maximum dBZ, length and coverage over the last 20–60 min, plus the correlation left after removing motion.

### Gaps
- No arrival-time error in minutes was found for snow bands, squall lines or fronts.
- Not opened: Germann et al. 2006 (Part IV), Bowler et al. 2006, Ebert et al. 2004, MIT Lincoln ATC-182 (TDWR storm motion). Part IV should hold the split between motion change and growth/decay.
- No clean test of frame count (2 against 4–6) was found.

## 2. How do probabilistic Lagrangian point nowcasts turn position uncertainty into probability?

### Takeaway
There are three published routes: the share of upstream pixels above a threshold in a neighbourhood that grows with lead, an ensemble with perturbed motion and intensity, and a Gaussian error around a tracked object. The one scale-versus-lead rule found is about 1 km of neighbourhood per minute of lead.

### Cited Findings
- **Local Lagrangian neighbourhood.** Probability at a point is the fraction of pixels above the threshold in a neighbourhood around the extrapolated position. The pySTEPS example uses a slope of 1 km per minute, "as suggested by Germann and Zawadzki (2004)", so 30 km at 30 min. [EXTRACT] — [pysteps probability example](https://pysteps.readthedocs.io/en/stable/auto_examples/probability_forecast.html)
- The original is Germann & Zawadzki 2004, **Part II**, J. Appl. Meteor. 43, 74–89, not Part III or IV. [EXTRACT] — [MeteoSwiss record](https://www.meteoswiss.admin.ch/services-and-publications/publications/scientific-publications/peer-reviewed/scale-dependence-of-the-predictability-of-precipitation-from-continental-radar-images-part-ii-probability-forecastsj-appl-meteor-43-74-89.html)
- A later conference paper says that study found local Lagrangian the most skilful of the approaches it compared. Second-hand. [EXTRACT] — [AMS 73845](https://ams.confex.com/ams/pdfpapers/73845.pdf)
- **Continental-scale lifetimes.** Correlation falls below 1/e at roughly 4 h (Eulerian), 7 h (Lagrangian) and 8 h (low-pass-filtered Lagrangian). These are for continental composites, far larger than a squall. [EXTRACT] — [Germann & Zawadzki, AMS 64495](https://ams.confex.com/ams/pdfpapers/64495.pdf)
- **STEPS ensembles.** At 0.1 mm/h, nowcasts are reliable and sharp to 2 h, with ROC area above 0.85. At 5 mm/h, reliability departs from the diagonal after 45 min. Ensembles are somewhat underdispersed, mostly through missed initiation. [READ] — [Pulkkinen et al. 2019](https://gmd.copernicus.org/articles/12/4185/2019/gmd-12-4185-2019.html)
- **Ensemble size.** 24 members are enough at 0.1 mm/h; 5 mm/h still improves from 48 to 96. [READ] — same source
- **Strike probability (THESPA).** Gives the probability that a location is hit within a set period, from a bivariate Gaussian fitted to TITAN track errors near Sydney. The error values were not found. [EXTRACT] — [Dance, Ebert & Scurrah 2010](https://zendy.io/title/10.1175/2009jtecha1279.1)

### Inferences
- **The published radii disagree, so use several.** At 60 min, 1 km/min gives 60 km, STEPS motion noise gives 15–20 km, and the German study gives about 5 km. The first also absorbs growth and decay. Computing fractions at about 5, 15, 30 and 60 km lets the trees choose by lead.
- **A disk is the wrong shape for a band.** Error along the motion changes *when*; error across it changes *whether*. Two ellipse axes, or separate along and across features, keep these apart.
- **The target is a window, not an instant.** "Onset within 60 min" needs the chance that the band crosses at any time in the window. Sampling echo only at the 60-min point misses bands that pass at 25 min.
- **Recipe C, strike-probability ensemble (the main suggestion).**
  1. Draw about 100 motion vectors around the median, using Recipe A's spread or the STEPS formula.
  2. For each, sample reflectivity at the station minus motion × t, for t = 5 to 180 min in 5-min steps.
  3. Record the first t at which echo passes the threshold.
  4. Output P(arrival by 30, 60, 120, 180), median ETA, ETA spread and share of members that never hit.

  That is 3,600 samples per station-hour with no model fitting, so it should be light on a CPU. Not timed.
- **Fit the spread on training winters.** Compare forecast and actual arrival on 2020–21 to 2022–23 only, then widen or narrow the noise until P(arrival) is calibrated.
- **Full pySTEPS ensembles look unnecessary here.** They simulate whole fields, while this task needs a few station points.

### Gaps
- The slope of 1 km/min was not checked in Germann & Zawadzki 2004 itself. Its fitting conditions (continental, warm-season or all-season) are UNVERIFIED.
- No scale-versus-lead relation was found for snow or for bands 5–20 km wide.

## 3. What time-of-arrival or survival-style nowcast work exists?

### Takeaway
Arrival times are produced operationally from tracks, but no published verification of them in minutes was found. No survival or hazard model for precipitation arrival at a point was found either. This is a limited search, so it does not prove that none exists.

### Cited Findings
- MIT Lincoln Laboratory's TDWR storm-motion work extrapolated positions at 15, 30 and 60 min so that controllers would not have to estimate times of arrival mentally. [EXTRACT] — [Chornoboy 1992, ATC-182](https://archive.ll.mit.edu/mission/aviation/publications/publication-files/atc-reports/Chornoboy_1992_ATC-182_WW-15318.pdf)
- SCIT estimates motion by linear least squares on current and past cell centroids. It is described as less useful for larger systems than for single cells. [EXTRACT; the exact document among those returned was not confirmed] — [Cornell thesis](https://ecommons.cornell.edu/server/api/core/bitstreams/5bd186cd-8008-4483-ad96-19a4af0164dc/content)
- A 2026 graph-network ablation study scores onset at stations separately from radar-grid skill. All configurations predicted precipitation too early on average. [EXTRACT] — [arXiv 2606.18436](https://arxiv.org/pdf/2606.18436)
- LightningCast gives next-hour lightning probability from satellite. Lead time to first flash, from the 25% contour, ranged from 10 to 45 min. It is a fixed-window classifier, not a time-to-event model. [EXTRACT] — [CIMSS blog](https://cimss.ssec.wisc.edu/satellite-blog/archives/62924)

### Inferences
- **The project's hazard set-up already fits this gap.** A discrete-time hazard with intervals such as 0–30, 30–60, 60–120 and 120–180 min gives arrival probabilities that rise consistently with lead.
- **Recipe D, one row per station, issue time and interval.** Use the matching interval's P(first arrival) from Recipe C, the ETA minus the interval midpoint, that difference divided by the ETA spread, and lead. Fit one boosted model on all rows. Rows after an onset are dropped, and rows with no onset by 180 min are censored.
- **Score timing on its own.** For events with a detected upstream band, report median absolute ETA error and signed bias by lead. That is less noisy than average precision and tests the mechanism directly. Check for early bias first, given the station study above.

### Gaps
- Lightning cessation and wind-ramp timing were not covered: one search on lightning returned nothing on cessation, and wind ramps were not searched.
- ATC-182 and the SCIT and TITAN verification papers need opening for error values.

## 4. Which methods were tested on snow or lake-effect bands, and what broke?

### Takeaway
Snow-specific evidence is thin but consistent: echo tracking works to about one hour, then skill falls quickly, and lake-effect snow breaks it because growth depends on the surface. Radar aloft is also an imperfect guide to snow at the station. No arrival-time test on snow squalls was found.

### Cited Findings
- **About one hour of skill.** Snow nowcasting out to one hour relied on extrapolating snowband movement plus gauge data; beyond one hour, results showed "rapidly decreasing skill based on echo tracking alone". [EXTRACT] — [AMS 31st Radar Conf., paper 64787](https://ams.confex.com/ams/32BC31R5C/techprogram/paper_64787.htm)
- WSDDM issues 30-min nowcasts of liquid-equivalent snowfall rate, calibrating reflectivity against gauges in real time. [EXTRACT] — [Rasmussen et al. 2001 record](https://impacts.ucar.edu/en/publications/weather-support-to-deicing-decision-making-wsddm-a-winter-weather/)
- **Lake effect.** Existing radar and NWP methods are "insufficient for predicting lake effect snowfall", because growth and decay depend on the surface and on steering-wind changes. Large patterns can be quasi-stationary with smaller ones moving inside them. An extended STEPS gave "promising results", with no scores in the abstract. Tests were kept within 50 km of the radar to limit drift and slow fall speed. [text read] — [Pulkkinen, Saltikoff & von Lerber, EGU 2018](https://meetingorganizer.copernicus.org/EGU2018/EGU2018-16338.pdf)
- **Airports.** PNOWWA demonstrated 0–3 h probabilistic snowfall forecasts in 15-min steps from echo movement, in Finland and Austria. No verification scores were found. [EXTRACT] — [CORDIS](https://cordis.europa.eu/project/id/699221)
- **Band motion differs by type.** Northeast US snowbands fall into laterally translating, hybrid, quasi-stationary and pivoting classes, and residence time at a point is "often a forecasting challenge". Motion relates to position in the cyclone, midlevel flow, temperature advection and hodograph shape. These are winter-storm bands, not squalls. [abstract text read] — [Kenyon et al. 2020 abstract, NWS Albany](https://weather.gov/media/aly/LocalResearch/Online%20LocalResearch/Publications/Journals/Snowband_movement_WAF.pdf)
- **Echo aloft is not snow at the ground.** Over 264 Northeast storm days, only about 1 in 4 hours with high coverage of enhanced reflectivity near a station had heavy surface snow. Snow falling at about 1 m/s takes about 33 min to fall 2 km and can drift more than 50 km. The study used a 25 km radius and excluded winds of 5 m/s or more, so it leaves out most squall-like hours. [READ] — [ACP 25, 9999, 2025](https://acp.copernicus.org/articles/25/9999/2025/acp-25-9999-2025.html)
- **Overshoot.** A central Pennsylvania thesis on 51 squall cases (2018–2022) says radar nowcasting is hampered far from the radar, where the beam passes over squalls, and uses GOES to fill gaps. [EXTRACT] — [Tillman MS thesis](https://meteor.wisc.edu/aosjournal/Volume48/Tillman_MS.pdf)
- **Short events.** For 36 New York and Vermont squalls, visibility of 0.5 mi or less lasted 15–38 min in the middle half of cases. The median 0–2 km mean wind was 11.6 m/s, interquartile range 9–13.1. [text read] — [Banacos et al. 2014](https://www.weather.gov/media/btv/research/Snow%20Squalls%20Forecasting%20and%20Hazard%20Mitigation.pdf)

### Inferences
- **Expect most of the gain by 60 min.** The snow evidence and the rain lifetimes both point there. At 180 min, treat radar arrival as a weak hint and rely on the environment.
- **Composite reflectivity can run early.** It takes the column maximum, so echo aloft may appear before snow reaches the ground. For a beam 1 km up and fall speed of 1 m/s, that is about 17 min and 10 km of drift at 10 m/s. Rimed squall snow probably falls faster, so this is an upper estimate. Beam height at the station and at the upstream point are cheap features for this.
- **Recipe E, band type.** Feed the trees the angle between band axis and motion, speed across the band, rotation of the axis between frames, and motion minus HRRR low-level wind. Slow or pivoting bands should get a wide ETA spread, not a point ETA.
- **Suggested order of work:** A (motion spread), C (strike probability), D (interval rows), then B and E. A and C attack the timing loss most directly. Any gain is a hypothesis until tested on development winters.

### Gaps
- No study was found that verifies optical flow, ensembles or arrival times on snow squalls specifically.
- No crossover time between radar and model was found for snow squalls.
- Verification from PNOWWA and WSDDM probably exists in their papers, which were not opened.
