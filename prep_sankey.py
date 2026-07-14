"""
FAERS -> Tableau Sankey viz extension
=====================================
Drug Class -> Reaction -> Outcome

The Tableau Sankey extension wants WIDE format: one column per level,
plus a measure. Not source/target.

Output: sankey_levels.csv
  Drug Class | Reaction | Outcome | Reports | Flow Type

In Tableau: drag the 3 dimensions to LEVEL, SUM(Reports) to LINK.

Run:  python prep_sankey.py
"""

import pandas as pd

IN_FILE = "fda_adverse_events_2015_2026_CLEAN.csv"
TOP_CLASSES = 6
TOP_REACTIONS = 8

df = pd.read_csv(IN_FILE, low_memory=False)
print(f"loaded {len(df):,} rows")


# --- 1. drop Unknown drug classes ------------------------------------------
before = len(df)
df = df[df.pharm_class != "Unknown"].copy()
print(f"dropped {before-len(df):,} Unknown pharm_class "
      f"({(before-len(df))/before:.1%}) -> {len(df):,} remain")


# --- 2. severity hierarchy (one outcome per report, no double-counting) -----
# is_fatal / is_hospitalized / is_life_threat OVERLAP.
# ~28,000 reports are both fatal AND hospitalized. Walking worst-first
# with elif guarantees each report is counted exactly once.
def severity(r):
    if r.is_fatal:
        return "Fatal"
    if r.is_life_threat:
        return "Life-threatening"
    if r.is_hospitalized:
        return "Hospitalized"
    if r.serious == "Yes":
        return "Other serious"
    return "Non-serious"


df["Outcome"] = df.apply(severity, axis=1)
print("\noutcomes:")
print(df.Outcome.value_counts().to_string())


# --- 3. tidy the names ------------------------------------------------------
# "Tumor Necrosis Factor Blocker [EPC]" -> "Tumor Necrosis Factor Blocker"
df["Drug Class"] = (df.pharm_class
                      .str.split(";").str[0]
                      .str.replace(r"\s*\[.*", "", regex=True)
                      .str.strip())
df["Reaction"] = df.primary_reaction.str.strip()


# --- 4. keep the top N ------------------------------------------------------
top_c = df["Drug Class"].value_counts().head(TOP_CLASSES).index
top_r = df["Reaction"].value_counts().head(TOP_REACTIONS).index
kept = df[df["Drug Class"].isin(top_c) & df["Reaction"].isin(top_r)]

print(f"\nkept top {TOP_CLASSES} classes x top {TOP_REACTIONS} reactions "
      f"-> {len(kept):,} rows ({len(kept)/len(df):.1%} of filtered data)")
print("\nclasses: ", list(top_c))
print("reactions:", list(top_r))


# --- 5. aggregate to one row per path ---------------------------------------
# Each row is a complete journey: class -> reaction -> outcome, with a count.
# The extension reads the three columns as three Levels and draws the flow.
levels = (kept.groupby(["Drug Class", "Reaction", "Outcome"])
              .size().reset_index(name="Reports")
              .sort_values("Reports", ascending=False))

# "Drug ineffective" = the drug NOT WORKING, not the drug causing harm.
# Keep it flagged so you can colour it differently and not mislead the reader.
levels["Flow Type"] = levels.Reaction.str.contains(
    "ineffective", case=False).map({True: "Therapeutic failure",
                                    False: "Adverse reaction"})

levels.to_csv("sankey_levels.csv", index=False)
print(f"\nwrote sankey_levels.csv -> {len(levels)} paths, "
      f"{levels.Reports.sum():,} reports")
print()
print(levels.head(12).to_string(index=False))
