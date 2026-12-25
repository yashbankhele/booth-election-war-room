"""
Booth-Level Election War Room — Streamlit dashboard.
196-Ambegaon, Maharashtra Assembly Election 2024.

Run:  streamlit run app.py
"""

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
PROCESSED = BASE_DIR / "data" / "processed"

st.set_page_config(page_title="Ambegaon Booth War Room", layout="wide")


@st.cache_data
def load_data():
    booths = pd.read_csv(PROCESSED / "booth_classification_2024.csv",
                         dtype={"booth_no": str})
    candidates = pd.read_csv(PROCESSED / "candidate_summary_2024.csv")
    trend = pd.read_csv(PROCESSED / "constituency_trend_2014_2024.csv")
    return booths, candidates, trend


booths, candidates, trend = load_data()
active = booths[booths["total_votes_polled"] > 0]
swing = active[active["classification"] == "Swing / Competitive"]

st.title("Booth-Level Election War Room")
st.subheader("196-Ambegaon Assembly Constituency · Maharashtra Election 2024")
st.caption(
    "Official Form 20 booth-wise data · Dilip Walse Patil (NCP) vs "
    "Devdatta Jayvantrao Nikam (NCP-SP) · Final margin: 1,523 votes"
)

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Polling stations", f"{len(booths)}")
col2.metric("Booths won: Dilip", f"{(active['lead_votes'] > 0).sum()}")
col3.metric("Booths won: Devdatta", f"{(active['lead_votes'] < 0).sum()}")
col4.metric("Swing booths", f"{len(swing)}")
col5.metric("Final margin", "1,523 votes")

st.info(
    "**Headline finding:** Devdatta Nikam won more booths (173 vs 170), "
    "but Dilip Walse Patil won the seat because his winning margins in "
    "strong booths were larger. 119 booths (36% of all votes polled) were "
    "decided by a lead of less than 10%."
)

tab_overview, tab_explorer, tab_priority, tab_trend, tab_method = st.tabs(
    ["Overview", "Booth Explorer", "Priority Booths", "2014-2024 Trend", "Methodology"]
)

with tab_overview:
    left, right = st.columns(2)
    counts = (active["classification"].value_counts()
              .reindex(["Strong - Dilip", "Lean - Dilip", "Swing / Competitive",
                        "Lean - Devdatta", "Strong - Devdatta"])
              .rename_axis("classification").reset_index(name="booths"))
    fig = px.bar(counts, x="booths", y="classification", orientation="h",
                 title="Booth classification by lead %",
                 color="classification",
                 color_discrete_map={
                     "Strong - Dilip": "#1D4ED8", "Lean - Dilip": "#93C5FD",
                     "Swing / Competitive": "#F59E0B",
                     "Lean - Devdatta": "#FCA5A5", "Strong - Devdatta": "#B91C1C"})
    fig.update_layout(showlegend=False, yaxis_title="")
    left.plotly_chart(fig, use_container_width=True)

    fig2 = px.scatter(
        active, x="total_votes_polled", y="lead_pct", color="booth_winner",
        hover_data=["booth_no", "lead_votes", "classification"],
        title="Booth size vs lead % (orange band in report = swing zone)",
        labels={"total_votes_polled": "Votes polled at booth",
                "lead_pct": "Lead % (Dilip - Devdatta)"},
        color_discrete_map={"Dilip Walse Patil (NCP)": "#2563EB",
                            "Devdatta Nikam (NCP-SP)": "#D90429",
                            "Tied": "#6B7280"})
    fig2.add_hline(y=0, line_color="#111111")
    fig2.add_hrect(y0=-10, y1=10, fillcolor="#F59E0B", opacity=0.12, line_width=0)
    right.plotly_chart(fig2, use_container_width=True)

    st.markdown("#### Candidate summary (EVM + postal)")
    st.dataframe(candidates, use_container_width=True, hide_index=True)

