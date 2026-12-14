# Searching for Planet Nine: what real data says (13–14 Dec 2026)

**Short answer: I did not find Planet Nine, and neither has anyone else.** What I did:
1. I tested the only specific candidate that has been published and **ruled it out** with two independent checks.
2. I tested the clustering of distant orbits, the original reason to propose Planet Nine. In the raw catalogue it looks faded. **After correcting for survey bias, it is still significant among well-determined orbits (p ≈ 0.01).** Rubin's own discoveries can't test it yet (section 4).
3. I mapped **where the planet could still be hiding**, if it exists.

Every number below was computed from public data downloaded in this session. Nothing is simulated. The one synthetic input is Brown & Batygin's published *prediction*, a reference population of 100,000 possible Planet Nine orbits. It is a model output, not an observation, and it is labelled as such throughout.

Reproduce it with: `./fetch_data.sh && python3 phan_orbit.py && python3 etno_clustering.py && python3 p9map.py`. For the bias-corrected tests, run `./fetch_rubin_data.sh && python3 run_bias_tests.py && python3 rubin_model_test.py && python3 bias_figure.py`.

---

## 1. The IRAS/AKARI candidate (Phan et al. 2025, PASA) is not Planet Nine

Phan et al. paired the 1983 IRAS source **F02211-4844** (RA 35.74075°, Dec −48.5125°) with the 2006 AKARI-MUSL source **J0220440-491247** (RA 35.18379°, Dec −49.2135°), 47.5′ apart. They gave no orbit and no predicted current position. I tested the pair two ways.

### (a) No prograde orbit connects the two detections (`phan_orbit.py`)
I solved the two-point (Lambert) problem with the real Earth positions at both epochs. I used heliocentric distances of 300–900 au and IRAS epochs spanning the full co-add window (26 Jun – 1 Sep 1983). For AKARI I used the epoch the paper identifies (26 Dec 2006) and, as an alternative, 26 Jun 2006.

- **Every connecting orbit is retrograde, with inclination 110–119°.** The candidate lies at ecliptic latitude −57.5°, and over 23 years it moved toward *decreasing* ecliptic longitude.
- At 500–600 au the orbit is bound. Beyond about 600–650 au it is **hyperbolic**, meaning not bound to the Sun. The paper's own assumed range is 500–700 au.
- The dynamical Planet Nine is **prograde with inclination about 16°**. The most inclined of the 100,000 reference orbits has inclination 46.8°, and none of them can ever reach ecliptic latitude −57°.

### (b) The 1983 IRAS source has a stationary galaxy counterpart
The IRAS Faint Source Catalog error ellipse is 18″×7″ with its major axis at position angle 79°. Along that axis, **33″ to the east**, sits the extended edge-on spiral galaxy **AllWISE J022301.05−483040.5**, also catalogued as **2MASX J02230106−4830402**.
- It is bright in the mid-infrared: W3 detected at S/N 43 and W4 at S/N 16.
- The density of sources with W4 S/N ≥ 15 is 9 per square degree in the 30′ around the position, so the **chance of one landing that close by accident is about 0.2%** (0.5% at S/N ≥ 10).
- Dusty disk galaxies are classic 60/100 µm IRAS sources. IRAS detected this one at 60 and 100 µm only.

The galaxy is still sitting there in 2010s data, so the 1983 detection is not a moving object.

Two smaller points:
- The AKARI position has no mid-IR source within 85″. That fits a noise or cirrus detection, and nothing confirms it as a real moving object.
- The paper says the parallax over 6 months at 700 au is "roughly 55″". At 700 au it is actually about 10′, which the paper's own introduction states as 10–15′.

**Verdict:** a chance pairing of a background galaxy with an unconfirmed far-IR detection. It is not a planet.

## 2. The orbital-clustering evidence, in today's catalogue (`etno_clustering.py`)
I used every object in JPL's Small-Body Database with semimajor axis a > 150 au and perihelion q > 30 au: 111 objects, including 2026 discoveries. I ran a Rayleigh test on the longitude of perihelion, which asks whether the angles bunch together more than chance would produce.

The detached sample (a > 250 au, q > 40 au), cut by provisional-designation year:

