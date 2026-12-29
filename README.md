# Reproducing data in "IoT based automated early detection and real time environmental monitoring for poultry farming in developing countries" with a random number generator

**Summary**

- All 180 mean, SEM and SD cells of Table 6 ("Daily environmental data and sensor readings for poultry farm": 12 columns × 15 days of temperature, humidity, dust and ammonia) equal NumPy's legacy generator seeded with 42, one `np.random.uniform(low, high, 15)` call per column, with the printed values cut (truncated) after their last digit.
- The 12 columns come from one stream in order: the four daily means (draws 0–59), the four SEM columns (draws 90–149) and the four SD columns (draws 180–239). The 30-draw gaps match the two parameters Table 6 does not print (methane and light).
- The paper presents Table 6 as field measurements: "These details were recorded every half hour, gathering 48 measurements daily" (4.2) and "The environmental parameters were analyzed, and the results are presented in Table 6" (4.3). No simulation is mentioned.
- Table 8's "Monthly mean of 15 days" values for temperature, humidity, dust and ammonia equal the means of the unrounded generated columns. Table 7 reports other means for the same 15 days. The methane and light bars of Fig 9 (e, f) follow the unprinted draws 60–74 and 75–89 (correlation 0.9998 and 0.9992).

## Paper

Md. Nahidul Alam, Md. Zahid Hasan Buiyan, Ratul Sarker, Imran Hossain, MD. Mehedi Hasan. "IoT based automated early detection and real time environmental monitoring for poultry farming in developing countries". *PLOS One* 21(9): e0356528 (2026). [doi:10.1371/journal.pone.0356528](https://doi.org/10.1371/journal.pone.0356528) · [Europe PMC](https://europepmc.org/article/PMC/PMC13577395)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article at <https://doi.org/10.1371/journal.pone.0356528> and go to Table 6, "Daily environmental data and sensor readings for poultry farm", in section 4.3. The reproduced cells are rows Day 1 to Day 15 of the 12 columns `Temperature Mean (°C)`, `Temperature SEM`, `Temperature SD`, `Humidity Mean (%)`, `Humidity SEM`, `Humidity SD`, `Dust Concentration Mean (mg/m3)`, `Dust Concentration SEM`, `Dust Concentration SD`, `Ammonia Concentration Mean (PPM)`, `Ammonia Concentration SEM` and `Ammonia Concentration SD`. `table6.csv` in this repository is a transcription of the whole of Table 6, all 16 columns, as printed, so you can check it against the article.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/PLOS-One-2026-PMC13577395-10.1371--journal.pone.0356528-poultry-farm-environment.git
   cd PLOS-One-2026-PMC13577395-10.1371--journal.pone.0356528-poultry-farm-environment
   ```
3. **Install.** You need Python 3. The replay uses NumPy's legacy `RandomState` (`np.random.seed`), whose stream has not changed between NumPy versions.
   ```
   pip install -r requirements.txt
   ```
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   NumPy legacy RandomState, np.random.seed(42); np.random.uniform(low, high, 15) per column
     Temperature Mean (°C): 15 of 15
     Temperature SEM: 15 of 15
     Temperature SD: 15 of 15
     Humidity Mean (%): 15 of 15
     Humidity SEM: 15 of 15
     Humidity SD: 15 of 15
     Dust Concentration Mean (mg/m3): 15 of 15
     Dust Concentration SEM: 15 of 15
     Dust Concentration SD: 15 of 15
     Ammonia Concentration Mean (PPM): 15 of 15
     Ammonia Concentration SEM: 15 of 15
     Ammonia Concentration SD: 15 of 15
   largest |published - generated|: 0.0100 (printed values are cut, not rounded)
   180 of 180 Table 6 mean, SEM and SD cells reproduced.
   ```
   Success means the last line reads `180 of 180 ...` and the exit status is 0. The script also writes `compare.csv`, which holds the published value, the exact generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** Paste this into a Python session:
   ```python
   import numpy as np
   np.random.seed(42)
   temperature = np.random.uniform(28, 36, 15)
   humidity = np.random.uniform(60, 80, 15)
   print(temperature[:3])
   print(humidity[:2])
   ```
   Output:
   ```
   [30.99632095 35.60571445 33.85595153]
   [63.6680902  66.08484486]
   ```
   Cut after two decimals, these are Table 6's `Temperature Mean (°C)` for Day 1 (30.99), Day 2 (35.60) and Day 3 (33.85), and `Humidity Mean (%)` for Day 1 (63.66) and Day 2 (66.08).

## Table

Table 6 lists, for each of 15 days, the mean, SEM and SD of temperature, humidity, dust and ammonia, and an "Unsafe Count" for temperature, humidity and dust. The paper describes these as daily summaries of sensor readings:

- "In Fig 8, over 15 days in August, the conditions inside the poultry farms: temperature, humidity, dust density, ammonia, methane, and light concentration were monitored. These details were recorded every half hour, gathering 48 measurements daily, for a total of 720 per month." (4.2. Average daily assessment)
- "The environmental parameters were analyzed, and the results are presented in Table 6. For each parameter, the table provides mean values, SD, SEM, and the number of times the safe limits were exceeded (Unsafe count)." "The relatively low SEM and SD findings for this study are promising." (4.3. Environmental parameter analysis for poultry farm over 15 days)
- "This process was repeated for more than 15 days, and the collected data are also presented in Tables IV, V, and VI." (5. Prototype preparation and validation with the existing model)
- Field site: "Field testing was conducted at a privately owned commercial poultry farm in Bangladesh with the consent of the farm owner." (3.1)
- Data availability: "All relevant data are within the manuscript and its Supporting Information files."

The supporting information is a graphical abstract (S1 Fig) and S1 File, a ZIP with "the complete ESP32 source code for sensor acquisition, actuator control, water flow monitoring, OLED display, and ThingSpeak communication" and a video. Its one source file, `full_update.ino`, contains no random-number call and no data processing.

## Finding

```python
import numpy as np

np.random.seed(42)
days = 15

# Daily means (draws 0-59)
temperature_mean = np.random.uniform(28, 36, days)   # Temperature Mean (°C)
humidity_mean = np.random.uniform(60, 80, days)      # Humidity Mean (%)
dust_mean = np.random.uniform(0, 17, days)           # Dust Concentration Mean (mg/m3)
ammonia_mean = np.random.uniform(0, 8, days)         # Ammonia Concentration Mean (PPM)

# Draws 60-89: two more columns of 15, not printed in Table 6
not_printed_1 = np.random.uniform(0, 1, 2 * days)

# Daily SEM (draws 90-149)
temperature_sem = np.random.uniform(0.1, 1.0, days)  # Temperature SEM
humidity_sem = np.random.uniform(0.5, 2.0, days)     # Humidity SEM
dust_sem = np.random.uniform(0.1, 1.0, days)         # Dust Concentration SEM
ammonia_sem = np.random.uniform(0.1, 0.5, days)      # Ammonia Concentration SEM

# Draws 150-179: two more columns of 15, not printed in Table 6
not_printed_2 = np.random.uniform(0, 1, 2 * days)

# Daily SD (draws 180-239)
temperature_sd = np.random.uniform(0.5, 2.0, days)   # Temperature SD
humidity_sd = np.random.uniform(1.0, 3.0, days)      # Humidity SD
dust_sd = np.random.uniform(0.5, 2.0, days)          # Dust Concentration SD
ammonia_sd = np.random.uniform(0.1, 0.7, days)       # Ammonia Concentration SD

# Table 6 prints each value cut after 2 decimals; Humidity SD on Day 7 (1.168)
# and Ammonia SEM on Day 3 (0.381) are cut after 3
for day in range(days):
    row = [temperature_mean[day], temperature_sem[day], temperature_sd[day],
           humidity_mean[day], humidity_sem[day], humidity_sd[day],
           dust_mean[day], dust_sem[day], dust_sd[day],
           ammonia_mean[day], ammonia_sem[day], ammonia_sd[day]]
    print(f"Day {day + 1}", [np.floor(v * 1000) / 1000 if (day, i) in ((2, 10), (6, 5)) else np.floor(v * 100) / 100 for i, v in enumerate(row)])
```

- **Distributions.** Every column is uniform: means on [28, 36) °C, [60, 80) %, [0, 17) mg/m³ and [0, 8) PPM; SEMs on [0.1, 1.0), [0.5, 2.0), [0.1, 1.0) and [0.1, 0.5); SDs on [0.5, 2.0), [1.0, 3.0), [0.5, 2.0) and [0.1, 0.7).
- **Stream positions.** One stream from seed 42, drawn column by column in the order means, SEMs, SDs (temperature, humidity, dust, ammonia within each group), with 30 unprinted draws after the means and 30 after the SEMs. Draws 60–89 match the Fig 9 methane and light bars (observation 4). The SEM and SD columns are drawn independently of each other and of the means.
- **Printing.** All 180 printed values equal the generated value cut after the printed digits; rounding instead of cutting gives 83 of 180 (observation 1). Two cells are printed with three decimals: Humidity SD on Day 7 (1.168) and Ammonia SEM on Day 3 (0.381). Both are the generated value cut after three decimals.
- **No derived columns.** No Table 6 column is computed from another.
- The paper does not say that any Table 6 value was simulated or generated.

The program prints the 12 columns. "How to reproduce" above shows how to run the full comparison.

## Published vs generated values

The four mean columns and two of the eight SEM/SD columns, all 15 days. Generated values are cut to the printed precision. All 12 columns are in `compare.csv`.

<table>
<tr><th rowspan="2">Day</th><th colspan="2">Temperature Mean (°C)</th><th colspan="2">Humidity Mean (%)</th><th colspan="2">Dust Concentration Mean (mg/m3)</th><th colspan="2">Ammonia Concentration Mean (PPM)</th><th colspan="2">Humidity SD</th><th colspan="2">Ammonia Concentration SEM</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>Day 1</td><td>30.99</td><td>30.99</td><td>63.66</td><td>63.66</td><td>10.32</td><td>10.32</td><td>5.30</td><td>5.30</td><td>1.69</td><td>1.69</td><td>0.22</td><td>0.22</td></tr>
<tr><td>Day 2</td><td>35.60</td><td>35.60</td><td>66.08</td><td>66.08</td><td>2.89</td><td>2.89</td><td>2.49</td><td>2.49</td><td>2.45</td><td>2.45</td><td>0.30</td><td>0.30</td></tr>
<tr><td>Day 3</td><td>33.85</td><td>33.85</td><td>70.49</td><td>70.49</td><td>1.10</td><td>1.10</td><td>4.16</td><td>4.16</td><td>2.79</td><td>2.79</td><td>0.381</td><td>0.381</td></tr>
<tr><td>Day 4</td><td>32.78</td><td>32.78</td><td>68.63</td><td>68.63</td><td>16.13</td><td>16.13</td><td>4.37</td><td>4.37</td><td>2.77</td><td>2.77</td><td>0.24</td><td>0.24</td></tr>
<tr><td>Day 5</td><td>29.24</td><td>29.24</td><td>65.82</td><td>65.82</td><td>16.41</td><td>16.41</td><td>1.47</td><td>1.47</td><td>2.55</td><td>2.55</td><td>0.48</td><td>0.48</td></tr>
<tr><td>Day 6</td><td>29.24</td><td>29.24</td><td>72.23</td><td>72.23</td><td>13.74</td><td>13.74</td><td>7.75</td><td>7.75</td><td>2.28</td><td>2.28</td><td>0.48</td><td>0.48</td></tr>
<tr><td>Day 7</td><td>28.46</td><td>28.46</td><td>62.78</td><td>62.78</td><td>5.17</td><td>5.17</td><td>6.20</td><td>6.20</td><td>1.168</td><td>1.168</td><td>0.20</td><td>0.20</td></tr>
<tr><td>Day 8</td><td>34.92</td><td>34.92</td><td>65.84</td><td>65.84</td><td>1.66</td><td>1.66</td><td>7.51</td><td>7.51</td><td>1.32</td><td>1.32</td><td>0.29</td><td>0.29</td></tr>
<tr><td>Day 9</td><td>32.80</td><td>32.80</td><td>67.32</td><td>67.32</td><td>11.63</td><td>11.63</td><td>7.15</td><td>7.15</td><td>2.79</td><td>2.79</td><td>0.22</td><td>0.22</td></tr>
<tr><td>Day 10</td><td>33.66</td><td>33.66</td><td>69.12</td><td>69.12</td><td>7.48</td><td>7.48</td><td>4.78</td><td>4.78</td><td>2.21</td><td>2.21</td><td>0.21</td><td>0.21</td></tr>
<tr><td>Day 11</td><td>28.16</td><td>28.16</td><td>75.70</td><td>75.70</td><td>2.07</td><td>2.07</td><td>7.37</td><td>7.37</td><td>1.01</td><td>1.01</td><td>0.11</td><td>0.11</td></tr>
<tr><td>Day 12</td><td>35.75</td><td>35.75</td><td>63.99</td><td>63.99</td><td>8.41</td><td>8.41</td><td>0.70</td><td>0.70</td><td>1.20</td><td>1.20</td><td>0.34</td><td>0.34</td></tr>
<tr><td>Day 13</td><td>34.65</td><td>34.65</td><td>70.28</td><td>70.28</td><td>0.58</td><td>0.58</td><td>1.56</td><td>1.56</td><td>2.32</td><td>2.32</td><td>0.30</td><td>0.30</td></tr>
<tr><td>Day 14</td><td>29.69</td><td>29.69</td><td>71.84</td><td>71.84</td><td>15.45</td><td>15.45</td><td>0.36</td><td>0.36</td><td>1.01</td><td>1.01</td><td>0.12</td><td>0.12</td></tr>
<tr><td>Day 15</td><td>29.45</td><td>29.45</td><td>60.92</td><td>60.92</td><td>4.39</td><td>4.39</td><td>2.60</td><td>2.60</td><td>1.32</td><td>1.32</td><td>0.21</td><td>0.21</td></tr>
</table>

## Figure 9 compared with Table 6

Fig 9 ("Environmental factors in a poultry farm over 15 days temperature, humidity, dust, ammonia, methane, and light concentrations") is a raster image of six bar charts of the daily means. `make_overlays.py` reads the image from the article PDF and measures each bar's top. It converts the height to axis units using each panel's 0 tick and its highest labelled tick, without fitting anything to the data.

| panel | bars | Table 6 values | bars within 2 pixels of Table 6 | 1 pixel = | bar − table: mean (range) |
|---|---|---|---|---|---|
| 9a temperature (°C) | 15 | 15 | 7 | 0.153 | +0.22 (−0.33 to +0.68) |
| 9b humidity (%) | 15 | 15 | 0 | 0.299 | −3.19 (−3.88 to −1.75) |
| 9c dust (mg/m³) | 14 | 15 | 7 | 0.067 | +0.07 (−0.65 to +0.64) |
| 9d ammonia (PPM) | 15 | 15 | 8 | 0.034 | −0.07 (−0.28 to +0.21) |
| 9e methane (PPM) | 14 | none | n/a | 0.031 | correlation with draws 60–74: 0.9998 |
| 9f light (lux) | 15 | none | n/a | 0.272 | correlation with draws 75–89: 0.9992 |

- **9a, 9c, 9d** show the Table 6 means in the same day order, with the same rises and falls. Individual bars differ from the table by up to 0.68 °C, 0.65 mg/m³ and 0.28 PPM, which is several pixels.
- **9b** bars all sit lower than Table 6, by 1.75 to 3.88 % (mean 3.19). The five red bars (Days 3, 6, 11, 13, 14) are the days whose Table 6 mean is above 70 %. Four of them (Days 3, 6, 13 and 14) are drawn below 70 %; only Day 11 reaches above it.
- **9c** has 14 bars (Days 1–14). Table 6 also has a Day 15 dust mean (4.39).
- **9e, 9f** have no table values. Their bar heights follow the unprinted draws 60–74 and 75–89 in order (observation 4). In 9e no bar was found for Day 13, where the bar is close to zero.

## Figure overlays

Red dashes outlined in black mark the Table 6 mean (reproduced by the generator) for each day of panels (a)–(d). Panels (e) and (f) are left unmarked because no table prints their values.

![Fig. 9: published, and with the Table 6 values drawn on top](overlays/figure_9_overlay.png)

Fig. 9 of Alam et al. 2026 (CC BY 4.0), with the Table 6 values drawn on top.

## Supporting observations

`python checks.py` prints these:

1. **Cut, not rounded.** All 180 cells equal the generated value cut after the printed digits. Rounding would reproduce 83.
2. **Table 8 equals the generated means.** The Table 8 monthly means (31.96 °C, 67.65 %, 7.83 mg/m³, 4.26 ppm) equal the means of the unrounded generated columns: 31.9565, 67.6526, 7.8341 and 4.2558. The means of the printed Table 6 values are 31.9493 and 4.2513 for temperature and ammonia, which round to 31.95 and 4.25. Table 7 gives 32.71, 67.23, 5.33 and 4.89 as the means of the same 15 days.
3. **Table 8 methane and light.** Table 8's methane value, "3.35 ppm", equals the mean of 7 × draws 60–74 (3.3472). Its light value, "37.63 lux", equals the mean of 7 + 63 × draws 75–89; (7, 63) is the only integer pair in the range searched. Each is a single number and is not counted as reproduced.
4. **Fig 9 (e, f).** The methane bars follow draws 60–74 (correlation 0.9998, line −0.06 + 6.81 × draw). The light bars follow draws 75–89 (correlation 0.9992, line 3.81 + 66.57 × draw).
5. **Fig 9 (a–d)** are compared with Table 6 in the table above.
6. **Table 7 counts.** Table 7's "No. of Values Outside Safe Range" equals the number of Table 6 daily means above its "Maximum Allowable Limit": humidity 5 (Days 3, 6, 11, 13, 14), dust 3 (Days 4, 5, 14) and temperature 0. In Fig 9, panel (b) is red on the same 5 humidity days, (c) on dust Days 4 and 5, and (f) on light Days 6 and 14. Table 7 reports 2 light values out of range.
7. **SEM and SD are inconsistent.** With "48 measurements daily", SD/SEM should be √48 ≈ 6.93 every day. In Table 6, (SD/SEM)² ranges from 0.13 to 216.1, and SEM is larger than SD on 1 (temperature), 4 (humidity), 1 (dust) and 5 (ammonia) of the 15 days.
8. **Unsafe counts disagree with Table 7.** Table 6's temperature "Unsafe Count" totals 120 over 15 days and is non-zero on 14 of them, while Table 7 reports 0 % of temperature values outside the safe range.
9. **Table 5 against Table 4** (sensor validation, not matched by the screen). For example, the UT333s temperature and humidity summaries in Table 5 match Table 4. The UNI-T UT383 lux column does not: Table 5 gives mean 48.06 and maximum 93, while Table 4 gives 48.200 and 98.
10. **Unsafe counts against the seed-42 stream.** The best temperature or humidity match of each kind is 6 of 15 values (randint, Poisson, binomial) or 7 of 15 (floor-uniform).

## Not explained

- **The three "Unsafe Count" columns** of Table 6 are not reproduced. Observation 10 tests them against the seed-42 stream as `randint(0, high)` at every 32-bit word offset from 0 to 1,399 (high 1–40), as `floor(lo + (hi − lo) u)` at every draw offset from 0 to 784, and as Poisson and binomial(48, p) draws at every draw offset from 0 to 449. The best candidate of each kind matches 6 or 7 of the 15 values. The `rngdetect` screen of the three columns (every generator and seed of its main index, without `--deep`) found no match; its output is in `screen/unsafe_counts/`. These counts may come from another source.
- **Draws 150–179** (two 15-value columns between the SEMs and the SDs) appear in no table. They would fit methane and light SEMs, which Table 6 does not print.
- **Table 7** (means, medians, ranges, SDs) matches neither Table 6 nor Table 8, apart from its counts (observation 6). It was not reproduced.
- **Fig 9 bar heights** track Table 6 but differ by several pixels, and the humidity panel sits about 3 % lower. These bars may have been drawn from other values of the same kind.

## Open checks

- Look for an earlier version of this work (a thesis or preprint by the same authors). None was searched for.
- The authors' GitHub repository named in S1 File was not opened. Only the copy in the S1 File ZIP was read.
- Fig 8 (box plots) was not compared with Table 6.

## Status

- Found with `rngdetect` version 0.6.1 (Europe PMC table screen, 2026-12-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table 6 | `np.random.seed(42)`, then `28 + 8 * np.random.random_sample(15)` | `rng(42)`, then `28 + 8 * rand(15, 1)` | 0–14 | 15 of 15 |
| F1B2 | Table 6 | `np.random.seed(42)`, then `0.1 + 0.9 * np.random.random_sample(105)` | `rng(42)`, then `0.1 + 0.9 * rand(105, 1)` | 90–104 | 15 of 15 |
| F1B3 | Table 6 | `np.random.seed(42)`, then `0.5 + 1.5 * np.random.random_sample(195)` | `rng(42)`, then `0.5 + 1.5 * rand(195, 1)` | 180–194 | 15 of 15 |
| F1B4 | Table 6 | `np.random.seed(42)`, then `60 + 20 * np.random.random_sample(30)` | `rng(42)`, then `60 + 20 * rand(30, 1)` | 15–29 | 15 of 15 |
| F1B5 | Table 6 | `np.random.seed(42)`, then `0.5 + 1.5 * np.random.random_sample(120)` | `rng(42)`, then `0.5 + 1.5 * rand(120, 1)` | 105–119 | 15 of 15 |
| F1B6 | Table 6 | `np.random.seed(42)`, then `0 + 17 * np.random.random_sample(45)` | `rng(42)`, then `0 + 17 * rand(45, 1)` | 30–44 | 15 of 15 |
| F1B7 | Table 6 | `np.random.seed(42)`, then `0.1 + 0.9 * np.random.random_sample(135)` | `rng(42)`, then `0.1 + 0.9 * rand(135, 1)` | 120–134 | 15 of 15 |
| F1B8 | Table 6 | `np.random.seed(42)`, then `0.5 + 1.5 * np.random.random_sample(225)` | `rng(42)`, then `0.5 + 1.5 * rand(225, 1)` | 210–224 | 15 of 15 |
| F1B9 | Table 6 | `np.random.seed(42)`, then `0 + 8 * np.random.random_sample(60)` | `rng(42)`, then `0 + 8 * rand(60, 1)` | 45–59 | 15 of 15 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `table6.csv` | Table 6 transcribed from the article, all columns as printed |
| `replay.py` | regenerates the 12 mean/SEM/SD columns and compares every cell; writes `compare.csv` |
| `compare.csv` | published, generated (exact) and diff for each of the 180 cells |
| `checks.py` | consistency checks with Tables 4, 5, 7, 8 and Fig 9 |
| `make_overlays.py` | measures the Fig 9 bars, writes `fig9_bar_heights.csv`, `figure_comparison.csv` and the overlay |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `fig9_bar_heights.csv` | each Fig 9 bar's height and colour read off the figure, with the Table 6 value or stream draw |
| `figure_comparison.csv` | per-panel comparison of Fig 9 with Table 6 |
| `overlays/figure_9_overlay.png` | Fig 9 as published and with Table 6 drawn on top |
| `screen/` | `rngdetect` screen of the Unsafe Count columns |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "The author(s) received no specific funding for this work."
