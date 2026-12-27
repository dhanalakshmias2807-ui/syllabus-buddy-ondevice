# Part C: Which private universities are the best fit for an AI enabled campus?

**Sheet:** [`university_scores.csv`](university_scores.csv) (25 universities, every score shown).
**Script:** [`score_universities.py`](score_universities.py) (run it and you get the same numbers).
**Raw data:** [`nirf_2025_private_candidates.csv`](nirf_2025_private_candidates.csv).

## Where the data comes from (public only)

Everything comes from the Ministry of Education's **NIRF 2025** rankings (released 4 Sep 2025):

- [NIRF 2025 University ranking](https://www.nirfindia.org/Rankings/2025/UniversityRanking.html): overall score plus 5 sub-scores
- [NIRF 2025 Engineering ranking](https://www.nirfindia.org/Rankings/2025/EngineeringRanking.html): engineering rank

**Who is in the list:** every **private** university that appears in **both** the NIRF 2025 University top 100 **and** the Engineering top 100. That gives 26. I kept the best 25, so Vellore Institute of Technology was cut at 26th.

(For Manipal Academy of Higher Education, the engineering rank is that of its Manipal Institute of Technology.)

## My main idea

The best customer is **not** simply the highest-ranked university.

Coding Pro sells an AI enabled campus: a Centre of Excellence in AI & Data Science, AI exams, AI interviews and job preparation. The best customer is a university that has all three of these:

1. **It can say yes quickly:** it already runs a solid engineering school and has the students and money for it.
2. **It has a real problem to fix:** placements, research or brand are not yet where it wants them.
3. **It is not already "done":** the top brands (BITS, VIT, MAHE) already have strong placements and in-house AI programs, so they gain less.

## The 5 features I scored

Each feature is scaled from 0 to 100 across the 26 universities (min–max). The fit score is a weighted sum.

| Feature | Weight | How it is measured | Why it matters |
|---|---|---|---|
| Engineering base | 25% | 101 minus NIRF Engineering rank | A strong engineering school means an AI & DS program can start fast |
| Scale & resources | 20% | NIRF "Teaching, Learning & Resources" (TLR) score | More students and faculty mean a bigger program and the budget to pay |
| Placement gap | 25% | 100 minus NIRF "Graduation Outcomes" (GO) | AI interviews and job prep exist to raise placements, the thing VCs are judged on |
| Research gap | 15% | 100 minus NIRF "Research & Professional Practice" (RPC) | A Centre of Excellence produces projects and papers |
| Brand gap | 15% | 100 minus NIRF "Perception" | "India's AI enabled campus" is a strong story for admissions |

## Why the top 5 are at the top

| # | University | Fit | Why |
|---|---|---|---|
| 1 | **UPES, Dehradun** | 67.6 | Good engineering (NIRF Engg #43) but the **lowest Graduation Outcomes in the list (60.8)** and low perception (31.7). It has a big need and can pay. |
| 2 | **Manipal University Jaipur** | 65.0 | Part of the Manipal group (budget, decision makers), Engg #58, but low perception (29.0) and research (33.8). Jaipur campus wants its own identity. |
| 3 | **BIT Mesra, Ranchi** | 63.0 | Strong engineering name (Engg #51) but **the lowest perception in the list (25.1)** and modest outcomes (65.5). An AI campus refreshes an old brand. |
| 4 | **Kalasalingam, Tamil Nadu** | 61.1 | Engg #33 and good resources (TLR 70.4), but low research (36.4) and perception (37.3). It has the means but needs a differentiator. |
| 5 | **SASTRA, Thanjavur** | 61.0 | High resources (TLR 71.8) and Engg #40, with low research (36.5) and perception (35.9). It is a strong school outside big metros and needs visibility. |

**Who scored low, and why that's okay:** VIT (26th), MAHE (24th) and Amrita (19th) are excellent universities. But their placements and brand are already strong, so an AI enabled campus is a "nice to have" for them, not a "must have".

## Limits (being honest)

- NIRF scores are a proxy. They do not tell us budget, whether a university already has an AI partner, or who the decision maker is.
- I only used universities that take part in NIRF. Many fast-growing private universities do not, so a next step is to add them using AISHE and NAAC data.
- The weights are my judgment. The script makes it easy to change them and see how the ranking moves.
- Bengaluru note: Jain (22nd) and Christ (21st) are close to me, so they would be easy for an in-person first demo, even though their scores are lower.
