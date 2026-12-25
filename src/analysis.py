"""
Booth-level analysis for 196-Ambegaon, Maharashtra Assembly Election 2024.

Focal candidate: Dilip Dattatray Walse Patil (NCP), the 2024 winner.
Main challenger: Devdatta Jayvantrao Nikam (NCP-SP).
Final margin was only 1,523 votes, so booth-level classification is where
the real campaign insight sits.

Definitions (kept transparent on purpose):
- lead_votes  = Dilip votes - Devdatta votes at the booth
- lead_pct    = lead_votes / total valid candidate votes at the booth * 100
- Strong booth      : |lead_pct| >= 20
- Lean booth        : 10 <= |lead_pct| < 20
- Swing/Competitive : |lead_pct| < 10
- Priority score (0-100) for swing booths:
    60% weight on closeness of the contest,
    40% weight on booth size (votes polled percentile).
  Booth-wise electors are not in Form 20, so booth size is measured by
  votes polled. No turnout percentage is invented at booth level.
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED = BASE_DIR / "data" / "processed"
CHARTS = BASE_DIR / "outputs" / "charts"

FOCAL = "dilip_walse_patil"
CHALLENGER = "devdatta_jayvantrao_nikam"
FOCAL_NAME = "Dilip Walse Patil (NCP)"
CHALLENGER_NAME = "Devdatta Nikam (NCP-SP)"

CANDIDATE_COLUMNS = [
    "indore_sunil_kondaji", "dilip_walse_patil", "devdatta_jayvantrao_nikam",
    "gholap_patil_dipak_dattaram", "dipak_rajkumar_panchmukh",
    "devdatta_shivajirao_nikam", "nikam_laxman_mahadu",
    "nivrutti_tukaram_gawade", "wagh_sandip_shankar",
    "sheetal_sanjay_bharmal", "surekha_anil_nighot",
]

CANDIDATE_LABELS = {
    "indore_sunil_kondaji": ("Indore Sunil Kondaji", "MNS"),
    "dilip_walse_patil": ("Dilip Dattatray Walse Patil", "NCP"),
    "devdatta_jayvantrao_nikam": ("Devdatta Jayvantrao Nikam", "NCP-SP"),
    "gholap_patil_dipak_dattaram": ("Gholap Patil Dipak Dattaram", "Hindustan Jansewa Paksh"),
    "dipak_rajkumar_panchmukh": ("Dipak Rajkumar Panchmukh", "VBA"),
    "devdatta_shivajirao_nikam": ("Devdatta Shivajirao Nikam", "Bhartiya Dharmanirpeksha Party"),
    "nikam_laxman_mahadu": ("Nikam Laxman Mahadu", "Independent"),
    "nivrutti_tukaram_gawade": ("Nivrutti Tukaram Gawade", "Independent"),
    "wagh_sandip_shankar": ("Wagh Sandip Shankar", "Independent"),
    "sheetal_sanjay_bharmal": ("Sheetal Sanjay Bharmal", "Independent"),
    "surekha_anil_nighot": ("Surekha Anil Nighot", "Independent"),
}

# Postal ballot votes printed in Form 20 (not booth-wise).
POSTAL_VOTES = {
    "indore_sunil_kondaji": 13, "dilip_walse_patil": 793,
    "devdatta_jayvantrao_nikam": 931, "gholap_patil_dipak_dattaram": 2,
    "dipak_rajkumar_panchmukh": 9, "devdatta_shivajirao_nikam": 10,
    "nikam_laxman_mahadu": 2, "nivrutti_tukaram_gawade": 1,
    "wagh_sandip_shankar": 3, "sheetal_sanjay_bharmal": 6,
    "surekha_anil_nighot": 3,
}
POSTAL_NOTA = 11
TOTAL_ELECTORS_2024 = 314885

# Constituency-level history from ECI statistical reports.
# vote_share_pct uses valid candidate votes (excluding NOTA) as denominator.
# turnout_pct = votes polled (including NOTA, excluding rejected) / electors.
TREND = pd.DataFrame([
    {"year": 2014, "winner": "Dilip Walse Patil", "winner_party": "NCP",
     "winner_votes": 120235, "runner_up": "Arun Govindrao Gire", "runner_up_party": "Shiv Sena",
     "runner_up_votes": 62081, "margin_votes": 58154, "margin_pct": 30.25,
     "winner_share_pct": 62.54, "electors": 270133, "turnout_pct": 71.76, "nota_votes": 1300},
    {"year": 2019, "winner": "Dilip Walse Patil", "winner_party": "NCP",
     "winner_votes": 126120, "runner_up": "Bankhele Rajaram Bhivsen", "runner_up_party": "Shiv Sena",
     "runner_up_votes": 59345, "margin_votes": 66775, "margin_pct": 35.44,
     "winner_share_pct": 66.94, "electors": 284182, "turnout_pct": 66.91, "nota_votes": 1616},
    {"year": 2024, "winner": "Dilip Walse Patil", "winner_party": "NCP",
     "winner_votes": 106888, "runner_up": "Devdatta Jayvantrao Nikam", "runner_up_party": "NCP-SP",
     "runner_up_votes": 105365, "margin_votes": 1523, "margin_pct": 0.69,
     "winner_share_pct": 48.29, "electors": 314885, "turnout_pct": 70.67, "nota_votes": 1157},
])

COLORS = {"focal": "#2563EB", "challenger": "#D90429", "swing": "#F59E0B",
          "ink": "#111111", "muted": "#6B7280"}


def classify(lead_pct: float) -> str:
    if pd.isna(lead_pct):
        return "No votes recorded"
    if lead_pct >= 20:
        return "Strong - Dilip"
    if lead_pct >= 10:
        return "Lean - Dilip"
    if lead_pct > -10:
        return "Swing / Competitive"
    if lead_pct > -20:
        return "Lean - Devdatta"
    return "Strong - Devdatta"


def build_booth_table(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["dilip_share_pct"] = out[FOCAL] / out["total_valid_votes"] * 100
    out["devdatta_share_pct"] = out[CHALLENGER] / out["total_valid_votes"] * 100
    out["lead_votes"] = out[FOCAL] - out[CHALLENGER]
    out["lead_pct"] = out["lead_votes"] / out["total_valid_votes"] * 100
    out["booth_winner"] = np.where(
        out["total_votes_polled"] == 0, "No votes recorded",
        np.where(out["lead_votes"] > 0, FOCAL_NAME,
                 np.where(out["lead_votes"] < 0, CHALLENGER_NAME, "Tied")),
    )
    out["margin_votes_top2"] = out["lead_votes"].abs()
    out["others_votes"] = out["total_valid_votes"] - out[FOCAL] - out[CHALLENGER]
    out["others_share_pct"] = out["others_votes"] / out["total_valid_votes"] * 100
    out["nota_share_pct"] = out["nota_votes"] / out["total_votes_polled"] * 100
    out["classification"] = out["lead_pct"].apply(classify)
    # Voters who would need to switch sides to flip the booth.
    out["switchers_to_flip"] = out["margin_votes_top2"] // 2 + 1

    # Priority score: closeness (60) + booth size percentile (40).
    closeness = (1 - out["lead_pct"].abs().clip(upper=10) / 10) * 60
    size_pct = out["total_votes_polled"].rank(pct=True) * 40
    out["priority_score"] = (closeness + size_pct).round(1)
    out.loc[out["total_votes_polled"] == 0, "priority_score"] = 0
    return out


def candidate_summary(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for col in CANDIDATE_COLUMNS:
        name, party = CANDIDATE_LABELS[col]
        evm = int(df[col].sum())
        postal = POSTAL_VOTES[col]
        rows.append({"candidate": name, "party": party, "evm_votes": evm,
                     "postal_votes": postal, "total_votes": evm + postal})
    summary = pd.DataFrame(rows).sort_values("total_votes", ascending=False)
    total_valid = summary["total_votes"].sum()
    summary["vote_share_pct"] = (summary["total_votes"] / total_valid * 100).round(2)
    return summary.reset_index(drop=True)


def make_charts(booths: pd.DataFrame) -> None:
    CHARTS.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": "#D1D5DB",
                         "axes.grid": True, "grid.color": "#E5E7EB", "grid.linewidth": 0.6})

    # 1. Constituency trend 2014-2024
    fig, ax = plt.subplots(figsize=(8, 4.2))
    x = np.arange(len(TREND)); width = 0.36
    ax.bar(x - width/2, TREND["winner_share_pct"], width,
           color=COLORS["focal"], alpha=0.9, label="Winner vote share %")
    ax.bar(x + width/2, TREND["margin_pct"], width,
           color=COLORS["swing"], alpha=0.95, label="Margin %")
    ax.set_xticks(x, TREND["year"].astype(str))
    for i, (_, r) in enumerate(TREND.iterrows()):
        ax.text(i - width/2, r["winner_share_pct"] + 1.2, f"{r['winner_share_pct']:.1f}%",
                ha="center", fontsize=9, color=COLORS["ink"])
        ax.text(i + width/2, r["margin_pct"] + 1.2, f"{r['margin_pct']:.2f}%",
                ha="center", fontsize=9, color=COLORS["ink"])
    ax.set_title("Ambegaon: from safe seat to 1,523-vote margin", fontsize=12, weight="bold")
    ax.set_ylabel("% of valid candidate votes")
    ax.set_ylim(0, 78)
    ax.legend(frameon=False)
    fig.tight_layout(); fig.savefig(CHARTS / "01_constituency_trend.png", dpi=200); plt.close(fig)

    # 2. Booth classification
    order = ["Strong - Dilip", "Lean - Dilip", "Swing / Competitive",
             "Lean - Devdatta", "Strong - Devdatta"]
    counts = booths["classification"].value_counts().reindex(order).fillna(0)
    bar_colors = ["#1D4ED8", "#93C5FD", COLORS["swing"], "#FCA5A5", "#B91C1C"]
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    bars = ax.barh(order[::-1], counts.values[::-1], color=bar_colors[::-1])
    for bar, value in zip(bars, counts.values[::-1]):
        ax.text(value + 1.5, bar.get_y() + bar.get_height() / 2, f"{int(value)} booths",
                va="center", fontsize=9)
    ax.set_xlim(0, counts.max() * 1.22)
    ax.set_title("Booth classification by lead % (2024, 345 booths with votes)",
                 fontsize=12, weight="bold")
    ax.set_xlabel("Number of booths")
    fig.tight_layout(); fig.savefig(CHARTS / "02_booth_classification.png", dpi=200); plt.close(fig)

    # 3. Lead % distribution
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    dilip_leads = booths.loc[booths["lead_pct"] >= 0, "lead_pct"]
    dev_leads = booths.loc[booths["lead_pct"] < 0, "lead_pct"]
    bins = np.arange(-60, 65, 5)
    ax.hist(dev_leads, bins=bins, color=COLORS["challenger"], alpha=0.85, label=CHALLENGER_NAME)
    ax.hist(dilip_leads, bins=bins, color=COLORS["focal"], alpha=0.85, label=FOCAL_NAME)
    ax.axvline(0, color=COLORS["ink"], linewidth=1)
    ax.axvspan(-10, 10, color=COLORS["swing"], alpha=0.15, label="Swing zone (|lead| < 10%)")
    ax.set_title("How close was each booth? Lead % distribution", fontsize=12, weight="bold")
    ax.set_xlabel("Lead %  (negative = Devdatta ahead, positive = Dilip ahead)")
    ax.set_ylabel("Booths")
    ax.legend(frameon=False, fontsize=9)
    fig.tight_layout(); fig.savefig(CHARTS / "03_lead_distribution.png", dpi=200); plt.close(fig)

    # 4. Booth size vs lead
    fig, ax = plt.subplots(figsize=(8.5, 4.4))
    for mask, color, label in [
        (booths["lead_votes"] > 0, COLORS["focal"], FOCAL_NAME),
        (booths["lead_votes"] < 0, COLORS["challenger"], CHALLENGER_NAME),
    ]:
        part = booths[mask]
        ax.scatter(part["total_votes_polled"], part["lead_pct"], s=22,
                   color=color, alpha=0.65, label=label, edgecolors="none")
    ax.axhline(0, color=COLORS["ink"], linewidth=1)
    ax.axhspan(-10, 10, color=COLORS["swing"], alpha=0.13)
    ax.set_title("Big booths in the swing zone decide the seat", fontsize=12, weight="bold")
    ax.set_xlabel("Votes polled at booth (booth size)")
    ax.set_ylabel("Lead % (Dilip minus Devdatta)")
    ax.legend(frameon=False, fontsize=9)
    fig.tight_layout(); fig.savefig(CHARTS / "04_booth_size_vs_lead.png", dpi=200); plt.close(fig)

    # 5. Top priority swing booths
    top = (booths[booths["classification"] == "Swing / Competitive"]
           .nlargest(15, "priority_score").iloc[::-1])
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    labels = [f"Booth {b} (lead {int(l):+d})" for b, l in zip(top["booth_no"], top["lead_votes"])]
    ax.barh(labels, top["priority_score"], color=COLORS["swing"])
    for i, score in enumerate(top["priority_score"]):
        ax.text(score + 0.7, i, f"{score:.0f}", va="center", fontsize=9)
    ax.set_xlim(0, 120)
    ax.set_title("Top 15 priority booths: close contest + large booth",
                 fontsize=12, weight="bold")
    ax.set_xlabel("Priority score (60% closeness + 40% booth size)")
    fig.tight_layout(); fig.savefig(CHARTS / "05_priority_booths.png", dpi=200); plt.close(fig)


def main() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(PROCESSED / "booth_results_2024.csv", dtype={"booth_no": str})
    booths = build_booth_table(raw)
    candidates = candidate_summary(raw)

    swing = booths[booths["classification"] == "Swing / Competitive"]
    priority = swing.nlargest(20, "priority_score")
    closest = booths[booths["total_votes_polled"] > 0].nsmallest(20, "margin_votes_top2")

    booths.to_csv(PROCESSED / "booth_classification_2024.csv", index=False)
    priority.to_csv(PROCESSED / "priority_booths_top20.csv", index=False)
    closest.to_csv(PROCESSED / "closest_booths_top20.csv", index=False)
    candidates.to_csv(PROCESSED / "candidate_summary_2024.csv", index=False)
    TREND.to_csv(PROCESSED / "constituency_trend_2014_2024.csv", index=False)

    with pd.ExcelWriter(PROCESSED / "ambegaon_booth_analysis_2024.xlsx",
                        engine="openpyxl") as writer:
        booths.to_excel(writer, sheet_name="Booth Classification", index=False)
        priority.to_excel(writer, sheet_name="Top 20 Priority Booths", index=False)
        closest.to_excel(writer, sheet_name="Closest 20 Booths", index=False)
        candidates.to_excel(writer, sheet_name="Candidate Summary", index=False)
        TREND.to_excel(writer, sheet_name="Trend 2014-2024", index=False)
        for sheet in writer.sheets.values():
            sheet.freeze_panes = "A2"
            sheet.auto_filter.ref = sheet.dimensions
            for column in sheet.columns:
                width = min(max(len(str(c.value)) if c.value is not None else 0
                                for c in column) + 2, 42)
                sheet.column_dimensions[column[0].column_letter].width = max(width, 12)

    evm_margin = int(raw[FOCAL].sum() - raw[CHALLENGER].sum())
    postal_margin = POSTAL_VOTES[FOCAL] - POSTAL_VOTES[CHALLENGER]
    summary = {
        "constituency": "196-Ambegaon, Pune district, Maharashtra",
        "election": "Maharashtra Legislative Assembly 2024",
        "total_booths": int(len(booths)),
        "total_electors": TOTAL_ELECTORS_2024,
        "evm_valid_votes": int(raw["total_valid_votes"].sum()),
        "evm_nota_votes": int(raw["nota_votes"].sum()),
        "booths_won_dilip": int((booths["lead_votes"] > 0).sum()),
        "booths_won_devdatta": int((booths["lead_votes"] < 0).sum()),
        "booths_with_votes": int((booths["total_votes_polled"] > 0).sum()),
        "zero_vote_booths": booths.loc[booths["total_votes_polled"] == 0, "booth_no"].tolist(),
        "booths_tied": int(((booths["lead_votes"] == 0) & (booths["total_votes_polled"] > 0)).sum()),
        "classification_counts": booths["classification"].value_counts().to_dict(),
        "swing_booths": int(len(swing)),
        "swing_booth_votes_polled": int(swing["total_votes_polled"].sum()),
        "swing_booth_share_of_votes_pct": round(
            swing["total_votes_polled"].sum() / booths["total_votes_polled"].sum() * 100, 1),
        "booths_margin_under_50_votes": int(((booths["margin_votes_top2"] < 50) & (booths["total_votes_polled"] > 0)).sum()),
        "booths_margin_under_100_votes": int(((booths["margin_votes_top2"] < 100) & (booths["total_votes_polled"] > 0)).sum()),
        "evm_margin_dilip_minus_devdatta": evm_margin,
        "postal_margin_dilip_minus_devdatta": postal_margin,
        "final_margin": evm_margin + postal_margin,
        "others_total_votes": int(candidates.iloc[2:]["total_votes"].sum()),
        "nota_total_votes": int(raw["nota_votes"].sum() + POSTAL_NOTA),
        "largest_booth_votes_polled": int(booths["total_votes_polled"].max()),
        "median_booth_votes_polled": float(booths["total_votes_polled"].median()),
        "top_priority_booths": priority[["booth_no", "lead_votes", "lead_pct",
                                         "total_votes_polled", "priority_score"]]
        .round(2).to_dict("records"),
    }
    (PROCESSED / "summary.json").write_text(json.dumps(summary, indent=2))
    make_charts(booths)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
