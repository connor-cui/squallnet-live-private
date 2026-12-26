# Missed squalls, arriving-band severity, and inputs that could help

**AI-assisted (Claude), 2026-12-26. Background research, not Connor's interpretation.**

How to read the evidence tags:
- **[opened]**: I read the page, paper text or S3 index in this session.
- **[abstract]**: I read the abstract or catalogue record only.
- **[extract]**: I saw only a search-engine extract. The page timed out, returned 403, or was not opened. Check the source before quoting it.
- **[prior note]**: verified in an earlier project note, not again here.
- **UNVERIFIED**: general knowledge or an unchecked detail.

The network was slow in this session. The full texts of Banacos et al. 2014, the Tillman thesis, the Bukovčić visibility paper, Rasmussen et al. 1999 and the NWS VLab pages could not be opened. Only public S3 indexes, one HRRR `.idx` text index and web documents were fetched. No project data was downloaded, and nothing from 2025–26 was listed.

"290 days" sizes are my arithmetic: 290 × 24 = 6,960 hourly issue times, or 20,880 frames at three per hour.

## 1. What decides whether an arriving snow band collapses visibility to ≤1/2 mi? (added priority)

### Takeaway
Reflectivity alone cannot settle it. For one liquid-equivalent snowfall rate, visibility varies by a factor of 3 to 10 with crystal type, riming, aggregation and wetness, and night-time visibility can be more than twice the daytime value at the same extinction. The best-supported cheap additions are radar-derived extinction from MRMS PrecipRate plus pressure, a day/night term, and wind with snow-age terms. The idea that best fits the scatter is to calibrate each band against the visibility it already produced upstream, but I found no published test of that.

### Cited Findings

