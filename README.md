# The loudest adverse reactions aren't the deadliest

**A Sankey analysis of 528,000 FDA adverse event reports**

![Dashboard](images/dashboard.png)

🔗 **[Explore the interactive chart on Tableau Public →](YOUR-TABLEAU-LINK)**

`Python` `pandas` `Tableau` `FAERS` `Pharmacovigilance`

---

## The question

Which drug classes carry the most serious risk?

The obvious method is to count reports and rank them. That method is wrong, and this project is mostly about why.

## TL;DR

**Volume and severity run in opposite directions.**

- **Atypical antipsychotics** are **49.3%** of all reports — half the chart. Only **3.7%** are fatal.
- **Kinase inhibitors** are **7.5%** of reports. **60.8%** are fatal.
- **Gynaecomastia** is the fattest ribbon on the chart (41.0%). **77%** of it ends in *non-serious*.
- **Gastrointestinal haemorrhage** is 24.4% of reports, **41.5% fatal**, and **zero** non-serious. It alone accounts for **53.8% of every death** in the chart.

The most-reported reaction is almost never dangerous. The dangerous ones are rare — which is exactly what makes them dangerous. Rank by report count and you get the risk precisely backwards.

---

## Why a Sankey

A Sankey shows where a quantity goes as it moves from one state to another. Three ingredients:

| | |
|---|---|
| **Source** | where things start |
| **Target** | where things end up |
| **Value** | how much — this becomes the ribbon's thickness |

The width of every ribbon is proportional to the amount flowing through it. That's the whole idea.

A bar chart tells you *how many*. A Sankey tells you how many, where they came from, and where they went — all at once. It's specifically good at three things a bar chart hides:

- **Splits** — one group fanning out into many outcomes
- **Merges** — many groups converging on one outcome
- **Leaks** — where you're losing things, because the ribbon visibly shrinks

The data has a real chain of consequence in it:

**💊 Drug class → ⚠️ Reaction → 🏥 Severity outcome**

---

## The data

