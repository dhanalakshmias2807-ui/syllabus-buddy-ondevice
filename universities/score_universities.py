"""Score private Indian universities for fit with an "AI enabled campus" (Coding Pro).

Data: official NIRF 2025 tables (University + Engineering), Ministry of Education.
  https://www.nirfindia.org/Rankings/2025/UniversityRanking.html
  https://www.nirfindia.org/Rankings/2025/EngineeringRanking.html
Candidates: every PRIVATE university that is in BOTH the NIRF 2025 University top 100
and the Engineering top 100 (26 found). We keep the best 25.

Idea: the best customer is NOT simply the highest-ranked university.
It is a big private university that already runs engineering, can afford a program,
and still has room to grow on placements, research and brand. That is exactly what an
AI enabled campus (AI exams, AI interviews, job preparation, Centre of Excellence) fixes.
"""
import csv
from pathlib import Path

HERE = Path(__file__).parent

# feature: (weight, why)
FEATURES = {
    "engineering_base": (0.25, "Already runs a strong engineering school (NIRF Engineering rank), so an AI & DS Centre of Excellence can start fast"),
    "scale_resources":  (0.20, "NIRF Teaching, Learning & Resources score: more students, faculty and money to fund a campus-wide program"),
    "placement_gap":    (0.25, "100 minus NIRF Graduation Outcomes: room to improve placements, which AI interviews and job prep target"),
    "research_gap":     (0.15, "100 minus NIRF Research score: an AI Centre of Excellence helps research output"),
    "brand_gap":        (0.15, "100 minus NIRF Perception: an 'AI enabled campus' story helps admissions and brand"),
}


def minmax(values):
    lo, hi = min(values), max(values)
    return [100 * (v - lo) / (hi - lo) if hi > lo else 50 for v in values]


def main():
    rows = list(csv.DictReader(open(HERE / "nirf_2025_private_candidates.csv", encoding="utf-8")))
    raw = {
        "engineering_base": [101 - int(r["nirf_engg_rank"]) for r in rows],
        "scale_resources": [float(r["TLR"]) for r in rows],
        "placement_gap": [100 - float(r["GO"]) for r in rows],
        "research_gap": [100 - float(r["RPC"]) for r in rows],
        "brand_gap": [100 - float(r["Perception"]) for r in rows],
    }
    norm = {k: minmax(v) for k, v in raw.items()}
    for i, r in enumerate(rows):
        for k in FEATURES:
            r[k] = round(norm[k][i], 1)
        r["fit_score"] = round(sum(FEATURES[k][0] * norm[k][i] for k in FEATURES), 1)
    rows.sort(key=lambda r: -r["fit_score"])
    for i, r in enumerate(rows, 1):
        r["fit_rank"] = i
    top = rows[:25]

    cols = ["fit_rank", "name", "city", "state", "fit_score"] + list(FEATURES) + \
           ["nirf_univ_rank", "nirf_engg_rank", "TLR", "RPC", "GO", "Perception"]
    with open(HERE / "university_scores.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(top)
    print(f"{'#':>2} {'University':<55} {'Fit':>5}")
    for r in rows:
        print(f"{r['fit_rank']:>2} {r['name'][:55]:<55} {r['fit_score']:>5}" + ("   (cut: 26th)" if r["fit_rank"] == 26 else ""))


if __name__ == "__main__":
    main()
