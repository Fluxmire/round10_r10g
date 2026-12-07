# Image to Three.js miner

Generates a Three.js module for a prompt image through the competition witness: drafts, selection, rewrites against
renders and a final pick, within the per-prompt budget. Every module is centered on the origin and scaled uniformly to
fit the unit cube.

Entry point: `main.py` -> `async generate(image, seed, witness) -> str | None`. The plan is `ACTIVE_PLAN` in
`miner404/versions.py`.

## Live run

```sh
uv venv --python 3.13 .venv-live
uv pip install --python .venv-live/bin/python -r requirements.txt
git clone --branch miner-runtime-v0.1.5 --depth 1 https://github.com/404-Repo/404-gen-subnet.git ../404-sdk
```

Create `witness.json` next to `main.py`, with `witness_url` set to `https://witness.subnet404.xyz` and
`proof_parameters` set to the absolute path of `404-sdk/witness-server/verifier/params`. Then:

```sh
.venv-live/bin/python main.py --prompts prompts.txt --seed PUBLISHED_SEED --wallet-name NAME --wallet-hotkey HOTKEY
```

## Credits

The pipeline is a fork of [TiltGilt/VertexLoom](https://github.com/TiltGilt/VertexLoom) at 2385ec1, itself built on
taohunter251/lark-ridge, SmoothTight/newvictor, Rabbit692/sedge-hollow and research-somthing-t/lumen-kit.

A budget reserve setting is adapted from the public round-5 submissions taohunter251/knot-stack and
bottleneck-earbud/plover-gate.

`miner404/patch.py` and the SEARCH/REPLACE edit format come from kaito0311/3d-gen-sub (MIT License, see `NOTICE.md`).

## F1 (claude_r7, 2026-11-24)
Base forge3d-4@646cfce6. Changes: `draft_keep=2` (two lineages, the second draft unmerged, Sol xhigh at step 1);
`pick_after=4` with `Pipeline.pick4` (T1v sheet4: the judge's stage-1 question on all four views, both orders, 2 calls);
steps 9-12 removed; gate notes kept per lineage and also given to steps 7-8; pose stand-up removed (yaw kept);
`uneven_groups` rejects a module whose main group is scaled unevenly (repair, then the uniform fallback) and the final
module is made uniform. `fit_rest` budgets both lineages before the pick.

## F1h (claude_r7, 2026-11-26)
Base F1 (above). Every change is in `miner404/versions.py`, `miner404/prompts.py` and three places in `miner404/pipeline.py`.

- **Growth clause** (`GROW`, `GROW_PATCH` in `prompts.py`; steps marked `info=('grow',)` in `versions.py`, steps 2-8): each
  such rewrite is asked, after fixing what differs, to add every visible feature of the target that the module still lacks, to
  add nothing the target does not show, and to come out longer than its parent. The patch steps get the same request for
  their edit blocks. A module above 48,000 characters (`GROW_CEILING`) gets no growth clause.
- **Size guidance** (`_GUIDANCE_CHAIN` in `prompts.py`): "a complete module is usually 6,000 to 8,000 tokens" now reads
  "a first draft is usually 6,000 to 8,000 tokens, and a finished module after several rewrites 12,000 to 16,000".
- **Shrink guard** (`Pipeline.advance`, `SHRINK_FLOOR = 0.9`): a rewrite whose code is more than a tenth shorter than its
  parent is dropped before the gate, so the parent stays and the two gate calls are saved.
- **No Astra steps** (`versions.py`): steps 1, 4 and 6 run on gpt-6.1-sol xhigh. In F1's run the Astra rewrites came out
  shorter than their parent 83% of the time (median 0.90 of the parent) at about 2.2 times the credits of a Sol xhigh rewrite.
- **Budget planning** (`MODULE_GROWTH` in `pipeline.py`): `fit_rest` plans for the larger modules.

The pipeline writes no geometry, pose, scale, colour, material or light itself: all four changes act on what the model is
asked to write or on which of the model's modules is kept.

Why (round_7t1/research/fable_f1h/REPORT.md):
- Official round 6, 18,584 duels: within a pair of miners the larger module wins, +40 (SE 11) margin per unit of log size
  ratio; +48 (SE 16) between pairs of near-equal miners.
- Of 17 themes in the judge's issue text, "simplified / less detailed" is the one it uses clearly more for the loser (26.0%)
  than for the winner (18.5%).
- In the judged A3 chain states (16 prompts, 5 depths, 2 opponents) the gain of a later step is the gain of the steps where
  the module grew: margin per step with size held fixed -0.2 to +1.0, margin per unit log size with the step held fixed
  about +90 to +100.
- F1's rewrites are size-neutral (median output/input 1.05 for Sol xhigh, 0.98 for Sol high, 0.90 for Astra).

## F1i (claude_r7, 2026-11-27)
F1h (above) pushed further: the growth clause also on step 1 (`versions.py`), `GROW_CEILING` 48,000 → 80,000 characters
(`pipeline.py`; F1h's finals were 40-65k characters, so the old ceiling stopped growth on most prompts), and `SAFETY`
0.06 → 0.03 (`budget.py`) to leave more of the 5M credits for the larger rewrites. Still no geometry, pose, scale, colour,
material or light written by the pipeline.

## F1k (claude_r7, 2026-11-27)
F1i (above) with two changes, both in `miner404/pipeline.py` (prompts in `miner404/prompts.py`, plan flag in
`miner404/versions.py`). Evidence: round_7t1/research/fable_f1k/REPORT.md.

- **Named-defect patch steps** (steps 7-8, `info=(..., 'named')`; `Pipeline.named_defects`, `top_defects`, `prompts.NAMED_*`):
  before the patch rewrite, one critique call (gpt-6.1-sol medium, about 20k credits) sees the target, its close-up, the
  module's four front close-ups and its grid, and lists the module's visible defects, each with the part, what is wrong and
  the fix with its target. The patch rewrite is then asked to fix the top two only (a third when it is at least severity 2)
  and to leave everything else as it is; this note replaces the gate notes and the growth clause of that step. F1i's gate
  decides keep or reject as before. When the critique does not fit the budget (its own worst case, or 40k credits next to
  the rewrite at its cheaper setting and the two gate calls; four call slots), fails, or names nothing, the step runs with
  F1i's generic patch prompt. In fable_f1k, 4 of 5 such patches were kept (mean gate gap +0.5) against +0.07 for F1i's
  steps 7-8.
- **Streak cap** (`STREAK_CAP = 2`, `Candidate.streak`, `Pipeline.run_steps` / `advance`): a module whose last two children
  were rejected in a row (by the gate or by the shrink guard) gets no further generic rewrite. Before the pick the other
  lineage goes on alone; when every lineage is capped the remaining generic steps are skipped without a call and the chain
  goes on at the pick and then at the named-defect patch steps (or ends, when those are done or do not fit). A kept child
  starts a new streak. In the F1-family chains a step after two or more rejections in a row was kept 17-25% of the time
  (86% after none).
- **Budget**: the critique calls are reserved and settled through the same `Budget` as every other call (60 calls,
  5M credits x (1 - `SAFETY` 0.03)), and `fit_rest` plans their worst case and typical cost (`NAMED_CALL_CREDITS`) for
  each patch step and counts only the lineages that still get rewrites.

- **No pose turn**: F1i's final yaw check (`Pipeline.posed`, `orient.rotated`) is no longer called, so the pipeline never
  rotates a module. It changed 0 of F1i's 16 finals.

The critique is told to name one part per defect and never to ask for the whole object to be turned, tilted, moved or
rescaled, nor for a change of lights or an overall colour shift. Every fix is written by the model inside the module; the
pipeline itself still writes no geometry, pose, scale, colour, material or light. Models: gpt-6.1-sol only.

## F1m (claude_r7, 2026-11-28)
The plan of the official round-7 winner (Olauge-Secret/whimbrel-carr-dub, itself a forge3d-4 fork), rebuilt on F1k's code
base (no file of it is copied), with F1's budget settings. Evidence for every line: round_7t1/research/fable_f1m (official
round-7 duels, 128 prompts, 43 challengers).

What changed against F1k
- **One lineage, thirteen judged steps** (`versions.py`: `draft_keep=1`, no `pick_after`; steps 10-13 are back, the last two
  as search/replace patches). F1's second lineage and its four-view pick are out of the plan: the lineage took 22% of the
  budget and no test of it, ours or official, showed a gain.
- **Detail line on steps 6-13** (`prompts.DETAIL_NUDGE`, `Step.nudge`, appended after the gate notes in `Pipeline.advance`):
  each of these rewrites first compares the photo with the current model for small visible details the model omits or
  renders too simply, adds or sharpens the most noticeable, and leaves shape, proportions, pose and colours alone.
- **gpt-6-astra high named on steps 2, 5 and 7 again** (Sol xhigh as their fallback), Sol max on step 6. The budget planner
  (`fit_rest`, unchanged) moves Astra steps to Sol xhigh, the last one first, whenever the rest of the chain would not fit.
  In round 7 the six audit-clean forks that beat the leader by 12 to 32 duels (of 128) all had exactly this pair: the detail
  line on seven or eight late steps and Astra named on these three steps. Forks on the same code with the detail line but
  no Astra, or with half of the detail steps given to colour and metal, scored -1 to +9.
- **No growth clause** (`info` has no `'grow'`; the module-size sentence of the build guidance and `MODULE_GROWTH` 1.15 are
  forge3d-4's again; shrink guard off, `SHRINK_FLOOR = 0`). Module size alone did nothing in round 7: the 16 forks whose
  modules were 17-28% larger than the leader's without that pair averaged -0.1 duels.
- **Gate notes on every step** (`info=('gate',)`), `keep_dark=True` (forge3d-4's switch: a part that looks dark in the grid
  is not lightened), draft critique on Sol high.
- **Budget** (the part that differs from the winner): `SAFETY` 0.03 stays (theirs 0.06); no credits are held back for an end
  stage (`end_reserve` 0 with one lineage: nothing is called after the last step; theirs about 178k); the step gate stays on
  Sol medium / 4,096 output tokens (theirs high / 16,384). Together about 0.5M credits more for rewrites, which the planner
  spends on keeping Astra steps and xhigh effort (`research/fable_f1m/sim_budget.py`).
- **Streak cap off** (`STREAK_CAP = 0`): F1k skipped all further rewrites after two rejections in a row; that would skip
  detail steps.
- **`miner404/powsafe.py`**: `-x ** 2` (a SyntaxError in JavaScript) is rewritten as `-(x ** 2)` before the module is
  rendered and stored, so the slip does not cost a repair call. Only parentheses are added, only outside strings and
  comments, and only where the sign is unary.
- **No pose code**: `orient.py`, `Pipeline.posed` and the pose prompt are deleted.

In the code, switched off (no judged result yet; each is one line to switch on for a judged comparison)
- F1k's named-defect patch: add `'named'` to the last step's `info` in `versions.py`.
- Rejected-change note (`REJECTED_KEPT = 2` in `pipeline.py`; `Candidate.rejected`, `change_list`, `prompts.REJECTED_NOTE`):
  after the gate rejects a rewrite, the next rewrite of that module is shown what the rejected one said it changed (prose
  lines only, the last two). No extra call.
- Shrink guard (`SHRINK_FLOOR = 0.9`) and streak cap (`STREAK_CAP = 2`).

Not taken from the round-7 field: text read-out before the drafts (the four forks with it scored 14-17 duels below the two
without), the draft merge that sees renders (F1f: -18.8 +- 13.6 in our own judged test; winners exist with and without),
strict "tie keeps the parent" gates, colour-only and metal-only steps, any pipeline pass on tone, metal, tilt or stand-up.

The pipeline writes no geometry, pose, scale, colour, material or light itself: every change above acts on what the model is
asked to write or on which of the model's modules is kept. `uneven_groups` / `uniform_groups` (F1) still refuse a
non-uniform scale on a group that holds most of the model. Models: gpt-6.1-sol and gpt-6-astra (both on `pricing.json`).

Tests: `round_7t1/loop_f1m/tests/test_f1m.py` (51 checks, no model calls), `tests/live_f1m.py` (one live detail step).
