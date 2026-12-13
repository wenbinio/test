# Searching for Planet Nine: what real data says as of 13 Dec 2026

**Short answer: I did not find Planet Nine, and neither has anyone else.** What I did:
1. I tested the only specific candidate that has been published and **ruled it out** with two independent checks.
2. I measured that the clustering of distant orbits, the original reason to propose Planet Nine, **is no longer statistically significant in today's raw catalogue**.
3. I mapped **where the planet could still be hiding**, if it exists.

Every number below was computed from public data downloaded in this session. Nothing is simulated. The one synthetic input is Brown & Batygin's published *prediction*, a reference population of 100,000 possible Planet Nine orbits. It is a model output, not an observation, and it is labelled as such throughout.

Reproduce it with: `./fetch_data.sh && python3 phan_orbit.py && python3 etno_clustering.py && python3 p9map.py`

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

**Caveat:** these are raw statistics with **no survey-bias correction**. New discoveries come from surveys with their own pointing biases, and several 2026 orbits rest on arcs of only weeks. Rigorous tests model each survey's selection function, as Napier et al. 2021 and Brown & Batygin did. Even so, the direction is clear: the raw signal has weakened steadily as the sample grew. 2023 KQ14 ("Ammonite") and 2017 OF201 are two of the off-cluster objects.

## 3. Where Planet Nine could still be (`p9map.py`, `p9_sky_2026.png`)
I took the published Brown & Batygin reference population and propagated it to 2026-12-13. Checked against the published epoch positions, the propagation agrees to about 1′, which is the limit set by the file's 0.01° rounding. I then removed the 56.2% that ZTF ruled out, using the per-object flag published with the data.

Of what remains:
- **48% lies between RA 30° and 120° (2h–8h), Dec −5° to +30°**, in Taurus, Orion, Gemini and Auriga. That band runs into the galactic anticentre, where |b| is about 11–16° at RA 60–120°.
- Typical brightness there is **V ≈ 21.6–21.9**, about 490 au away, around 6 Earth masses.
- A secondary concentration sits at RA 240–300°, Dec −20° to −30°, toward the galactic centre (V ≈ 20–20.4).

Pan-STARRS (Brown et al. 2024; Holman et al. 2025) and DES removed more of this population, bringing the published total excluded to about 78%. Holman et al. report that what survives is "highly concentrated in the galactic plane". Their per-object exclusion flags are not public, so the map shows only the ZTF cut.

**The most useful place to look is the crowded galactic plane, at V ≈ 21–23, around RA 4h–8h and RA 17h–19h.** It is hard because of star crowding, not because of depth. Rubin LSST, which started its survey on 30 Jun 2026, reaches far deeper than V 23, but it covers the northern part of the anticentre band only at the edge of its footprint.

## Bottom line
- Planet Nine has not been found.
- The one published direct candidate does not survive these checks.
- In raw terms, the clustering that motivated the hypothesis has faded as the catalogue grew. A bias-corrected analysis is the proper test.
- If Planet Nine exists, it is most likely faint (V ≈ 21–23) and lost in the galactic plane, mainly in the anticentre direction.

## Sources
- Phan et al. 2025, PASA, arXiv:2504.17288
- Brown & Batygin 2021/2022 (orbit; ZTF search, arXiv:2110.13117); reference population at data.caltech.edu/records/w8rjd-z2291
- Brown, Holman & Batygin 2024, AJ (Pan-STARRS1 search, arXiv:2401.17977)
- Holman et al. 2025 (arXiv:2506.02144)
- Catalogues: JPL SBDB, IRAS FSC (VizieR II/156A), AllWISE and 2MASS XSC (IRSA)
