import collections
import csv

import matplotlib.pyplot as plt

INPUT_FILE = "scored_companies.csv"
OUTPUT_FILE = "score_distribution.png"
SHORTLIST_CUTOFF = 70
BAR_COLOUR = "#257de0"

scores = []

with open(INPUT_FILE, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        scores.append(int(row["score"]))

counts = collections.Counter(scores)
values = sorted(counts)
heights = [counts[value] for value in values]
shortlist = sum(1 for s in scores if s >= SHORTLIST_CUTOFF)

figure, axes = plt.subplots(figsize=(9, 5))
axes.bar(values, heights, width=4, color=BAR_COLOUR)

for value in values:
    axes.text(value, counts[value] + 1, str(counts[value]),
              ha="center", fontsize=9, color="#555555")

axes.axvline(SHORTLIST_CUTOFF - 2.5, color="#555555", linewidth=1, linestyle="--")
axes.text(SHORTLIST_CUTOFF - 1.5, max(heights) * 0.9,
          f"shortlist: {shortlist} companies", fontsize=9, color="#555555")

axes.set_title(
    f"ICP score distribution: {len(scores)} active German companies\n"
    f"{shortlist} scored {SHORTLIST_CUTOFF} or above",
    fontsize=12,
    loc="left",
)
axes.set_xlabel("ICP score")
axes.set_ylabel("companies")
axes.set_xticks(values)
axes.spines["top"].set_visible(False)
axes.spines["right"].set_visible(False)
axes.grid(axis="y", color="#e6e6e6")
axes.set_axisbelow(True)

figure.tight_layout()
figure.savefig(OUTPUT_FILE, dpi=150)
print("wrote", OUTPUT_FILE)