| Discovered by | N | Clustering strength R | p |
|---|---|---|---|
| 2016 | 14 | 0.45 | 0.054 |
| 2020 | 18 | 0.30 | 0.21 |
| 2024 | 21 | 0.18 | 0.52 |
| 2026 | 28 | 0.13 | **0.64** |

For the broader cut (a > 250, q > 30, N = 52), p = 0.87. Using only objects with an observation arc longer than one year (N = 19 to 31), p = 0.19 to 0.37.

**Correction (14 Dec 2026, see section 4):** these raw numbers are misleading. Most of the fade comes from objects with orbit arcs of days to weeks, whose perihelion directions are essentially noise. After correcting for survey bias, the well-determined orbits **still cluster significantly (p ≈ 0.01)**.

## 3. Where Planet Nine could still be (`p9map.py`, `p9_sky_2026.png`)
I took the published Brown & Batygin reference population and propagated it to 2026-12-13. Checked against the published epoch positions, the propagation agrees to about 1′, which is the limit set by the file's 0.01° rounding. I then removed the 56.2% that ZTF ruled out, using the per-object flag published with the data.

Of what remains:
- **48% lies between RA 30° and 120° (2h–8h), Dec −5° to +30°**, in Taurus, Orion, Gemini and Auriga. That band runs into the galactic anticentre, where |b| is about 11–16° at RA 60–120°.
- Typical brightness there is **V ≈ 21.6–21.9**, about 490 au away, around 6 Earth masses.
- A secondary concentration sits at RA 240–300°, Dec −20° to −30°, toward the galactic centre (V ≈ 20–20.4).

Pan-STARRS (Brown et al. 2024; Holman et al. 2025) and DES removed more of this population, bringing the published total excluded to about 78%. Holman et al. report that what survives is "highly concentrated in the galactic plane". Their per-object exclusion flags are not public, so the map shows only the ZTF cut.

**The most useful place to look is the crowded galactic plane, at V ≈ 21–23, around RA 4h–8h and RA 17h–19h.** It is hard because of star crowding, not because of depth. Rubin LSST, which started its survey on 30 Jun 2026, reaches far deeper than V 23, but it covers the northern part of the anticentre band only at the edge of its footprint.

## 4. Bias-corrected clustering test, including Rubin (`bias_test.py`, `run_bias_tests.py`, `rubin_model_test.py`)

**Method.** I followed Brown (2017) and Brown & Batygin (2019, "BB19"). A survey's selection function is inferred from where, and how faint, it detected every distant object. For each test object I keep a, e, i and H fixed and randomize its orientation and orbital phase. Each orientation is weighted by how many of the survey's detections lie in the same sky cell (HEALPix nside 16) at least as faint as the object would appear there. The null hypothesis is that each object draws its perihelion longitude ϖ and orbit pole from its own bias distribution. The statistic is the sample mean of (cos ϖ, sin ϖ, pole_x, pole_y), and its significance comes from the Mahalanobis distance against 20,000 null draws.

**Data.**
- Orbits of all 8,006 objects with a > 30 au and q > 25 au from JPL's Small-Body Database.
- Discovery dates and sites from the MPC TNO and Centaur lists and the discovery flags in the MPC unnumbered-observations file.
- MPC API observations of all 3,557 such objects observed since 2024. These hold **2,716 objects detected by Rubin (X05)** between April 2025 and July 2026, 2,297 of them Rubin discoveries.

**Validation.** Using only objects and discoveries known by the end of 2018, the 12 BB19 objects give a joint **p = 0.0016**; BB19 published 0.002 (99.8%). The result is stable across HEALPix resolutions 8, 16 and 32 and across random seeds.

