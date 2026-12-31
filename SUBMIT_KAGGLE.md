# Kaggle submission sheet: PLE "Agent Harness on Physical-Engineering's Last Exam"

Competition: https://www.kaggle.com/competitions/physical-engineerings-last-exam → Writeups → New Writeup
Deadline: 2027-01-06 07:59 CST (= 2027-01-05 23:59 UTC). Un-submitted drafts are not judged.

| Field | Value |
|---|---|
| Title | Plan, Gate, Verify, Stop: a lean engineering harness for PLE |
| Subtitle | Why our richer v3.1 lost to the simple v1: ablation, cost and failure analysis on the 29 dev tasks |
| Track | The rules list one track (Stage 1 writeup → Stage 2 hidden tasks). If the form shows a track picker, pick the only/main track |
| Project Links | https://github.com/yh594774855/ple-harness-corco |
| Commit SHA (first line of body) | 9aa70b475d112b2971c25fb92455ebd1ac2b3b01 |
| Body | WRITEUP_final.md from the `**Commit SHA:**` line down (title/subtitle go in their own fields). About 1,960 words by `wc`, 1,850 not counting punctuation-only tokens; limit is 2,000 |

## Media Gallery (in this order)
1. `cover.png` (1600×900) — cover image / thumbnail. Caption: "Plan the deliverables, gate them, verify, then stop."

## Figures (upload and place inline where WRITEUP_final.md has `![...](file)`)
| # | File | Placed in | Caption |
|---|---|---|---|
| Fig 1 (required: architecture) | fig1_architecture.png | §1 Architecture | Figure 1. Submitted v1 harness (cf55a4a): engineering prompt → worker → deliverable gate → independent read-only verifier → one fix round, on the official custom-openai engine. |
| Fig 2 (required: score vs cost) | fig2_score_vs_cost.png | §5 Efficiency & scaling | Figure 2. Left: mean dev reward vs projected cost per task for each configuration (n shown). Right: per-task reward vs cost for the submitted v1. Cost = token counts × Gemini 3.8 Flash locked price. |
| Fig 3 (required: failure breakdown, 29 tasks) | fig3_failure_breakdown.png | §2 Insight & failure analysis | Figure 3. Where each of the 29 dev tasks lost reward: metric/gate graders 0.47, required point omitted 0.19, wrong value 0.11, other 0.03, missing deliverable 0.00 (mean 0.206 earned). |
| Fig 4 (extra: ablation) | fig4_ablation.png | §3 Engineering reasoning | Figure 4. Ablation of v1/v2/v3/v3.1 on the six pilot tasks, same model (0 = scored zero, n/r = not run). |

## Before pressing Submit
- Body starts with the SHA line; repo link added under Project Links.
- Image links in the markdown (`fig*.png`) must be replaced by Kaggle's uploaded image references (or insert via the editor's image button at each spot).
- Do not edit the repo main branch after submitting (SHA 9aa70b4 is pinned; kit check + kit artifacts passed on it in Actions run check/nemo/fin1).
