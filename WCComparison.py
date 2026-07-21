"""
FIFA World Cup Prize Money — 2022 vs 2026 (script version)
============================================================
Standalone Python equivalent of the WC_Prize_Money_2022_vs_2026 notebook.
Loads both results workbooks, calculates prize money per team, and generates
all comparison charts as PNG files — no Jupyter required.

Usage:
    python WCComparison.py

The script looks for the two workbooks in the same folder as this file:
    WorldCup2022_Results_32Teams.xlsx
    WorldCup2026_Results_48Teams.xlsx

Requires: pandas, numpy, matplotlib, openpyxl
    pip install pandas numpy matplotlib openpyxl
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ---------------------------------------------------------------------------
# Styling
# ---------------------------------------------------------------------------

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#333333",
    "axes.labelcolor": "#1a1a1a",
    "text.color": "#1a1a1a",
    "xtick.color": "#333333",
    "ytick.color": "#333333",
    "font.size": 11,
    "axes.titleweight": "bold",
    "axes.titlesize": 14,
    "axes.spines.top": False,
    "axes.spines.right": False,
})

NAVY, GOLD, GREY, RED = "#16274d", "#d4af37", "#9aa4b2", "#b3423a"

# ---------------------------------------------------------------------------
# Tournament configuration — official FIFA prize structures
# ---------------------------------------------------------------------------

TOURNAMENTS = {
    2022: {
        "label": "Qatar 2022 (32 teams)",
        "sheet": "WC22 Results",
        "match_cols": ["M1", "M2", "M3", "M4 (R16)", "M5 (QF)", "M6 (SF)", "M7 (Final/3rd)"],
        "base_guarantee": 1_500_000,
        "performance_prize": {
            "Champion": 42_000_000, "Runner-up": 30_000_000, "3rd Place": 27_000_000,
            "4th Place": 25_000_000, "Quarterfinal": 17_000_000, "Round of 16": 13_000_000,
            "Group Stage": 9_000_000,
        },
        "official_pool": 440_000_000,
        "official_team_count": 32,
    },
    2026: {
        "label": "USA/Canada/Mexico 2026 (48 teams)",
        "sheet": "WC26 Results",
        "match_cols": ["M1", "M2", "M3", "M4 (R32)", "M5 (R16)", "M6 (QF)", "M7 (SF)", "M8 (Final/3rd)"],
        "base_guarantee": 2_500_000 + 10_000_000,
        "performance_prize": {
            "Champion": 50_000_000, "Runner-up": 33_000_000, "3rd Place": 29_000_000,
            "4th Place": 27_000_000, "Quarterfinal": 19_000_000, "Round of 16": 15_000_000,
            "Round of 32": 11_000_000, "Group Stage": 9_000_000,
        },
        "official_pool": 871_000_000,
        "official_team_count": 48,
    },
}

STAGE_ORDER = ["Champion", "Runner-up", "3rd Place", "4th Place",
               "Quarterfinal", "Round of 16", "Round of 32", "Group Stage"]
STAGE_COL = "Furthest Stage Reached"
DATA_FILES = {
    2022: "WorldCup2022_Results_32Teams.xlsx",
    2026: "WorldCup2026_Results_48Teams.xlsx",
}


# ---------------------------------------------------------------------------
# Data loading and scoring
# ---------------------------------------------------------------------------

def load_and_score(path: str, year: int) -> pd.DataFrame:
    cfg = TOURNAMENTS[year]
    df = pd.read_excel(path, sheet_name=cfg["sheet"])

    unknown = set(df[STAGE_COL].dropna().unique()) - set(cfg["performance_prize"])
    if unknown:
        raise ValueError(f"{year}: unrecognized stage label(s): {unknown}")

    df["Year"] = year
    df["Performance Prize (USD)"] = df[STAGE_COL].map(cfg["performance_prize"])
    df["Base Guarantee (USD)"] = cfg["base_guarantee"]
    df["Total Payout (USD)"] = df["Performance Prize (USD)"] + df["Base Guarantee (USD)"]

    present_cols = [c for c in cfg["match_cols"] if c in df.columns]
    results = df[present_cols]
    df["Wins"] = (results == "W").sum(axis=1)
    df["Draws"] = (results == "D").sum(axis=1)
    df["Losses"] = (results == "L").sum(axis=1)
    df["Matches Played"] = df["Wins"] + df["Draws"] + df["Losses"]
    return df


# ---------------------------------------------------------------------------
# Charts
# ---------------------------------------------------------------------------

def chart_tier_comparison(df22, df26, out_dir: Path):
    prize_2022 = [TOURNAMENTS[2022]["performance_prize"].get(t, np.nan) for t in STAGE_ORDER]
    prize_2026 = [TOURNAMENTS[2026]["performance_prize"].get(t, np.nan) for t in STAGE_ORDER]

    x = np.arange(len(STAGE_ORDER))
    width = 0.38

    fig, ax = plt.subplots(figsize=(11, 6))
    bars22 = ax.bar(x - width/2, np.array(prize_2022)/1e6, width, label="2022 Qatar", color=NAVY)
    bars26 = ax.bar(x + width/2, np.array(prize_2026)/1e6, width, label="2026 USA/CAN/MEX", color=GOLD)

    for bars in (bars22, bars26):
        for b in bars:
            h = b.get_height()
            if not np.isnan(h):
                ax.annotate(f"${h:.0f}M", (b.get_x() + b.get_width()/2, h),
                            ha="center", va="bottom", fontsize=9, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(STAGE_ORDER, rotation=20, ha="right")
    ax.set_ylabel("Performance Prize (USD, millions)")
    ax.set_title("FIFA World Cup Prize Money by Finishing Tier: 2022 vs 2026")
    ax.legend(frameon=False)
    ax.axvspan(5.62, 6.38, color=GOLD, alpha=0.08)
    ax.text(6, max(prize_2026)/1e6 * 0.15, "New tier\nin 2026", ha="center", fontsize=9,
            color="#8a6d1a", fontweight="bold")
    plt.tight_layout()
    plt.savefig(out_dir / "chart_tier_comparison.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def chart_headline_growth(df22, df26, out_dir: Path):
    actual_total_2022 = df22["Total Payout (USD)"].sum()
    actual_total_2026 = df26["Total Payout (USD)"].sum()
    official_2022 = TOURNAMENTS[2022]["official_pool"]
    official_2026 = TOURNAMENTS[2026]["official_pool"]

    champion_2022 = df22.loc[df22[STAGE_COL] == "Champion", "Total Payout (USD)"].iloc[0]
    champion_2026 = df26.loc[df26[STAGE_COL] == "Champion", "Total Payout (USD)"].iloc[0]
    champion_team_2022 = df22.loc[df22[STAGE_COL] == "Champion", "Team"].iloc[0]
    champion_team_2026 = df26.loc[df26[STAGE_COL] == "Champion", "Team"].iloc[0]

    fig, axes = plt.subplots(1, 2, figsize=(13, 5.5))
    years = ["2022", "2026"]

    ax = axes[0]
    x = np.arange(2)
    width = 0.35
    actual_vals = [actual_total_2022/1e6, actual_total_2026/1e6]
    official_vals = [official_2022/1e6, official_2026/1e6]

    bars_actual = ax.bar(x - width/2, actual_vals, width, label="Actual (this dataset)", color=[NAVY, GOLD])
    bars_official = ax.bar(x + width/2, official_vals, width, label="FIFA official headline", color=GREY, alpha=0.6)

    for b, v in zip(bars_actual, actual_vals):
        ax.annotate(f"${v:,.0f}M", (b.get_x()+b.get_width()/2, v), ha="center", va="bottom",
                    fontsize=10, fontweight="bold")
    for b, v in zip(bars_official, official_vals):
        ax.annotate(f"${v:,.0f}M", (b.get_x()+b.get_width()/2, v), ha="center", va="bottom",
                    fontsize=9, color="#555555")

    pct_actual = (actual_vals[1]-actual_vals[0])/actual_vals[0]*100
    ax.set_xticks(x)
    ax.set_xticklabels(years)
    ax.set_title(f"Total Distributed  (actual: +{pct_actual:.0f}%)")
    ax.set_ylabel("USD, millions")
    ax.legend(frameon=False, fontsize=9)
    ax.set_ylim(0, max(actual_vals + official_vals) * 1.25)

    ax = axes[1]
    champ_vals = [champion_2022/1e6, champion_2026/1e6]
    bars = ax.bar(years, champ_vals, color=[NAVY, GOLD], width=0.5)
    for b, v, team in zip(bars, champ_vals, [champion_team_2022, champion_team_2026]):
        ax.annotate(f"${v:,.1f}M\n({team})", (b.get_x()+b.get_width()/2, v), ha="center", va="bottom",
                    fontsize=10, fontweight="bold")
    pct_champ = (champ_vals[1]-champ_vals[0])/champ_vals[0]*100
    ax.set_title(f"Champion's Actual Total Payout  (+{pct_champ:.0f}%)")
    ax.set_ylabel("USD, millions")
    ax.set_ylim(0, max(champ_vals)*1.3)

    plt.suptitle("FIFA World Cup: Realistic Financial Growth, 2022 -> 2026\n"
                 "(based on actual tournament results, not FIFA's nominal bracket assumption)",
                 fontsize=14, fontweight="bold", y=1.06)
    plt.tight_layout()
    plt.savefig(out_dir / "chart_headline_growth.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    print(f"2022: actual computed total ${actual_total_2022:,.0f} vs FIFA official ${official_2022:,.0f}  "
          f"(gap: ${actual_total_2022 - official_2022:,.0f})")
    print(f"2026: actual computed total ${actual_total_2026:,.0f} vs FIFA official ${official_2026:,.0f}  "
          f"(gap: ${actual_total_2026 - official_2026:,.0f})")


def chart_payout_distribution(df22, df26, out_dir: Path):
    fig, ax = plt.subplots(figsize=(9, 6))
    data = [df22["Total Payout (USD)"]/1e6, df26["Total Payout (USD)"]/1e6]
    bp = ax.boxplot(data, tick_labels=["2022 (32 teams)", "2026 (48 teams)"], patch_artist=True,
                     widths=0.5, showmeans=True,
                     meanprops=dict(marker="D", markerfacecolor="white", markeredgecolor="black"))
    for patch, color in zip(bp["boxes"], [NAVY, GOLD]):
        patch.set_facecolor(color)
        patch.set_alpha(0.85)

    rng = np.random.default_rng(42)
    for i, vals in enumerate(data, start=1):
        jitter = rng.uniform(-0.08, 0.08, size=len(vals))
        ax.scatter(np.full(len(vals), i) + jitter, vals, color="black", alpha=0.35, s=18, zorder=3)

    ax.set_ylabel("Total Payout (USD, millions)")
    ax.set_title("Distribution of Team Payouts: 2022 vs 2026")
    plt.tight_layout()
    plt.savefig(out_dir / "chart_payout_distribution.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def chart_tier_totals(df22, df26, out_dir: Path) -> pd.DataFrame:
    rows = []
    for stage in STAGE_ORDER:
        n22 = int((df22[STAGE_COL] == stage).sum()) if stage in TOURNAMENTS[2022]["performance_prize"] else None
        n26 = int((df26[STAGE_COL] == stage).sum()) if stage in TOURNAMENTS[2026]["performance_prize"] else None
        sub22 = n22 * TOURNAMENTS[2022]["performance_prize"][stage] if n22 is not None else np.nan
        sub26 = n26 * TOURNAMENTS[2026]["performance_prize"][stage] if n26 is not None else np.nan
        rows.append({"Stage": stage, "2022 Teams": n22, "2022 Tier Total (USD)": sub22,
                     "2026 Teams": n26, "2026 Tier Total (USD)": sub26})
    tier_df = pd.DataFrame(rows)

    fig, ax = plt.subplots(figsize=(11, 6))
    x = np.arange(len(STAGE_ORDER))
    width = 0.38
    vals22 = (tier_df["2022 Tier Total (USD)"] / 1e6).values
    vals26 = (tier_df["2026 Tier Total (USD)"] / 1e6).values

    bars22 = ax.bar(x - width/2, vals22, width, label="2022 Qatar", color=NAVY)
    bars26 = ax.bar(x + width/2, vals26, width, label="2026 USA/CAN/MEX", color=GOLD)

    for bars, counts in ((bars22, tier_df["2022 Teams"]), (bars26, tier_df["2026 Teams"])):
        for b, n in zip(bars, counts):
            h = b.get_height()
            if not np.isnan(h):
                label = f"${h:.0f}M" + (f"\n({int(n)} teams)" if pd.notna(n) else "")
                ax.annotate(label, (b.get_x() + b.get_width()/2, h), ha="center", va="bottom",
                            fontsize=8, fontweight="bold")

    ax.set_xticks(x)
    ax.set_xticklabels(STAGE_ORDER, rotation=20, ha="right")
    ax.set_ylabel("Total Paid to Tier (USD, millions)")
    ax.set_title("Total FIFA Payout by Tier: 2022 vs 2026\n"
                 "(sum of performance prizes across every team that finished in that tier)")
    ax.legend(frameon=False)
    plt.tight_layout()
    plt.savefig(out_dir / "chart_tier_totals.png", dpi=160, bbox_inches="tight")
    plt.close(fig)
    return tier_df


def chart_wins_vs_payout(df22, df26, out_dir: Path):
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.scatter(df22["Wins"], df22["Total Payout (USD)"]/1e6, color=NAVY, s=70, alpha=0.8,
               label="2022", edgecolor="white")
    ax.scatter(df26["Wins"], df26["Total Payout (USD)"]/1e6, color=GOLD, s=70, alpha=0.8,
               label="2026", edgecolor="white")
    ax.set_xlabel("Total Wins")
    ax.set_ylabel("Total Payout (USD, millions)")
    ax.set_title("Wins vs. Total FIFA Payout, by Team")
    ax.legend(frameon=False)
    plt.tight_layout()
    plt.savefig(out_dir / "chart_wins_vs_payout.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    base_dir = Path(__file__).resolve().parent
    path_2022 = base_dir / DATA_FILES[2022]
    path_2026 = base_dir / DATA_FILES[2026]
    out_dir = base_dir / "output"
    out_dir.mkdir(parents=True, exist_ok=True)

    for p in (path_2022, path_2026):
        if not p.exists():
            print(f"File not found: {p}")
            sys.exit(1)

    df22 = load_and_score(str(path_2022), 2022)
    df26 = load_and_score(str(path_2026), 2026)

    print(f"Loaded {len(df22)} teams (2022) and {len(df26)} teams (2026)\n")

    chart_tier_comparison(df22, df26, out_dir)
    print("Saved chart_tier_comparison.png")

    chart_headline_growth(df22, df26, out_dir)
    print("Saved chart_headline_growth.png")

    chart_payout_distribution(df22, df26, out_dir)
    print("Saved chart_payout_distribution.png")

    tier_df = chart_tier_totals(df22, df26, out_dir)
    print("Saved chart_tier_totals.png")
    print("\nTier totals:")
    print(tier_df.to_string(index=False))

    chart_wins_vs_payout(df22, df26, out_dir)
    print("\nSaved chart_wins_vs_payout.png")

    print(f"\nAll charts saved to: {out_dir}")


if __name__ == "__main__":
    main()