| Test | N | Observed mean ϖ | Bias-only mean ϖ | p (joint) | p (ϖ) |
|---|---|---|---|---|---|
| **Rubin only**: Rubin discoveries a>250, q>30 vs. Rubin's selection function | 16 | 273° | 239° | 0.19 | 0.21 |
| same, effort-weighted (one tracer per object per month) | 16 | 273° | 234° | 0.08 | 0.07 |
| Rubin, a>250, q>30, arc ≥ 60 d | 8 | 282° | 236° | 0.35 | 0.32 |
| Rubin, a>150, q>30 | 42 | 273° | 244° | 0.35 | 0.14 |
| Rubin, a>230, q>42 (BB19 cut) | 5 | 262° | 232° | 0.83 | 0.72 |
| All surveys, today: a>230, q>42, **arc > 1 yr** | 18 | 27° | 239° | **0.016** | 0.059 |
| All surveys, today: a>250, q>30, **arc > 1 yr** | 31 | 56° | 238° | **0.0085** | 0.031 |
| All surveys, today: a>230, q>42, all arcs | 24 | 356° | 245° | 0.43 | 0.16 |
| All surveys, today: a>250, q>30, all arcs | 52 | 338° | 243° | 0.79 | 0.47 |

**What this means.**
1. **The clustering among well-determined orbits survives bias correction.** The p-value of about 0.01 is somewhat weaker than in 2018 (0.002). Survey bias favours ϖ ≈ 240°, but the well-observed objects sit near ϖ ≈ 30–60°, so the bias correction *strengthens* the case rather than explaining it away. Adding objects whose orbits rest on days to months of data dilutes the signal to nothing. That says those orbits are unreliable, not that the clustering is gone.
2. **Rubin's discoveries so far can't test the cluster.** Only **0.3%** of Rubin's distant-object detections lie at heliocentric ecliptic longitude 18–108°, the cluster direction, against 22% for other surveys. Only 2–4% of the orientations Rubin could have detected put ϖ within ±45° of the fitted cluster centre (63°, κ = 0.70). If the cluster is real, Rubin should have found about 0.8 such objects among its 16; it found 0, which happens 44% of the time even if the cluster is real. The Bayes factor for the clustered model over no clustering is 3.1 for a>250 and 1.3 for a>150. Both are inconclusive. Rubin's objects match Rubin's own selection function (p = 0.08–0.35), consistent with either hypothesis.
3. **Rubin's orbits are also immature.** All 16 have arcs of 13–350 days and JPL condition codes 5–9, and only two have published uncertainties; one is a = 276 ± 300 au. Some of them may not really have a > 250 au.

**When the real test comes.** The cluster direction (ϖ ≈ 60°) is at opposition around October–December. The MPC has almost no Rubin distant-object detections from that season yet: 72 in November 2025 and 18 in December 2025. Rubin's first full autumn of LSST (Oct–Dec 2026), once reported and given one-year arcs, is the first Rubin dataset with real power on this question. Rerun `./fetch_rubin_data.sh && python3 run_bias_tests.py && python3 rubin_model_test.py` then.

**Limitations.**
- The detection-tracer method assumes the survey would detect an ETNO wherever it found other distant objects of comparable brightness. It ignores rate-of-motion cuts; these matter little for objects seen at 30–50 au near perihelion.
- Tracer positions use Keplerian propagation from current osculating elements, which is accurate to well under the 3.7° cell size over these intervals.
- Orbit uncertainties are handled by arc cuts, not by sampling clones, because JPL publishes no covariances for most of the Rubin orbits.

## Bottom line
- Planet Nine has not been found.
- The one published direct candidate does not survive these checks.
- Bias-corrected, the orbital clustering that motivated Planet Nine is **still present among well-determined orbits (p ≈ 0.01)**. Rubin's discoveries so far neither confirm nor refute it, because Rubin has barely looked in the cluster direction yet. Its Oct–Dec 2026 data will.
- If Planet Nine exists, it is most likely faint (V ≈ 21–23) and lost in the galactic plane, mainly in the anticentre direction.

## Sources
- Phan et al. 2025, PASA, arXiv:2504.17288
- Brown & Batygin 2021/2022 (orbit; ZTF search, arXiv:2110.13117); reference population at data.caltech.edu/records/w8rjd-z2291
- Brown, Holman & Batygin 2024, AJ (Pan-STARRS1 search, arXiv:2401.17977)
- Holman et al. 2025 (arXiv:2506.02144)
- Brown 2017, AJ 154, 65 (bias method); Brown & Batygin 2019, AJ 157, 62 (orbital clustering significance)
- Observations: MPC API and MPCAT-OBS unnumbered-observations file; MPC TNO/Centaur lists
- Catalogues: JPL SBDB, IRAS FSC (VizieR II/156A), AllWISE and 2MASS XSC (IRSA)
