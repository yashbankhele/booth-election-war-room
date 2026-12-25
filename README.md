# Booth-Level Election War Room

**196-Ambegaon Assembly Constituency, Pune District — Maharashtra Legislative Assembly Election 2024**

A booth-level political data analysis project built from the official **Form 20 Final Result Sheet**. It classifies all 346 polling stations into strong, lean and swing booths, ranks the 20 priority booths where campaign effort matters most, and presents everything in a Streamlit dashboard and a 5-page PDF report.

![Booth classification](outputs/charts/02_booth_classification.png)

## Headline finding

Devdatta Jayvantrao Nikam (NCP-SP) won **more booths** than the winner — **173 booths vs Dilip Walse Patil's (NCP) 170**, with 2 booths exactly tied. Dilip Walse Patil still won the seat by **1,523 votes** because where he won, he won bigger (average winning margin ≈113 votes in booths he led vs ≈101 for Devdatta Nikam). In a seat this close, booth-level margins — not booth count — decide the result.

## Key findings

- **119 of 345 booths** with votes recorded (34%) were swing booths, decided by a lead under 10%. They account for **79,356 votes polled — 36%** of the constituency total.
- **185 booths (54%)** were decided by fewer than 100 votes; **103 booths** by fewer than 50 votes.
- Dilip Walse Patil had more **strong booths (73 vs 56)**; Devdatta Nikam had more **lean booths (51 vs 46)**. The winner's base was deeper, the challenger's support broader but thinner.
- Votes for all other candidates totalled **9,105** — about six times the winning margin. NOTA alone took **1,157 votes**, close to the 1,523-vote margin.
- **Postal ballots mattered:** EVM margin was 1,661 votes, but postal ballots favoured Devdatta Nikam by 138 (931 vs 793), cutting the final margin to 1,523.
- Booth **283** is listed in Form 20 with zero votes in every column. It is flagged as "No votes recorded" and excluded from classification.
- Context: Ambegaon's winning margin collapsed from **35.44% (2019)** to **0.69% (2024)** after the NCP split turned the contest into NCP vs NCP-SP. Winner vote share fell from 66.94% to 48.29%; turnout was 70.67%.

## What is in this project

| Output | Location |
|---|---|
| Streamlit dashboard | `app.py` |
| 5-page PDF report | `reports/Ambegaon_Booth_Level_Report_2024.pdf` |
| Booth-wise dataset (346 polling stations) | `data/processed/booth_results_2024.csv` |
| Booth classification with metrics | `data/processed/booth_classification_2024.csv` |
| Top 20 priority booths | `data/processed/priority_booths_top20.csv` |
| Closest 20 booths | `data/processed/closest_booths_top20.csv` |
| Candidate summary (EVM + postal) | `data/processed/candidate_summary_2024.csv` |
| Constituency trend 2014–2024 | `data/processed/constituency_trend_2014_2024.csv` |
| Excel workbook (all tables, filters on) | `data/processed/ambegaon_booth_analysis_2024.xlsx` |
| Charts | `outputs/charts/` |
| Exploration notebook | `notebooks/01_booth_exploration.ipynb` |
| Interview preparation notes | `INTERVIEW_PREP.md` |

## How to run

```bash
pip install -r requirements.txt

# 1. Extract booth data from the official Form 20 PDF (validates every row)
python src/extract_form20.py

# 2. Build classification, priority list, charts, Excel and summary
python src/analysis.py

# 3. Generate the PDF report
python src/make_report.py

# 4. Launch the dashboard
streamlit run app.py
```

## Methodology

**Data sources**
- Booth-wise 2024 votes: official Form 20 Final Result Sheet for 196-Ambegaon (Returning Officer, dated 23-11-2024), published by the District Pune administration on [pune.gov.in](https://pune.gov.in/en/document-category/assembly-election-form-20/page/3/).
- 2014 and 2019 constituency results: Election Commission of India statistical reports.
- Total electors 2024: 3,14,885 as printed in Form 20.

**Validation**
- Every booth row is checked arithmetically: candidate votes sum to total valid votes, and valid + rejected + NOTA equals total votes polled. All 346 rows pass.
- Extracted column totals match the official EVM totals printed in Form 20 exactly for all 11 candidates, total valid votes (2,19,585) and NOTA (1,146). The extraction script raises an error if they ever stop matching.
- Postal ballots (1,905) are not booth-wise and are added only at constituency level: EVM margin 1,661 − postal deficit 138 = declared margin 1,523.

**Definitions**
- `lead_votes` = Dilip Walse Patil votes − Devdatta Nikam votes at the booth.
- `lead_pct` = lead_votes / total valid candidate votes × 100.
- **Strong** booth: |lead_pct| ≥ 20 · **Lean**: 10–20 · **Swing / Competitive**: |lead_pct| < 10.
- **Priority score** (0–100) = 60% closeness of contest + 40% booth size (votes polled percentile). Top-ranked booth 292 polled 1,109 votes with a lead of just −9; five voters switching sides would flip it.
- `switchers_to_flip` = floor(|lead_votes| / 2) + 1.
- Vote share % uses valid candidate votes (excluding NOTA) as the denominator; turnout % = votes polled including NOTA, excluding rejected, divided by electors.

**Limitations**
- Form 20 does not contain booth-wise electors, so booth-level turnout % is **not** calculated. Booth size is measured by votes polled. No numbers are invented.
- Polling-station names/villages are not printed in Form 20, so this version analyses booth numbers. Village-level mapping using the official polling-station list is the next extension.
- A 2019 booth-level comparison is deliberately not included: booth numbers and locations change between elections, and matching them without the polling-station list would create false precision. Party-level comparison across 2019–2024 is also affected by the NCP split.
- Only aggregate booth data is used. No individual voter data is collected or inferred.

## Tech stack

Python · Pandas · NumPy · Matplotlib · Plotly · Streamlit · OpenPyXL · pdfplumber (with pdftotext fallback)

## Possible extensions

1. Join the official polling-station list to map booth numbers to villages, then aggregate strong/swing villages.
2. Add booth-wise electors from the electoral roll summary to compute real booth turnout % and a turnout-opportunity score.
3. Repeat the same pipeline for neighbouring constituencies (Junnar, Khed Alandi, Shirur) — the extraction script is constituency-agnostic apart from the candidate column list.
4. Add a survey-analysis module: weighting by age/gender/area, margin of error and cross-tabs.
