"""
Generate assets/data.js for the GitHub Pages payout dashboard.
============================================================
Reads the same two workbooks and applies the same FIFA prize-structure logic
as WCComparison.py, then emits a single JS file (window.WC_DATA = {...}) that
the static site (index.html) consumes directly - no build step, no fetch,
works from file:// and from GitHub Pages alike.

Usage:
    python scripts/generate_site_data.py
"""

import json
from pathlib import Path

import pandas as pd

TOURNAMENTS = {
    2022: {
        "label": "Qatar 2022",
        "sheet": "WC22 Results",
        "match_cols": ["M1", "M2", "M3", "M4 (R16)", "M5 (QF)", "M6 (SF)", "M7 (Final/3rd)"],
        "base_guarantee": 1_500_000,
        "performance_prize": {
            "Champion": 42_000_000, "Runner-up": 30_000_000, "3rd Place": 27_000_000,
            "4th Place": 25_000_000, "Quarterfinal": 17_000_000, "Round of 16": 13_000_000,
            "Group Stage": 9_000_000,
        },
        "official_pool": 440_000_000,
        "team_count": 32,
    },
    2026: {
        "label": "USA/Canada/Mexico 2026",
        "sheet": "WC26 Results",
        "match_cols": ["M1", "M2", "M3", "M4 (R32)", "M5 (R16)", "M6 (QF)", "M7 (SF)", "M8 (Final/3rd)"],
        "base_guarantee": 2_500_000 + 10_000_000,
        "performance_prize": {
            "Champion": 50_000_000, "Runner-up": 33_000_000, "3rd Place": 29_000_000,
            "4th Place": 27_000_000, "Quarterfinal": 19_000_000, "Round of 16": 15_000_000,
            "Round of 32": 11_000_000, "Group Stage": 9_000_000,
        },
        "official_pool": 871_000_000,
        "team_count": 48,
    },
}

STAGE_ORDER = ["Champion", "Runner-up", "3rd Place", "4th Place",
               "Quarterfinal", "Round of 16", "Round of 32", "Group Stage"]
STAGE_COL = "Furthest Stage Reached"
DATA_FILES = {
    2022: "WorldCup2022_Results_32Teams.xlsx",
    2026: "WorldCup2026_Results_48Teams.xlsx",
}

# ISO 3166-1 alpha-2 codes for regional-indicator flag emoji.
# England / Scotland / Wales use the Unicode "black flag + tag sequence"
# emoji instead of a country code (no ISO-2 code represents them).
ISO2 = {
    "Algeria": "DZ", "Argentina": "AR", "Australia": "AU", "Austria": "AT",
    "Belgium": "BE", "Bosnia and Herzegovina": "BA", "Brazil": "BR",
    "Cameroon": "CM", "Canada": "CA", "Cape Verde": "CV", "Colombia": "CO",
    "Costa Rica": "CR", "Croatia": "HR", "Curacao": "CW", "Czechia": "CZ",
    "DR Congo": "CD", "Denmark": "DK", "Ecuador": "EC", "Egypt": "EG",
    "France": "FR", "Germany": "DE", "Ghana": "GH", "Haiti": "HT",
    "Iran": "IR", "Iraq": "IQ", "Ivory Coast": "CI", "Japan": "JP",
    "Jordan": "JO", "Mexico": "MX", "Morocco": "MA", "Netherlands": "NL",
    "New Zealand": "NZ", "Norway": "NO", "Panama": "PA", "Paraguay": "PY",
    "Poland": "PL", "Portugal": "PT", "Qatar": "QA", "Saudi Arabia": "SA",
    "Senegal": "SN", "Serbia": "RS", "South Africa": "ZA", "South Korea": "KR",
    "Spain": "ES", "Sweden": "SE", "Switzerland": "CH", "Tunisia": "TN",
    "Turkiye": "TR", "USA": "US", "Uruguay": "UY", "Uzbekistan": "UZ",
}
SPECIAL_FLAGS = {
    "England": "\U0001F3F4\U000E0067\U000E0062\U000E0065\U000E006E\U000E0067\U000E007F",
    "Scotland": "\U0001F3F4\U000E0067\U000E0062\U000E0073\U000E0063\U000E0074\U000E007F",
    "Wales": "\U0001F3F4\U000E0067\U000E0062\U000E0077\U000E006C\U000E0073\U000E007F",
}


def flag_for(team: str) -> str:
    if team in SPECIAL_FLAGS:
        return SPECIAL_FLAGS[team]
    code = ISO2[team]
    return "".join(chr(0x1F1E6 + ord(c) - ord("A")) for c in code)


def load_and_score(path: str, year: int) -> pd.DataFrame:
    cfg = TOURNAMENTS[year]
    df = pd.read_excel(path, sheet_name=cfg["sheet"])

    df["Year"] = year
    df["Performance Prize (USD)"] = df[STAGE_COL].map(cfg["performance_prize"])
    df["Base Guarantee (USD)"] = cfg["base_guarantee"]
    df["Total Payout (USD)"] = df["Performance Prize (USD)"] + df["Base Guarantee (USD)"]

    present_cols = [c for c in cfg["match_cols"] if c in df.columns]
    results = df[present_cols]
    df["Wins"] = (results == "W").sum(axis=1)
    df["Draws"] = (results == "D").sum(axis=1)
    df["Losses"] = (results == "L").sum(axis=1)
    return df


