# Plan, Gate, Verify, Stop: a lean engineering harness for PLE
*Why our richer v3.1 lost to the simple v1: ablation, cost and failure analysis on the 29 dev tasks*

**Commit SHA:** `9aa70b475d112b2971c25fb92455ebd1ac2b3b01`
**Repo:** https://github.com/yh594774855/ple-harness-corco (Apache-2.0) · **Declared model:** `google-cloud/gemini-3.8-flash`


## TL;DR
We built three harness versions and ran each through the official evaluator on the same open model. The **submitted version is the simplest (v1)**: an engineering system prompt, a deliverable gate, and an independent read-only verifier, on top of the official `custom-openai` engine. On all 29 dev tasks it scores a **mean reward of 0.206** (nemotron-3-ultra as generator and judge, 1 trial, 2 h budget). That works out to **$3.98 per task** at Gemini 3.8 Flash's locked prices. Our richer v3.1 (project corpus, early-finish audit, constraint register with rule checker, compaction fallback) scored **0.201 at $4.30**. It won big on single tasks (landscape-sheet-revision 0.10 → 0.95) but lost where context management dropped a schema (Section 2), so v3.1 is reported as an ablation.

## 1. Architecture (Figure 1)
![Figure 1. Architecture of the submitted v1 harness](fig1_architecture.png)

`serve.py` is a thin WebSocket entry (`taskbridge.py` from the kit). Everything else is in `harness.py` (v1, commit `cf55a4a`; the submitted `9aa70b4` is that tree plus `artifacts/`):

1. **Engineering system prompt.** The worker writes `/tmp/plan.md` first: every deliverable (path, name, format), required section, number, governing code and acceptance criterion. It then inventories the project, extracts text from PDF/DOCX/XLSX/CAD with Python, computes every number in a script with units in variable names, cites the clause or document behind each key value, keeps scratch in `/tmp` (graders read the whole deliverable tree), and writes a complete first version early.
2. **Deliverable gate.** Output paths are parsed from the instruction and checked in the task container. A final answer is refused while a required file is missing or empty.
3. **Independent verifier.** A fresh conversation with read-only tools gets the instruction and the deliverables, but not the worker's reasoning. It gets ≤15 % of the budget and at most 30 steps, and returns `PASS` or a defect list. If time remains, the worker gets one fix round. The final message must be self-contained (findings, numbers with units, file paths) because several graders read it.
4. **Engine.** The official sample engine handles streaming, retries, compaction at 120 k prompt tokens and the MCP catalog. `TIME_BUDGET_SEC=7200` is set in `submission.yaml`.

## 2. Insight & failure analysis (Figure 3)
![Figure 3. Failure breakdown on the 29 dev tasks](fig3_failure_breakdown.png)

Figure 3 splits each task's lost reward by the judge's per-criterion reasons. Across the 29 tasks the mean reward is 0.206. Of the 0.794 lost: **0.47 is on programmatic/metric graders** (design, routing, IFC, takeoff tasks), **0.19 is a required point the judge looked for and did not find**, **0.11 is a wrong value or conclusion**, and 0.03 is other. **No judge criterion failed because a deliverable was missing**, so the gate did its one job.

What the trajectories show:
- **Agents stop reading too early.** In v1, 12 of 29 tasks ended in under 5 minutes of a 2-hour budget. On landscape-sheet-revision the agent finished in 150 s, missed a binding condition in the governing approval, wrote to `/app/output` instead of the working directory, and the verifier said PASS. That earned 0.104. v2's workdir-relative path rule, pre-extracted corpus and early-finish source sweep turned the same task into 0.88 (v2), 0.86 (v3) and 0.95 (v3.1).
- **Omission beats error.** On the 13 judge-graded tasks, the failed criteria that say *"does not state / no mention"* outweigh the ones that say *"incorrect value"* by nearly 2:1 (0.19 vs 0.11 of the mean). Making sure every question has a visible answer matters more than extra arithmetic checks.
- **Hard gates are binary.** The four zeros in v1 are all hard-gate failures: wind-diaphragm-shear (file parses, but the design is not feasible across the wind scenarios, so the objective is paid at 0), two data-hall MEP routings (hard-clash and connectivity gates) and data-center-site-model (the grader could not extract solid bodies from the IFC). A design that is 95 % right scores exactly what an empty one does.
- **Context management can silently break a deliverable.** v3.1 scored 0 on seismic-diaphragm-shear where v1 scored 0.170. The agent read `templates/design_record.json` twice; then old tool results were cut and compaction replaced 175 messages with notes, right before it generated the files. The notes kept the numbers but not the template's key names, so it wrote its own schema (`collectors`, `chords` instead of `collector_lines`, `wall_lines`, `as_built_piers`). The grader's parser rejected the file (`parse_ok=False`). The gate only checks that the zip exists, and the verifier's reply was empty (the reasoning model spent its output on thinking), so nothing caught it. The fix is to pin template schemas into compaction notes and have the gate diff JSON keys against `templates/`. We deliberately did **not** apply it to the frozen, already-evaluated harness.

