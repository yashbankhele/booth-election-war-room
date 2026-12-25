"""Generate the 5-page PDF report from processed data and charts."""

import json
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED = BASE_DIR / "data" / "processed"
CHARTS = BASE_DIR / "outputs" / "charts"
REPORT = BASE_DIR / "reports" / "Ambegaon_Booth_Level_Report_2024.pdf"

INK = "#111111"
BLUE = "#2563EB"
RED = "#D90429"
AMBER = "#F59E0B"
MUTED = "#4B5563"
BG = "#FAFAF7"


def new_page(pdf):
    fig = plt.figure(figsize=(8.27, 11.69))  # A4
    fig.patch.set_facecolor(BG)
    return fig


def add_text(fig, x, y, text, size=11, weight="normal", color=INK, wrap=88, lh=0.021):
    for line in textwrap.wrap(text, width=wrap):
        fig.text(x, y, line, fontsize=size, weight=weight, color=color, va="top")
        y -= lh * (size / 11)
    return y


def bullet_list(fig, x, y, items, size=10.5, wrap=84, gap=0.009):
    for item in items:
        lines = textwrap.wrap(item, width=wrap)
        fig.text(x, y, "•", fontsize=size, color=RED, va="top", weight="bold")
        lh = 0.019 * (size / 10.5)
        for i, line in enumerate(lines):
            fig.text(x + 0.022, y - i * lh, line, fontsize=size, color=INK, va="top")
        y -= len(lines) * lh + gap
    return y


def header(fig, kicker, title):
    fig.text(0.07, 0.955, kicker, fontsize=9, color=RED, weight="bold", va="top")
    fig.text(0.07, 0.932, title, fontsize=19, color=INK, weight="bold", va="top")
    fig.add_artist(plt.Line2D([0.07, 0.93], [0.905, 0.905], color=INK, linewidth=1.4,
                              transform=fig.transFigure))


def footer(fig, page_no):
    fig.text(0.07, 0.022, "Booth-Level Election War Room · 196-Ambegaon · Maharashtra Assembly Election 2024",
             fontsize=7.5, color=MUTED)
    fig.text(0.93, 0.022, str(page_no), fontsize=8, color=MUTED, ha="right")


def kpi_box(fig, x, y, w, value, label, color=BLUE):
    box = FancyBboxPatch((x, y - 0.075), w, 0.075,
                         boxstyle="round,pad=0.006,rounding_size=0.01",
                         facecolor="white", edgecolor="#E5E7EB",
                         transform=fig.transFigure)
    fig.add_artist(box)
    fig.text(x + w / 2, y - 0.018, value, fontsize=15, weight="bold",
             color=color, ha="center", va="top")
    fig.text(x + w / 2, y - 0.05, label, fontsize=7.8, color=MUTED,
             ha="center", va="top")