def build_teams(df: pd.DataFrame, year: int) -> list:
    rows = []
    for _, r in df.iterrows():
        rows.append({
            "team": r["Team"],
            "flag": flag_for(r["Team"]),
            "year": year,
            "group": r["Group"],
            "stage": r[STAGE_COL],
            "wins": int(r["Wins"]),
            "draws": int(r["Draws"]),
            "losses": int(r["Losses"]),
            "baseGuarantee": int(r["Base Guarantee (USD)"]),
            "performancePrize": int(r["Performance Prize (USD)"]),
            "totalPayout": int(r["Total Payout (USD)"]),
        })
    return sorted(rows, key=lambda x: x["team"])


def build_tier_comparison():
    rows = []
    for stage in STAGE_ORDER:
        p22 = TOURNAMENTS[2022]["performance_prize"].get(stage)
        p26 = TOURNAMENTS[2026]["performance_prize"].get(stage)
        rows.append({"stage": stage, "prize2022": p22, "prize2026": p26})
    return rows


def build_tier_totals(df22, df26):
    rows = []
    for stage in STAGE_ORDER:
        n22 = int((df22[STAGE_COL] == stage).sum()) if stage in TOURNAMENTS[2022]["performance_prize"] else None
        n26 = int((df26[STAGE_COL] == stage).sum()) if stage in TOURNAMENTS[2026]["performance_prize"] else None
        t22 = n22 * TOURNAMENTS[2022]["performance_prize"][stage] if n22 is not None else None
        t26 = n26 * TOURNAMENTS[2026]["performance_prize"][stage] if n26 is not None else None
        rows.append({"stage": stage, "teams2022": n22, "total2022": t22, "teams2026": n26, "total2026": t26})
    return rows


def build_overlap(df22, df26):
    teams22 = {r["Team"]: r for _, r in df22.iterrows()}
    teams26 = {r["Team"]: r for _, r in df26.iterrows()}
    common = sorted(set(teams22) & set(teams26))
    rows = []
    for t in common:
        r22, r26 = teams22[t], teams26[t]
        total22 = int(r22["Total Payout (USD)"])
        total26 = int(r26["Total Payout (USD)"])
        rows.append({
            "team": t,
            "flag": flag_for(t),
            "stage2022": r22[STAGE_COL],
            "stage2026": r26[STAGE_COL],
            "total2022": total22,
            "total2026": total26,
            "delta": total26 - total22,
            "deltaPct": round((total26 - total22) / total22 * 100, 1),
        })
    rows.sort(key=lambda x: x["delta"], reverse=True)
    return rows


def main():
    base_dir = Path(__file__).resolve().parent.parent
    df22 = load_and_score(str(base_dir / DATA_FILES[2022]), 2022)
    df26 = load_and_score(str(base_dir / DATA_FILES[2026]), 2026)

    teams = build_teams(df22, 2022) + build_teams(df26, 2026)
    tier_comparison = build_tier_comparison()
    tier_totals = build_tier_totals(df22, df26)
    overlap = build_overlap(df22, df26)

    champion22 = df22.loc[df22[STAGE_COL] == "Champion"].iloc[0]
    champion26 = df26.loc[df26[STAGE_COL] == "Champion"].iloc[0]

    headline = {
        "officialPool2022": TOURNAMENTS[2022]["official_pool"],
        "officialPool2026": TOURNAMENTS[2026]["official_pool"],
        "actualTotal2022": int(df22["Total Payout (USD)"].sum()),
        "actualTotal2026": int(df26["Total Payout (USD)"].sum()),
        "teamCount2022": TOURNAMENTS[2022]["team_count"],
        "teamCount2026": TOURNAMENTS[2026]["team_count"],
        "baseGuarantee2022": TOURNAMENTS[2022]["base_guarantee"],
        "baseGuarantee2026": TOURNAMENTS[2026]["base_guarantee"],
        "champion2022": {"team": champion22["Team"], "flag": flag_for(champion22["Team"]),
                          "total": int(champion22["Total Payout (USD)"])},
        "champion2026": {"team": champion26["Team"], "flag": flag_for(champion26["Team"]),
                          "total": int(champion26["Total Payout (USD)"])},
    }

    data = {
        "headline": headline,
        "teams": teams,
        "tierComparison": tier_comparison,
        "tierTotals": tier_totals,
        "overlap": overlap,
    }

    out_path = base_dir / "assets" / "data.js"
    out_path.write_text("window.WC_DATA = " + json.dumps(data, indent=2) + ";\n")
    print(f"Wrote {out_path} ({len(teams)} team-tournament rows, {len(overlap)} overlapping teams)")


if __name__ == "__main__":
    main()