## 3. Engineering reasoning: what each control buys (Figure 4)
![Figure 4. Ablation on the six pilot tasks](fig4_ablation.png)

Each control answers a failure seen in a trajectory, tested on the same model:

| Version (commit) | Adds | Tasks | Mean | Cost/task |
|---|---|---|---|---|
| v1 `cf55a4a` (submitted) | prompt + gate + verifier | 29 | **0.206** | $3.98 |
| v2 `d13b61b` | corpus index, workdir paths, early-finish audit, stricter verifier | 5 (pilot) | 0.249 | $5.75 |
| v3 `f30a172` | constraint register + `check.py` rule loop for design tasks | 6 (pilot) | 0.223 | $4.36 |
| v3.1 `ba37951` | compaction fallback to the reasoning channel | 29 | 0.201 | $4.30 |

On the six pilot tasks, v1 → v3 went from **0.076 to 0.223**, and v3.1 reached 0.224. On the full set the gains did not hold. By task type, v3.1 improved the judge-graded tasks (0.278 → 0.315) but lost on metric-graded design and geometry tasks (0.149 → 0.109): seismic 0.17 → 0, roof-deck 0.21 → 0.07, foundation 0.16 → 0.08. Longer runs (24.9 vs 20.8 min mean) meant more compaction and more chances to lose a template detail. Single-trial variance is also large. The near-identical v3 and v3.1 trees differ by 0.043 per task on average across the six pilot tasks (eor-review-corrections 0.104 vs 0.0), and the same v1 tree scored 0.127 and 0 on wind-diaphragm-shear in two runs. The 0.005 gap between v1 and v3.1 is therefore well inside noise. We had fixed the rule in advance (higher full-set mean wins), so v1 is submitted. It is also the simpler harness, and it does not carry v3.1's schema-loss failure.

## 4. Cross-model generalizability
The harness has no model-specific code paths. We ran the v3.1 tree unchanged with a second model from a different vendor (Thinking Machines inkling-2-small) on a 10-task subset:

| Same 10 tasks | Generator | Mean | Cost/task* | Minutes/task |
|---|---|---|---|---|
| v1 | nemotron-3-ultra-550b-a55b | 0.153 | $4.34 | 22 |
| v3.1 | nemotron-3-ultra-550b-a55b | 0.215 | $4.73 | 29 |
| v3.1 | inkling-2-small | **0.301** | $6.10 | 71 |

*Token counts priced at Gemini 3.8 Flash rates, for comparison only. Costs here are on these 10 tasks, so they differ from the full-set figures in Section 3.

inkling worked much longer (71 min vs 29) and scored higher: landscape-sheet-revision 1.00, engineers-estimate-check 0.57 (nemotron 0.07), lv-cable-sizing 0.22 (nemotron 0.07). Most of its lead comes from those tasks; on fire-test-validation-memo and les-mesh-resolution it roughly matched v1. Both models scored 0 on wind-diaphragm-shear and data-hall-mep-routing (inkling also on heat-rejection-life-cycle-cost). Two different models failing the same hard gates points to the harness's missing geometry and optimisation tooling rather than the model. The controls transfer; a model that keeps working gets more from them.

## 5. Efficiency & scaling (Figure 2)
![Figure 2. Score vs projected cost](fig2_score_vs_cost.png)