with tab_explorer:
    c1, c2, c3 = st.columns(3)
    chosen = c1.multiselect(
        "Classification", sorted(active["classification"].unique()),
        default=sorted(active["classification"].unique()))
    max_margin = c2.slider("Maximum booth margin (votes)", 0, 500, 500)
    search = c3.text_input("Search booth number", "")
    filtered = active[
        active["classification"].isin(chosen)
        & (active["margin_votes_top2"] <= max_margin)
    ]
    if search.strip():
        filtered = filtered[filtered["booth_no"].str.contains(search.strip(), case=False)]
    st.write(f"Showing **{len(filtered)}** booths")
    st.dataframe(
        filtered[["booth_no", "booth_winner", "dilip_walse_patil",
                  "devdatta_jayvantrao_nikam", "lead_votes", "lead_pct",
                  "classification", "total_votes_polled", "nota_votes",
                  "priority_score"]].round(2),
        use_container_width=True, hide_index=True)
    st.download_button(
        "Download filtered booths (CSV)",
        filtered.to_csv(index=False).encode("utf-8"),
        file_name="ambegaon_filtered_booths.csv", mime="text/csv")

with tab_priority:
    st.markdown(
        "Priority score = **60% closeness of contest + 40% booth size**. "
        "These are the booths where booth-level campaign work can change "
        "the result with the fewest vote switches.")
    top = swing.nlargest(20, "priority_score")
    fig3 = px.bar(top.iloc[::-1], x="priority_score", y="booth_no",
                  orientation="h", title="Top 20 priority swing booths",
                  hover_data=["lead_votes", "lead_pct", "total_votes_polled",
                              "switchers_to_flip"],
                  labels={"booth_no": "Booth", "priority_score": "Priority score"})
    fig3.update_traces(marker_color="#F59E0B")
    st.plotly_chart(fig3, use_container_width=True)
    st.dataframe(
        top[["booth_no", "booth_winner", "lead_votes", "lead_pct",
             "total_votes_polled", "switchers_to_flip", "priority_score"]].round(2),
        use_container_width=True, hide_index=True)

with tab_trend:
    fig4 = px.bar(trend, x="year", y=["winner_share_pct", "margin_pct"],
                  barmode="group",
                  title="Ambegaon: winner vote share and margin, 2014-2024",
                  labels={"value": "% of valid candidate votes", "year": "Election"})
    st.plotly_chart(fig4, use_container_width=True)
    st.dataframe(trend, use_container_width=True, hide_index=True)
    st.caption(
        "Note: 2014 and 2019 the runner-up was Shiv Sena; in 2024, after the "
        "NCP split, the contest was NCP vs NCP-SP. Party vote-share is therefore "
        "not directly comparable across elections; winner share and margin are.")

with tab_method:
    st.markdown("""
#### Data sources
- **Booth-wise 2024 votes:** Official Form 20 Final Result Sheet for
  196-Ambegaon (Returning Officer, dated 23-11-2024), published by the
  District Pune administration.
- **2014/2019 constituency results:** ECI statistical reports.

#### Validation
- Every booth row was checked: candidate votes sum to total valid votes,
  and valid + rejected + NOTA equals total votes polled.
- Extracted column totals match the official EVM totals printed in Form 20
  exactly (e.g. Dilip Walse Patil 106,095 EVM votes).
- Postal ballots (1,905) are not booth-wise; they are added only in the
  candidate summary. EVM margin was 1,661; postal ballots favoured
  Devdatta Nikam by 138, giving the final margin of 1,523.

#### Definitions
- **Lead %** = (Dilip votes - Devdatta votes) / total valid candidate votes x 100.
- **Strong** booth: |lead %| >= 20 · **Lean**: 10-20 · **Swing**: |lead %| < 10.
- **Priority score** = 60% closeness + 40% booth size percentile.

#### Limitations
- Form 20 does not contain booth-wise electors, so booth-level turnout %
  is not calculated. Booth size is measured by votes polled.
- Booth 283 is listed in Form 20 with zero votes in every column; it is
  flagged as "No votes recorded" and excluded from classification.
- Polling-station names/villages are not printed in Form 20, so this
  version analyses booth numbers. Village mapping is a planned extension
  using the official polling-station list.
- This is aggregate booth data only. No individual voter data is used.
""")