def main():
    summary = json.loads((PROCESSED / "summary.json").read_text())
    priority = pd.read_csv(PROCESSED / "priority_booths_top20.csv", dtype={"booth_no": str})
    REPORT.parent.mkdir(parents=True, exist_ok=True)

    with PdfPages(REPORT) as pdf:
        # Page 1 — cover + headline findings
        fig = new_page(pdf)
        fig.text(0.07, 0.95, "POLITICAL DATA ANALYTICS PROJECT", fontsize=9.5,
                 color=RED, weight="bold", va="top")
        y = add_text(fig, 0.07, 0.925, "Booth-Level Election War Room", size=27,
                     weight="bold", wrap=40, lh=0.04)
        y = add_text(fig, 0.07, y - 0.005,
                     "196-Ambegaon Assembly Constituency, Pune District",
                     size=14, color=MUTED, wrap=60)
        y = add_text(fig, 0.07, y - 0.002,
                     "Maharashtra Legislative Assembly Election 2024 · "
                     "Official Form 20 booth-wise analysis",
                     size=11, color=MUTED, wrap=80)
        kpi_box(fig, 0.07, 0.762, 0.19, "346", "polling stations\nin Form 20")
        kpi_box(fig, 0.285, 0.762, 0.19, "1,523", "final winning\nmargin (votes)", RED)
        kpi_box(fig, 0.50, 0.762, 0.19, "119", "swing booths\n(lead < 10%)", "#B45309")
        kpi_box(fig, 0.715, 0.762, 0.215, "36%", "of votes polled in\nswing booths", "#B45309")

        y = add_text(fig, 0.07, 0.655, "The headline finding", size=15, weight="bold")
        y = add_text(
            fig, 0.07, y - 0.01,
            "Devdatta Jayvantrao Nikam (NCP-SP) actually won more booths than the "
            "winner — 173 booths against Dilip Walse Patil's (NCP) 170, with 2 booths "
            "exactly tied. Dilip Walse Patil still won the seat by 1,523 votes because "
            "where he won, he won bigger: his average winning margin in booths he led "
            "was about 113 votes, against about 101 votes for Devdatta Nikam in booths "
            "he led. In a seat this close, booth-level margins — not booth count — "
            "decide the result.", size=11, wrap=88)
        y = add_text(fig, 0.07, y - 0.018, "Key findings", size=15, weight="bold")
        y = bullet_list(fig, 0.07, y - 0.012, [
            "119 of 345 booths with votes recorded (34%) were swing booths, decided by a lead under 10%. Together they account for 79,356 votes polled — 36% of the constituency total.",
            "185 booths (54%) were decided by fewer than 100 votes, and 103 booths by fewer than 50 votes. Small booth-level efforts can move this seat.",
            "Dilip Walse Patil had more strong booths (73 vs 56), while Devdatta Nikam had more lean booths (51 vs 46). The winner's base was deeper; the challenger's support was broader but thinner.",
            "Votes for all other candidates totalled 9,105 — about six times the winning margin. NOTA alone took 1,157 votes, close to the 1,523-vote margin.",
            "Postal ballots mattered: the EVM margin was 1,661 votes, but postal ballots favoured Devdatta Nikam by 138 votes (931 vs 793), cutting the final margin to 1,523.",
            "Booth 283 is listed in Form 20 with zero votes in every column. It is flagged in the dataset and excluded from classification instead of being treated as a tied booth.",
        ])
        y = add_text(fig, 0.07, y - 0.01,
                     "What this project delivers: a validated booth-wise dataset extracted "
                     "from the official Form 20 PDF, booth classification into strong / lean / "
                     "swing segments, a ranked list of 20 priority booths for campaign focus, "
                     "a Streamlit dashboard, and this report.",
                     size=10.5, color=MUTED, wrap=88)
        footer(fig, 1)
        pdf.savefig(fig); plt.close(fig)

        # Page 2 — trend + classification
        fig = new_page(pdf)
        header(fig, "CONTEXT", "From safe seat to photo finish")
        y = add_text(
            fig, 0.07, 0.885,
            "Ambegaon was a comfortable NCP seat in 2014 and 2019, with winning margins "
            "above 30%. In 2024, after the NCP split, the contest became NCP vs NCP-SP "
            "and the margin collapsed to 0.69%. Winner vote share fell from 66.94% (2019) "
            "to 48.29% (2024), while turnout recovered to 70.67%.",
            size=11, wrap=88)
        ax = fig.add_axes([0.07, 0.56, 0.86, 0.27])
        ax.imshow(plt.imread(CHARTS / "01_constituency_trend.png")); ax.axis("off")
        y = add_text(fig, 0.07, 0.535, "Booth classification (2024)", size=14, weight="bold")
        y = add_text(
            fig, 0.07, y - 0.008,
            "Each booth is classified by lead % = (Dilip votes - Devdatta votes) / total "
            "valid candidate votes. Strong: |lead| of 20% or more. Lean: 10-20%. "
            "Swing: under 10%. The swing segment is the single largest group.",
            size=10.5, wrap=88)
        ax = fig.add_axes([0.07, 0.13, 0.86, 0.30])
        ax.imshow(plt.imread(CHARTS / "02_booth_classification.png")); ax.axis("off")
        footer(fig, 2)
        pdf.savefig(fig); plt.close(fig)

        # Page 3 — distribution + scatter
        fig = new_page(pdf)
        header(fig, "BOOTH PATTERN", "Where the seat was won and lost")
        y = add_text(
            fig, 0.07, 0.885,
            "The lead distribution is centred almost exactly on zero (median lead -0.4%), "
            "which is the signature of a genuinely two-sided constituency rather than a "
            "seat with a few rebel pockets. The right tail (strong Dilip booths) is "
            "heavier than the left tail, and that asymmetry produced the final margin.",
            size=11, wrap=88)
        ax = fig.add_axes([0.07, 0.545, 0.86, 0.27])
        ax.imshow(plt.imread(CHARTS / "03_lead_distribution.png")); ax.axis("off")
        y = add_text(
            fig, 0.07, 0.52,
            "Booth size matters as much as closeness. A large booth decided by 10 votes "
            "is worth more campaign attention than a small booth decided by 10 votes, "
            "because turnout work there moves more votes. The priority score on the "
            "next page combines both.",
            size=11, wrap=88)
        ax = fig.add_axes([0.07, 0.10, 0.86, 0.31])
        ax.imshow(plt.imread(CHARTS / "04_booth_size_vs_lead.png")); ax.axis("off")
        footer(fig, 3)
        pdf.savefig(fig); plt.close(fig)

        # Page 4 — priority booths
        fig = new_page(pdf)
        header(fig, "CAMPAIGN OUTPUT", "Top 20 priority booths")
        y = add_text(
            fig, 0.07, 0.885,
            "Priority score = 60% closeness of contest + 40% booth size (votes polled "
            "percentile). Booth 292 tops the list: 1,109 votes polled and a lead of just "
            "-9 votes, so 5 voters switching sides would flip it. A campaign team should "
            "start booth-worker allocation, candidate visits and turnout planning from "
            "this list, then verify ground conditions booth by booth.",
            size=11, wrap=88)
        ax = fig.add_axes([0.07, 0.40, 0.86, 0.36])
        ax.imshow(plt.imread(CHARTS / "05_priority_booths.png")); ax.axis("off")

        top10 = priority.head(10)
        table_data = [["Booth", "Lead votes", "Lead %",
                       "Votes polled", "Switchers to flip", "Score"]]
        for _, r in top10.iterrows():
            table_data.append([str(r["booth_no"]), f"{int(r['lead_votes']):+d}",
                               f"{r['lead_pct']:.2f}%", f"{int(r['total_votes_polled']):,}",
                               str(int(r["switchers_to_flip"])),
                               f"{r['priority_score']:.1f}"])
        ax = fig.add_axes([0.07, 0.07, 0.86, 0.29]); ax.axis("off")
        table = ax.table(cellText=table_data, loc="upper center", cellLoc="center")
        table.auto_set_font_size(False); table.set_fontsize(9); table.scale(1, 1.45)
        for (row, _), cell in table.get_celld().items():
            cell.set_edgecolor("#E5E7EB")
            if row == 0:
                cell.set_facecolor(INK); cell.set_text_props(color="white", weight="bold")
            elif row % 2 == 0:
                cell.set_facecolor("#F3F4F6")
        footer(fig, 4)
        pdf.savefig(fig); plt.close(fig)

        # Page 5 — methodology + recommendations
        fig = new_page(pdf)
        header(fig, "METHODOLOGY", "Data, validation and limitations")
        y = add_text(fig, 0.07, 0.885, "Data sources", size=13.5, weight="bold")
        y = bullet_list(fig, 0.07, y - 0.01, [
            "Booth-wise 2024 votes: official Form 20 Final Result Sheet for 196-Ambegaon (Returning Officer, 23-11-2024), published by District Pune administration (pune.gov.in).",
            "2014 and 2019 constituency results: Election Commission of India statistical reports.",
            "Total electors 2024: 3,14,885 as printed in Form 20. Turnout 70.67%.",
        ], size=9.8)
        y = add_text(fig, 0.07, y - 0.008, "Validation (why these numbers can be trusted)",
                     size=13.5, weight="bold")
        y = bullet_list(fig, 0.07, y - 0.01, [
            "Every one of the 346 booth rows was checked arithmetically: candidate votes sum to total valid votes, and valid + rejected + NOTA equals total votes polled. No row failed.",
            "Extracted column totals match the official EVM totals printed in Form 20 exactly for all 11 candidates, total valid votes (2,19,585) and NOTA (1,146).",
            "Postal ballots (1,905) are not booth-wise and are added only at constituency level: EVM margin 1,661 minus postal deficit 138 equals the declared margin of 1,523.",
        ], size=9.8)
        y = add_text(fig, 0.07, y - 0.008, "Limitations", size=13.5, weight="bold")
        y = bullet_list(fig, 0.07, y - 0.01, [
            "Form 20 has no booth-wise electors, so booth turnout % is not calculated. Booth size is measured by votes polled; no numbers are invented.",
            "Polling-station names and villages are not printed in Form 20. Village-level mapping using the official polling-station list is the next extension.",
            "2019 booth-level comparison is not included because booth numbers and locations change between elections; matching them without the polling-station list would create false precision. Party comparison across 2019-2024 is also affected by the NCP split.",
            "Only aggregate booth data is used. No individual voter data is collected or inferred.",
        ], size=9.8)
        y = add_text(fig, 0.07, y - 0.008, "Recommendations for a campaign team",
                     size=13.5, weight="bold")
        y = bullet_list(fig, 0.07, y - 0.01, [
            "Start with the top 20 priority booths: assign the strongest booth workers there first and schedule candidate visits in those areas.",
            "Protect strong booths (73 for Dilip, 56 for Devdatta) with turnout operations rather than persuasion spending; the base is already convinced.",
            "In lean-opposition booths, focus on issue-based outreach; in swing booths, focus on turnout of identified supporters, since margins under 50 votes in 103 booths can flip on polling-day mobilisation alone.",
            "Track postal-ballot voters (government staff, service voters) as a separate segment; in 2024 they reduced the winner's margin by 138 votes.",
        ], size=9.8)
        footer(fig, 5)
        pdf.savefig(fig); plt.close(fig)

    print(f"Report written to {REPORT}")


if __name__ == "__main__":
    main()