**Snowfall rate and crystal type**
- The visibility–snowfall-rate relation varies widely with crystal type and with the degree of riming, aggregation and wetness. Visibility for a given rate varied by **a factor of 3 to a factor of 10**, depending on the storm [extract] — [Rasmussen et al. 1999, J. Appl. Meteorol. 38(10), 1542–1563](https://impacts.ucar.edu/en/publications/the-estimation-of-snowfall-rate-using-visibility/)
- Night visibility can be **more than a factor of 2 greater** than day visibility for the same atmospheric extinction coefficient, so the same storm can fall in different NWS intensity classes by day and by night [extract] — [Rasmussen et al. 1999](https://impacts.ucar.edu/en/publications/the-estimation-of-snowfall-rate-using-visibility/)
- ASOS reports higher visibility at night for the same snowfall intensity [prior note] — [Banacos et al. 2014](https://www.weather.gov/media/btv/research/Snow%20Squalls%20Forecasting%20and%20Hazard%20Mitigation.pdf)

**Radar to visibility**
- "Use of Radar-Derived Extinction to Diagnose Snow Intensity" computes extinction from **MRMS precipitation rate and surface pressure**, then visibility and snow intensity. It outperforms a reflectivity-derived baseline. The abstract gives no scores. This is the 2025 paper the earlier plateau report cited without authors [abstract] — [Rosenow, Bukovčić, Reeves & Baldwin 2025, Wea. Forecasting 40(11), 2495–2505](https://repository.library.noaa.gov/view/noaa/72056)
- A related presentation converts extinction to visibility with Koschmieder's relation by day and a **separate empirical formula at night** [extract] — [Rosenow, WPC winter seminar, Dec 2023](https://origin-west-www-wpc.woc.noaa.gov/hmt/hmt_webpages/seminars/wwe/2024/20231212_Rosenow_Snow_Acc.pdf)
- A polarimetric method combines reflectivity Z with specific differential phase KDP to estimate extinction and visibility in snow [extract] — [NSF PAR 10316688](https://par.nsf.gov/servlets/purl/10316688)
- Adding KDP improves snowfall-rate estimates over Z-only relations, while adding ZDR gives results comparable to Z-only [extract; the extract did not say which of the two linked records each sentence came from] — [NSF PAR 10316689](https://par.nsf.gov/servlets/purl/10316689), [NOAA 31613](https://repository.library.noaa.gov/view/noaa/31613/noaa_31613_DS1.pdf)
- MRMS snow rates have a known weakness. Against SNOTEL they showed a **−77.37% bias**, most of it at surface temperatures of **−10 to 0 °C**, because one fixed reflectivity–SWE relation misses denser particles. The authors suggest relations that account for riming and flake size. The study covers the western US and was published in 2017 [abstract] — [Wen et al. 2017, J. Hydrometeorol. 18(6), 1707–1713](https://repository.library.noaa.gov/view/noaa/48300)

**Dendritic growth zone and dual-pol lead time**
- An X-band study found that ice water content or precipitation rate in the dendritic growth layer correlated with surface **rain** rate at leads of 30 min and longer, up to 0.80, with leads up to 120 min [extract; the extract did not tie this to one URL, so locate the paper before citing]. Candidate — [NSF PAR 10209591](https://par.nsf.gov/servlets/purl/10209591)
- In two Nanjing snow events at C band, enhanced ZDR and KDP appeared in the dendritic growth layer. Aggregation and riming below the layer **lowered** the nowcasting performance of KDP [extract; same attribution caveat]. Candidate — [ACP 25, 14045 (2025)](https://acp.copernicus.org/articles/25/14045/2025/acp-25-14045-2025.html)

**Wind and blowing snow**
- Threshold 10 m wind for blowing snow is about **7.7 m/s for dry snow and 9.9 m/s for wet snow** (Canadian Prairies, Li & Pomeroy 1997) [extract]. A lower 4–5 m/s is quoted for cold dry snow, citing Liston et al. 2007 [extract] — [HESS 25, 3783 (2021)](https://hess.copernicus.org/articles/25/3783/2021/), [HESS preprint](https://hess.copernicus.org/preprints/hess-2021-119/hess-2021-119.pdf)
- Blowing-snow occurrence depends strongly on wind speed, air temperature and **snow age** [extract] — [EarthRef record for Li & Pomeroy 1997](https://earthref.org/ERR/52214)
- The NWS Blowing Snow Model takes temperature, wind speed, snow rate and snow age and returns the probability of visibility ≤0.5 SM [extract] — [NWS Central Region TA 16-02](https://www.weather.gov/media/crh/publications/TA/TA_1602.pdf). Its web version bins snow age at 0–3, 3–6, 6–12, 12–24 and 24+ h; the probability table did not render [opened] — [NWS Aberdeen](https://www.weather.gov/abr/BLSN-Model)
- HRRR and RRFS blowing-snow diagnostics tend to **overpredict** visibility reduction because they assume the whole snowpack can drift. A process-based fix using recent snowfall, wind and skin temperature gave only limited improvement. The sample was 12 Wyoming events, 2018–2023 [abstract] — [Corrie et al. 2024, Wea. Forecasting 39(9), 1319–1334](https://repository.library.noaa.gov/view/noaa/65901)

**Temperature, reflectivity level and warning practice**
- NWS warning criteria combine visibility ≤1/4 SM with sub-freezing road temperatures or plunging temperatures behind an arctic front, gusty winds and blowing snow. They give no dBZ or wet-bulb threshold [opened] — [Banacos et al., AMS R2O abstract](https://www.weather.gov/media/btv/research/AMS%20R2O%20Conf._Snow%20SquallExtendedAbstract.pdf)
- The SSP is set to zero where the 2 m wet-bulb exceeds 1 °C [prior note]. One convective snow squall line had 40–45 dBZ echo no higher than 3.7 km AGL; this is a case value, not a threshold [extract] — [Banacos et al. 2014](https://www.weather.gov/media/btv/research/Snow%20Squalls%20Forecasting%20and%20Hazard%20Mitigation.pdf)

### Inferences
- **The false-alarm list is mostly a severity list.** By the coordinator's breakdown, 20% (echo arrived, visibility >3 mi) plus 19% (1–3 mi) is 39% of top false alarms where arrival was right and severity wrong. Another 27% did collapse but failed the strict label. Only 19% had no arriving echo.
- **A two-part form fits:** P(collapse) = P(band arrives) × P(visibility ≤1/2 mi | band arrives). The second part can train on every arriving echo, so it has far more cases than the strict onsets.
- **Some of this is irreducible from radar.** If the best radar estimate is 1 mi and the true spread is a factor of 3, the outcome runs from about 0.3 to 3 mi. The useful output is a probability, not a visibility value.
- **Day/night is the cheapest test.** If arriving bands at night reach only 1–3 mi more often than by day at equal reflectivity, the night offset explains part of the 19% group. It needs solar elevation and data already on disk.
- **Upstream self-calibration.** Move back along the band's motion, find stations it crossed in the last 1–2 h, and compare observed extinction with radar-implied extinction there. That ratio absorbs crystal type, riming and MRMS bias for that band on that day. Suggested features:
  - lowest visibility at crossed stations while the echo was overhead;
  - the observed-to-radar extinction ratio, shrunk toward 1 when few stations were crossed;
  - the number of stations crossed, and minutes since the last crossing;
  - an explicit "no station crossed" flag.
- **Limits of that idea.** ASOS visibility is a running average, so a fast narrow band is under-recorded at every station. Bands that form nearby will have crossed nothing.
- **Wind enters twice.** It lofts existing snow, and it signals a stronger front. A fresh-snow × gust interaction separates the two better than wind alone.

### Gaps
- I found **no source** on the leading-edge reflectivity gradient as a predictor of visibility collapse. It is a reasonable feature to test, not an established one.
- I found **no published study** using a band's upstream visibility to forecast its downstream visibility. That absence comes from a short search and is not proof of novelty.
- The extinction equations and coefficients were not read. Take them from Rosenow et al. 2025 or the NSF PAR paper, not from these notes.
- No source gave a dBZ value that separates ≤1/2 mi from 1–3 mi in squalls.
- KDP in S-band shallow snow may be too noisy to use at range. UNVERIFIED.

## 2. Squalls in weak-CAPE, stable or high-shear settings: types, lifetime, initiation

### Takeaway
The literature supports the project's finding. The SSP was built around upright low-level instability, and a second family of squalls is driven by frontogenesis or symmetric instability that the SSP does not measure. I found no climatology of band lifetime or initiation lead time.

### Cited Findings
- The SSP composite covers **36 events** over northern New York and Vermont, and describes squalls as mesoscale convective systems in **low-CAPE, strong-shear** environments. Its favourable conditions include steep near-surface lapse rates, frontogenetic forcing and low-level moisture [opened] — [Banacos et al., AMS R2O abstract](https://www.weather.gov/media/btv/research/AMS%20R2O%20Conf._Snow%20SquallExtendedAbstract.pdf)
- Median CAPE was below 50 J/kg, yet CAPE was still the best discriminator from the control cases. The SSP multiplies humidity, θe lapse and wind; it is zero when the instability term is negative, and **it contains no lift term** [prior note] — [Banacos et al. 2014](https://www.weather.gov/media/btv/research/Snow%20Squalls%20Forecasting%20and%20Hazard%20Mitigation.pdf)
- A study of 56 squall events at Cheyenne, WY attributed them to shallow upright convection, **symmetric instability, and/or 700-hPa frontogenesis** [extract] — [Capella, CSTAR poster](https://www.ametsoc.org/2021/assets/File/Capella_CSTAR_SNSQ%20.pdf). The same work says the SSP struggles with squalls not driven by convection [prior note]
- An Ohio Valley sounding study found surface-based CAPE generally higher than dendritic-growth-zone CAPE, suggesting surface-based CAPE matters more [extract] — [NWS Wilmington, OH](https://www.weather.gov/media/iln/research/2016_NWA_MKBH.pdf). Event counts conflict: the extract says 43, while the [R2O abstract](https://www.weather.gov/media/btv/research/AMS%20R2O%20Conf._Snow%20SquallExtendedAbstract.pdf) says 47 [opened]
- In a Pennsylvania thesis using GOES products, surface-based squalls had the highest cloud tops and the most ice-phase cloud pixels [extract]. Predictive skill was highest for quasi-linear forced squalls, lower for discrete squalls and absent for streamer bands [prior note] — [Tillman MS thesis](https://meteor.wisc.edu/aosjournal/Volume48/Tillman_MS.pdf)
- Pressure rises of about 5–10 mb in 3 h are typical behind the boundary [extract; the extract did not name which source] — candidate [Banacos et al. 2014](https://www.weather.gov/media/btv/research/Snow%20Squalls%20Forecasting%20and%20Hazard%20Mitigation.pdf)
- Over 80% of multi-vehicle winter pileups occurred between 0900 and 1600 local time, which the authors link to traffic flow and daytime reinvigoration of convection. This counts pileups, not squalls [opened] — [R2O abstract, citing Thompson & Mann 2017](https://www.weather.gov/media/btv/research/AMS%20R2O%20Conf._Snow%20SquallExtendedAbstract.pdf)
- Point duration at visibility ≤0.5 mi is 15–38 min (interquartile range) [prior note] — [Banacos et al. 2014](https://www.weather.gov/media/btv/research/Snow%20Squalls%20Forecasting%20and%20Hazard%20Mitigation.pdf)

### Inferences
- A product-form ingredient model shuts itself off when low-level instability is negative. With a median of −1.5 in the worst-ranked third, those cases need an **additive or separate forcing path**: low-level frontogenesis, isallobaric (pressure-change) convergence, and saturated or symmetric stability above the surface layer.
- HRRR 0–2 km instability may also be wrong rather than truly stable, for example if a shallow cold layer has already arrived. Comparing HRRR 2 m temperature with the station's METAR at issue time would separate the two.
- February and Maine under-forecasting have no direct explanation in these sources. Candidate causes to test: older, deeper snowpack (blowing snow); stronger February sun (daytime convection); beam height in Maine; more frontogenetic, less convective cases.

### Gaps
- No peer-reviewed numbers for band lifetime, or for time from first echo to visibility collapse. The project could measure this itself on development winters.
- No Northeast climatology splitting arctic-front, lake-connected and upslope squalls was found.
- No Northeast case study with an explicitly stable low-level profile was found.

## 3. How badly radar undersees shallow snow, and what other MRMS products add

### Takeaway
Overshoot is real beyond roughly 125 km for 2 km deep snow, but the only MRMS snowfall evaluation found saw no clear dependence of bias on beam height. The MRMS products most worth adding are PrecipRate (small, and the input to the published visibility method) and a static beam-height covariate.

### Cited Findings
- Lake-effect storms near Lake Ontario are typically only about **2 km deep**, and the Montague, NY radar overshoots much of them [extract; covers Brown et al. 2007, Wea. Forecasting 22, 839–852] — candidate [AMS 132209](https://ams.confex.com/ams/pdfpapers/132209.pdf)
- At the 0.5° lowest angle, shallow snowstorms are detected only over the **eastern quarter** of the lake. Simulations found that lowering the scan to 0.2° would raise coverage by about **60%** [extract] — candidate [AMS 103061](https://ams.confex.com/ams/pdfpapers/103061.pdf)
- The Jan 2019 Pennsylvania squalls, about 7–10 kft deep, were missed by two radars for about 90 minutes [prior note] — [O'Brien poster](https://www.weather.gov/media/phi/Meetings/The%20January%2030,%202019%20Northeast%20US%20Snow%20Squall%20Event%20An%20Operational%20Perspective.pdf)
- MRMS quality control **filters echoes weaker than 5 dBZ**, which limits detection of light snow. Bias showed **no clear dependence on beam height** [abstract] — [Wen et al. 2017](https://repository.library.noaa.gov/view/noaa/48300)
- SeamlessHSR uses the next higher tilt where the beam is more than 50% blocked and a weighted mean for 10–50% blockage. Its mosaic favours nearer radars and beams closer to the ground [extract] — [WDTD SHSR guide](https://vlab.noaa.gov/web/wdtd/-/seamless-hybrid-scan-reflectivity-shsr-)
- SeamlessHSRHeight gives the bottom of the SHSR bin, an "optimistic" estimate of how near the ground the data are. It is a diagnostic only [extract] — [WDTD height guide](https://vlab.noaa.gov/web/wdtd/-/height-of-shsr)
- Surface Precipitation Rate takes SHSR as its input and assumes beam-level precipitation equals what reaches the ground [extract] — [WDTD SPR guide](https://vlab.noaa.gov/web/wdtd/-/surface-precipitation-rate-spr-1)

### Inferences
- **Beam height, my arithmetic** (0.5° tilt, 4/3-earth model, above radar level):

  | Range (km) | Beam centre (km) | Lower edge, about 0.0° (km) |
  |---|---|---|
  | 50 | 0.6 | 0.1 |
  | 100 | 1.5 | 0.6 |
  | 150 | 2.6 | 1.3 |
  | 200 | 4.1 | 2.4 |

  The beam centre clears a 2 km deep band at about 125 km and a 3 km deep band at about 163 km. Between those ranges the beam is partly filled, so the echo looks weak rather than absent.
- **Composite versus lowest tilt.** Composite takes the column maximum. For shallow snow it equals the lowest usable tilt, so SHSR is unlikely to reveal hidden bands. Its value is severity: a strong composite with weak SHSR suggests snow aloft that is sublimating, which would fit the "echo arrived, visibility >3 mi" group. This is testable.
- **Weak echo near the noise filter.** Some of the 31 "nothing arriving" onsets may have been below 5 dBZ, not absent. The unfiltered MergedReflectivityComposite could show that on development cases.
- HeightCompositeReflectivity and EchoTop_18 give echo depth, which stands in for how far a band sticks up into the beam.

### Gaps
- No quantitative detection rates were found for Maine, northern New York or Vermont. Compute beam height per station from the nearest radar's distance and elevation.
- Which regional radars now scan below 0.5° was not checked.
- No evaluation of SHSR for shallow snow was found.

## 4. Evidence for other predictors of squall onset

### Takeaway
None has a published, quantified lead-time gain for snow squalls in the sources I reached. Pressure and wind changes and cloud-top cooling have case-study support. ASOS 1-minute data cannot be used live.

### Cited Findings

| Predictor | Evidence found | Source |
|---|---|---|
| Surface pressure, wind, temperature | In the 18 Dec 2019 New York squall the NYS Mesonet recorded a sudden temperature drop, rapid pressure rise and wind increase **during** passage [extract] | [Event storymap](https://storymaps.arcgis.com/stories/8ea932a576b9457984c67bdfac4d93a7) |
| Frontogenesis and pressure-change couplets | Named as key forecaster diagnostics beside the SSP [opened] | [R2O abstract](https://www.weather.gov/media/btv/research/AMS%20R2O%20Conf._Snow%20SquallExtendedAbstract.pdf) |
| GOES cloud-top cooling and glaciation | Rapidly cooling tops in the Day Cloud Phase RGB indicate intensification [extract] | [NESDIS](https://www.nesdis.noaa.gov/news/heres-how-satellite-data-helps-forecasters-issue-snow-squall-alerts), [CIMSS blog](https://cimss.ssec.wisc.edu/satellite-blog/archives/36201) |
| Satellite as warning evidence | Warning criteria accept "radar **or satellite** indication" [opened] | [R2O abstract](https://www.weather.gov/media/btv/research/AMS%20R2O%20Conf._Snow%20SquallExtendedAbstract.pdf) |
| HRRR band placement | Snowband CSI only 0.06–0.14 in the Northeast at exact time; about 0.25 within ±3 h [prior note] | [Radford et al. 2019](https://repository.library.noaa.gov/view/noaa/60360/noaa_60360_DS1.pdf) |
| Snow age and driftability | Affects blowing snow; model fixes gave limited gain [abstract] | [Corrie et al. 2024](https://repository.library.noaa.gov/view/noaa/65901) |

### Inferences
- Most surface signals are recorded as the squall passes, so they help stations **downstream** of the one measuring, not the station itself.
- Station-based frontogenesis and 1–3 h pressure change can be built from METARs already on disk. They address the missing lift term directly and work where radar sees nothing.
- The Day Cloud Phase RGB needs sunlight. Band 13 cooling works at night but cannot separate low cloud from cold snow cover as easily (UNVERIFIED).
- A time-lagged HRRR ensemble can say "bands likely in this area", not which station. That is environment information the model mostly has.

### Gaps
- No squall-specific study of time-lagged HRRR, GLM lightning, or satellite lead time in minutes was found.
- Diurnal forcing evidence is indirect (pileup times only).

## 5. Access, size, latency and gaps for each promising input

### Takeaway
PrecipRate, PrecipFlag, VIL and single-level ZDR/RhoHV are each under about 14 GB for 290 days at three frames per hour. HRRR 15-minute fields are affordable only for one or two variables by byte range. NYS Mesonet data has licence limits that conflict with a public catalogue.

### Cited Findings

**MRMS on AWS** (`s3://noaa-mrms-pds`, anonymous). Key pattern: `CONUS/<Product>_<level>/<YYYYMMDD>/MRMS_<Product>_<level>_<YYYYMMDD>-<HHMMSS>.grib2.gz`. All sizes and delays below come from index listings I opened — [example listing](https://noaa-mrms-pds.s3.amazonaws.com/?list-type=2&prefix=CONUS/PrecipRate_00.00/20240112/&max-keys=1000), [product list](https://noaa-mrms-pds.s3.amazonaws.com/?list-type=2&prefix=CONUS/&delimiter=/&max-keys=1000). Totals are my arithmetic.

| Product | Mean file size (MB) | Delay seen | 290 days | First date |
|---|---|---|---|---|
| PrecipRate_00.00 | 0.24 (2025-01-20), 0.49 (2021-01-15), 0.64 (2024-01-12) | about 160 s | 5–13 GB at 3/h | 2020-10-14 |
| PrecipFlag_00.00 | 0.21–0.23 | 65–95 s | about 5 GB at 3/h | 2020-10-14 |
| SeamlessHSR_00.00 | 1.75–1.98 | about 65–70 s | 36–41 GB at 3/h | 2020-10-14 |
| SeamlessHSRHeight_00.00 | about 15 | about 75 s | 4.5 GB at one **per day**; over 100 GB hourly | 2020-10-14 |
| EchoTop_18_00.50 | 0.57–0.86 | about 90 s | 12–18 GB at 3/h | 2020-10-14 |
| VIL_00.50 | 0.24–0.45 | about 45 s | 5–9 GB at 3/h | 2020-10-14 |
| HeightCompositeReflectivity_00.50 | 1.44 | about 60 s | 10 GB hourly, 30 GB at 3/h | 2020-10-14 |
| MergedZdr_00.50, MergedRhoHV_00.50 | 0.25–0.37 each, 12 files/h | not checked | about 2 GB hourly, per level each | not checked; present 2021-01-15 (both) |
| RadarQualityIndex_00.00 | 0.85 | not checked | 6 GB hourly | not checked |
| Model_WetBulbTemp_00.50 | 16, hourly | not checked | over 110 GB; use HRRR instead | not checked |

- **No KDP product** appears in the MRMS CONUS list. ZDR and RhoHV are there on many height levels [opened] — [product list](https://noaa-mrms-pds.s3.amazonaws.com/?list-type=2&prefix=CONUS/&delimiter=/&max-keys=1000)
- The list also contains `NLDN_CG_001min/005min/015min/030min_AvgDensity` folders. Their date range was not checked [opened] — [product list](https://noaa-mrms-pds.s3.amazonaws.com/?list-type=2&prefix=CONUS/&delimiter=/&max-keys=1000)

**HRRR 15-minute output** (`s3://noaa-hrrr-bdp-pds`, anonymous). Key: `hrrr.YYYYMMDD/conus/hrrr.tHHz.wrfsubhfFF.grib2`, with a `.idx` for byte ranges.
- Whole files are 194–218 MB for f01 and f02, and are present on both 2020-12-15 and 2024-01-12 [opened] — [listing](https://noaa-hrrr-bdp-pds.s3.amazonaws.com/?list-type=2&prefix=hrrr.20201215/conus/hrrr.t12z.wrfsubhf0&max-keys=6)
- Fields per 15-min step include REFC, RETOP, VIL, **VIS**, REFD at 1 km and 4 km, GUST, PRES, 2 m TMP/SPFH/DPT, 10 m wind, PRATE and CSNOW. Sizes on 2024-01-12: REFC 0.48 MB, REFD 1 km 0.33, PRATE 0.08, VIS 1.46, GUST 1.32, PRES 1.52 [opened] — [index file](https://noaa-hrrr-bdp-pds.s3.amazonaws.com/hrrr.20240112/conus/hrrr.t12z.wrfsubhf01.grib2.idx)

**ASOS 1-minute** (NCEI DSI 6405 and 6406; IEM relay at `https://mesonet.agron.iastate.edu/request/asos/1min.phtml`).
- IEM's archive is delayed by **18–36 hours or more**, and some sites go back to 2000 [extract] — [IEM 1-minute page](https://mesonet.agron.iastate.edu/request/asos/1min.phtml)
- Page 1 holds visibility extinction, 2-min mean wind, 5-s peak wind and runway visual range [extract] — [NCEI C00386](https://www.ncei.noaa.gov/metadata/geoportal/rest/metadata/item/gov.noaa.ncdc:C00386/html). NCEI does not edit or correct transmission errors [extract] — [page 1 documentation](https://data.eol.ucar.edu/file/download/54E52267B634D/asos-1min-pg1_documentation.pdf)

**NYS Mesonet**
- 5-minute averages of station pressure, 10 m wind and other variables, as CSV or NetCDF [extract] — [readme](https://data.eol.ucar.edu/file/download/54A5D5544C8D5/NYSM_Readme_Standard.pdf)
- Data are copyrighted, **redistribution needs written consent**, and large requests carry a $300/h labour cost; personal use is free [extract] — [2024 data policy](https://www.nysmesonet.org/documents/NYS_Mesonet_Data_Access_Policy.pdf), [data page](https://nysmesonet.org/about/data)

**GOES band 13 and GLM** (`noaa-goes16`, then `noaa-goes19` from April 2025): about 31 GB for one band-13 CONUS scene per hour; GLM about 61 GB for 10 min per issue hour [prior note] — [GOES-16 listing](https://noaa-goes16.s3.amazonaws.com/?list-type=2&prefix=ABI-L2-CMIPC/2021/015/12/OR_ABI-L2-CMIPC-M6C13&max-keys=50)

### Inferences
- **HRRR totals (my arithmetic).** For the four steps of one lead hour, hourly cycles, 290 days: REFC about 13 GB, VIS about 41 GB. REFC + 1 km REFD + PRATE over two lead hours is about 50 GB. Sizes come from one stormy day, so quiet days should be smaller.
- **Suggested order, by evidence per gigabyte.** The gain column is judgement.

  | Rank | Input | Problem it targets | New data | Expected gain |
  |---|---|---|---|---|
  | 1 | Upstream visibility per band, observed-to-radar extinction ratio | Severity (39% of top false alarms) | None | Largest for severity |
  | 2 | Day/night and gust × fresh-snow terms | Severity; possibly February | None or tiny | Small to medium |
  | 3 | MRMS PrecipRate + pressure → extinction, moved along band motion | Severity | 5–13 GB | Medium |
  | 4 | Station frontogenesis and pressure-change convergence | Stable, low-SSP misses | None | Medium on that subset |
  | 5 | Beam-height covariate, echo top, SHSR minus composite | Undersampled bands; snow aloft | Static, or 12–41 GB | Small |
  | 6 | GOES band 13 cooling | Bands forming nearby | About 31 GB+ | Uncertain; no measured lead time |
  | 7 | HRRR 15-min REFC | Nearby initiation | About 13 GB per lead hour | Small |
  | 8 | ZDR/RhoHV | Crystal type | About 2 GB per level | Uncertain |

- **ASOS 1-minute is for retrospective work only**, such as measuring onset timing or the true minimum visibility in a band. A model input built on it could not run live.
- **NYS Mesonet is a poor fit** for a reusable public catalogue, whatever its value as an input.

### Gaps
- Several listings timed out. SeamlessHSRHeight on 2025-01-20 and VIL on 2021-01-15 returned nothing, and I could not tell a timeout from missing data. Check both before relying on them.
- Size samples cover one to three days per product, and some cover only part of a day.
- Delays come from S3 LastModified on 2024-01-12, not from a live test. HRRR delay was not measured.
- PrecipRate's grid, units and missing-value codes were not checked, nor any MRMS algorithm change between 2020 and 2025 that could shift its values.
- Archive paths for snow depth, snow age and NEXRAD Level II (needed for KDP) were not checked.
- Which variables are on ASOS 1-minute page 2 (pressure, temperature) is UNVERIFIED.