- **Cost.** v1 averages 7.44 M input tokens (85 % served from cache), 176 k output tokens and 20.8 minutes per task. At the locked Gemini 3.8 Flash price that is **$3.98 per task**. Without prompt caching it would be $12.48, so caching is the single largest cost lever. The 29-task dev run would cost about $116.
- **Where the money goes.** The 15 cheapest tasks (all 13 judge-graded tasks are among them) earned a mean of **0.314 for $11 total**. The 14 most expensive design/geometry tasks earned **0.091 for $105**, and heat-rejection life-cycle cost alone used $17. The marginal dollar goes to tasks where hard gates decide the score. Spending more there without a feasibility checker buys little, which is why v3.1's extra spend did not pay off.
- **Scaling knobs.** `TIME_BUDGET_SEC` caps wall clock and cost, the verifier is capped at 15 % of it, and compaction at 120 k keeps prompts small. Stage 2 allows 6 h and 100 M tokens per task, and our runs use about 8 % of that token cap (7.6 M tokens per task). For the Pareto ranking we declared a low-priced sponsored model ($1.50 / $7.50 per M input / output tokens) and kept the harness lean rather than adding parallel sampling. All dollar figures are projections: nemotron token counts priced at Gemini 3.8 Flash rates; real Gemini token use will differ.

## 6. Reproducibility, models and judge (disclosure)
- **Generating model for the committed artifacts:** **nemotron-3-ultra-550b-a55b** (NVIDIA NIM, OpenAI-compatible proxy) for all 29 tasks, run `a1` on harness commit `cf55a4a`. The entry declares `google-cloud/gemini-3.8-flash` for Stage 2. We had no non-training access to it for dev runs: the free AI Studio tier trains on prompts and was quota-limited. As the competition FAQ allows, the dev artifacts therefore come from an open model.
- **Judge:** dev rewards were graded with **nemotron-3-ultra-550b-a55b, an open-weights model, as the judge**, not Claude Opus 5.5. Our model proxy served it under the grader's default judge alias `claude-opus-5-5-judge`, so `results.json` and `grade.slim.json` say `claude-opus-5-5`. That is only a label: every judge call went to nemotron. Absolute numbers are not comparable with Opus-judged scores (for example, the template's Pi + Opus 5.5 artifacts at 0.491).
- **Judge fix during the runs:** the reasoning judge sometimes spent its whole `max_tokens` thinking and returned an empty verdict (3 of 4 calls on one task). From **2026-12-31 04:35 UTC** our proxy gives judge calls the full token cap and retries an empty `length` verdict once with thinking disabled. 12 tasks of the submitted run were graded before that, 7 of them with judge criteria, and may be **slightly under-scored**; we left them as graded.
- **Timeout:** dev runs used `TIME_BUDGET_SEC=7200` (**2 h per task**) instead of the tasks' longer limits, to fit GitHub-hosted runners and the shared API quota. The same value ships in `submission.yaml`.
- **Which commit made which artifacts:** `cf55a4a` (v1) produced every committed artifact (run a1, 29/29). `d13b61b` (v2) and `f30a172` (v3) produced only pilot runs b2/b3. `ba37951` (v3.1) produced runs f1 (29 tasks) and j1 (inkling, 10 tasks), used for the ablation and cross-model tables but not committed. The submitted commit `9aa70b4` has exactly the `cf55a4a` harness tree plus `artifacts/` merged with `python -m kit artifacts <entry> --from <run>`. `kit check` and `kit artifacts` pass on it.
- **Infrastructure:** one GitHub Actions job per dev task running the official `eval/run.py --trials 1`; rubric text was scrubbed from published result branches.

## 7. Limitations and next steps
- One trial per configuration. Repeat pairs differ by about 0.04 per task (up to 0.13), so small differences between configurations are noise.
- A local judge gives different absolute numbers from Opus 5.5.
- The largest loss (0.47 of 0.79) is on hard-gate design tasks. The next version would add a feasibility checker per design family (clash and IFC validation, load-scenario sweep) before writing.
- Compaction notes should pin template schemas, and the gate should check JSON keys against `templates/`. Both are one-day fixes that the seismic trace motivates directly.
- Keep v2's corpus index and early-finish audit (the largest single-task gains), but enable them only for judge-graded document tasks.