**[FDA Adverse Event Reporting System (FAERS), 2015–2026](https://www.kaggle.com/datasets/kanchana1990/fda-drug-adverse-event-reports-2015-to-2026-faers)** — 528,000 rows × 30 columns. US Government public domain.

Each row is one adverse event report, filed by a doctor, a pharmacist, a patient, or a drug company. Someone told the FDA that a person took a drug and something bad happened.

**Final chart: 12,057 reports** · 4 drug classes · 6 reactions · 4 outcomes

---

## Method

**1. Dropped unknown drug classes.** `pharm_class` is 44.6% "Unknown" (235,513 rows). Dropped, leaving 292,487.

**2. Built a severity hierarchy.** The seriousness flags are *not* mutually exclusive — 28,000 reports are both fatal and hospitalised. Counting them side by side inflates outcomes by 21% and breaks the rule a Sankey must obey: the ribbons have to sum.

```
Fatal → else Life-threatening → else Hospitalized
      → else Other serious → else Non-serious
```

**3. Cleaned the class names.** `Tumor Necrosis Factor Blocker [EPC]` → `Tumor Necrosis Factor Blocker`.

**4. Selected the top 4 drug classes** by volume. Two smaller classes rendered as unlabellable slivers and were excluded (6.3% of reports).

**5. Hand-picked 6 reactions.** *Not* top-N. Three clinically severe (death, GI haemorrhage, pneumonia), one high-volume-but-mild (gynaecomastia), two non-harm (drug ineffective, off-label use). See the method note below for why that distinction matters.

**6. Excluded "Life-threatening"** from the outcome column — only 57 reports (0.5%), a hairline. A direct consequence of the hierarchy: a report only counts as life-threatening if it wasn't *also* fatal.

---

## Findings

### Drug classes — volume runs against lethality

![Crosstab](images/crosstab.png)

| Drug class | Reports | Share | Fatal | Hospitalised | Other serious | Non-serious |
|---|---|---|---|---|---|---|
| Atypical antipsychotic | 5,943 | **49.3%** | **3.7%** | 2.0% | 21.2% | 73.2% |
| Factor Xa inhibitor | 3,116 | 25.8% | 42.7% | 54.5% | 2.3% | 0.4% |
| TNF blocker | 2,097 | 17.4% | 8.4% | 12.8% | 28.9% | 49.9% |
| **Kinase inhibitor** | 901 | **7.5%** | **60.8%** | 17.4% | 8.9% | 12.9% |

The biggest class is the safest. The smallest is by far the deadliest.

### Reactions — the same inversion

| Reaction | Reports | Share | Fatal | Hospitalised | Non-serious |
|---|---|---|---|---|---|
| **Gynaecomastia** | 4,941 | **41.0%** | **0.1%** | 0.9% | **77.0%** |
| **GI haemorrhage** | 2,945 | 24.4% | **41.5%** | 56.2% | **0.0%** |
| Drug ineffective | 1,373 | 11.4% | 0.7% | 8.1% | 67.2% |
| Off label use | 1,285 | 10.7% | 4.8% | 11.6% | 61.3% |
| Death* | 887 | 7.4% | 100% | — | — |
| Pneumonia | 626 | 5.2% | 14.5% | 45.5% | 0.8% |

\* "Death" exists as a reaction *term* in FAERS as well as an outcome. Its 100% fatality is tautological. Retained and flagged — the coding quirk is itself worth knowing.

**Gastrointestinal haemorrhage has zero non-serious outcomes.** Not a single benign bleed in 2,945 reports.

### Where the deaths come from

| Reaction | Share of all fatal outcomes |
|---|---|
| **Gastrointestinal haemorrhage** | **53.8%** |
| Death (as a reported term) | 39.0% |
| Pneumonia | 4.0% |
| Off label use | 2.7% |
| Drug ineffective | 0.4% |
| Gynaecomastia | **0.1%** |

### The largest path in the chart

**Atypical antipsychotic → Gynaecomastia → Non-serious**
3,806 reports. **31.6% of everything.** And it ends in *"nothing bad happened."*

---

## Known signals the chart reproduces

The chart independently surfaces three documented, mechanistically explicable safety signals — with no prior knowledge encoded in the analysis:

| Drug class | Reaction | Mechanism |
|---|---|---|
| Atypical antipsychotics | Gynaecomastia | Raised prolactin → breast tissue growth |
| Factor Xa inhibitors | GI haemorrhage | Anticoagulation → bleeding |
| TNF blockers | Pneumonia | Immunosuppression → infection risk |

This is the validation step. A method that recovers what's already known is a method you can begin to trust on what isn't.

---

## Data quality findings

**1. The seriousness flags overlap.** Fatal (54,301), Hospitalized (188,042) and Life-threatening (22,871) sum naively to 265,214 — but only 218,977 distinct reports carry any flag. 28,000 are both fatal *and* hospitalised. Naive counting invents ~46,000 patients who don't exist. Resolved with the severity hierarchy.

**2. Missingness is concentrated where it hurts.** `pharm_class` — stage 1 of the chart — is 44.6% Unknown. Unlikely to be random: class labels go missing when the reporter didn't name the drug precisely, which correlates with patient-filed rather than clinician-filed reports. Dropping them may drop a whole reporter population. Filtered anyway; the caveat is stated rather than buried.

**3. The top "adverse reaction" isn't an adverse reaction.** The most-reported reaction across the full dataset is **"Drug ineffective"** — the drug simply not working. That's therapeutic failure, not a safety event. Left unflagged it becomes a fat ribbon and the reader concludes the drugs are harming people, when the biggest *complaint* is that they didn't help.

**4. The file is a stratified sample, not a census.** All 44 quarters contain **exactly 12,000 rows**. Standard deviation: zero. Real FAERS volume has grown substantially since 2015. Any chart of reports over time would be a flat line *by construction* — a picture of the sampling rule wearing a finding's clothes. All temporal analysis excluded.

---

## Method note: how a filter deleted a finding

While iterating, I filtered reactions to the **top N by volume** to reduce clutter. Reasonable — except volume and severity are inversely related here, so the most-reported reactions are the mild ones.

The filter removed **gastrointestinal haemorrhage** — the source of 53.8% of all deaths in the chart — and 72% of reports along with it. The Fatal block collapsed to a sliver. I had produced a cleaner chart about a drug safety database that no longer contained any drug safety.

**Resolution:** replaced volume-ranked filtering with a hand-curated selection, chosen for what each reaction demonstrates rather than how often it occurs. I now verify after every filter change that the known safety signals survive.

---

## Design decisions

**Colour is a scarce resource.** Three levels, but only Outcome has an inherent good-to-bad ordering. So only Outcome carries a loaded palette (crimson → orange → grey); drug class and reaction stay muted. An earlier version applied a red/amber/green palette across all levels, which coloured "gastrointestinal haemorrhage" green and "gynaecomastia" red — attractive, and precisely backwards.

**Non-serious is the palest block on the chart.** It's the largest category (45.8%) and it means nothing bad happened. It should recede, not glow. This single choice is what makes the volume-vs-severity inversion visible at a glance.

---

## ⚠️ The caveat that governs everything

**FAERS is voluntary and unverified.** A report does **not** establish that the drug caused the reaction.

- Sick patients take more drugs *and* experience more adverse events — that alone produces correlation without causation.
- Reporting rates are shaped by media attention, litigation, and time on market.
- **Kinase inhibitors treat cancer.** High mortality among cancer patients is expected regardless of the drug.
- The 60.8% figure is **conditional on the six reactions selected**. Across all reactions in the file it's 35.9%. The curation amplifies severity, by design — reactions were chosen for clinical relevance, not frequency.

**This analysis identifies where to look. It does not identify why.** These are signals worth investigating, not conclusions.

---

## Reproduce it

```bash
# 1. Download the dataset from Kaggle
#    kanchana1990/fda-drug-adverse-event-reports-2015-to-2026-faers
#    → fda_adverse_events_2015_2026_CLEAN.csv

# 2. Install and run
pip install pandas
python src/prep_sankey.py

# 3. Output: sankey_levels.csv
```

Then in **Tableau 2024.2+**:
1. Connect to `sankey_levels.csv`
2. Marks card → mark type dropdown → **Add Extension** → **Sankey**
3. Drag `Drug Class`, `Reaction`, `Outcome` onto **Level** (in that order)
4. Drag `SUM(Reports)` onto **Link**
5. Apply the filters: 4 drug classes, 6 reactions, 4 outcomes

---

## Repo structure

```
faers-drug-safety-sankey/
├── README.md
├── data/
│   └── sankey_levels.csv       # aggregated output (small)
├── src/
│   └── prep_sankey.py          # cleaning + severity hierarchy
└── images/
    ├── dashboard.png
    └── crosstab.png
```

The raw 35 MB FAERS file is **not committed** — download it from Kaggle.

---

## What I'd do next

- **Disproportionality analysis** — PRR and ROR per drug–reaction pair, to move from raw counts to statistical signal detection. That's what pharmacovigilance teams actually use.
- **Denominators** — report counts mean little without prescription volume. A drug prescribed 10 million times generates more reports than one prescribed 10,000 times, regardless of safety.
- **A second Sankey by indication** — the same data from the patient's side: *people treated for rheumatoid arthritis → what went wrong → how it ended.*

---

*Data: FDA Adverse Event Reporting System, 2015–2026. US Government public domain, accessed via Kaggle.*
