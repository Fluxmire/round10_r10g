"""R10-G (2026-12-07): R10-F with 2 drafts (plain, proportions) in place of 3, steps 1-9 only (patch steps 10-11 dropped) so
every step keeps gpt-6.2-sol xhigh inside $3, and the merge base taken from the shuffled two-order select instead of
the critique (R10-F's critique chose its last draft on 10/16 prompts). Measured R10-F stage costs: drafts 133k each,
merge block ~235k (3 drafts), read-out ~50k, select+gates ~150k, xhigh step ~180-240k.
R10-F: R10-C with 3 drafts (plain, proportions, plain) + critique + merge (godwit / GimbalYard lever); the budget fit drops late steps.
R10-C (2026-12-06) = R10-B with every Sol call (draft, read-out, rewrites, repairs) on gpt-6.2-sol; the Terra gate is unchanged.
R10-B (2026-12-06) = F1z at the round-10 budget ($3 = 3,000,000 credits per prompt): depth, one lineage.
- 1 Sol-high draft, the photo read-out, the F1y pose check after the draft and step 4, F1z's 3-view Terra gate.
- 11 single-candidate Sol xhigh steps; no Astra (about 0.4-0.5M per step, a sixth of the new budget) and no Sol max step.
  Detail nudge + photo zooms on steps 6-11, patch rewrites on 10-11. The planner (fit_rest) lowers late xhigh steps to high
  when the remaining budget will not hold them.
- pricing.json credits_per_prompt 3,000,000; SAFETY 0.03 -> 0.05 (150k held back).
Question it answers (with R10-C): at $3, does one deep lineage hold up against the $5 leader, and does gpt-6.2-sol (same
price as 6.1-sol) beat 6.1-sol on the same plan.
Earlier F1z docstring follows.
F1z (2026-12-05) = F1y + three levers from the round-8 data mining (scratchpad mine8/) and the gate replay.
- gate: a third Terra ask on the judge's front_below view (parent first, request id +9), mean of 3 gaps >= -0.4 keeps.
  front_below is the most decisive official S1 angle (top-6 minus F1s +15.5 votes/128). Offline replay on stored
  GLM-labelled gate duels (no new calls): kept value vs left+right: F1r +1 [-7,+10] (n 239), F1s +3 [-1,+7] (n 130),
  pooled +4 [-6,+15]; left+below in place of right was worse (pooled -5); threshold -0.7 worse on F1r (-9 [-16,-3]).
  Cost: +50% gate calls (~+0.06M credits per prompt).
- detail nudge (steps 6-13): real geometry for small features, one material per visibly different surface, 48-64 radial
  segments on prominent curved parts, inside the existing 60k-vertex / 120-draw-call budget. Round 8: with size fixed,
  vertices/draw calls/materials each +11..+18 per log unit; F1s had fewer vertices than the top entrants (~-2.7/128).
- construction rules (all module-writing calls): never MeshPhysical transmission (-15/128 when one side used it),
  LatheGeometry only for parts clearly turned about one axis (-10/128, correlational), repeated small details placed on an
  index pattern, not pseudo-random scatter (weak). Model-facing text only; no pipeline pass (audit).
Earlier F1y docstring:
F1y (2026-12-05) = F1x + a render-only pose check (pose.py; no model call, one 28-view 96px preview per check).
- after the draft and after step 4 the module is rendered from 24 cameras around it plus the judge's four front cameras;
  its outlines are matched with the photo's outline (bbox-normalised IoU). A gross gap only (best - judge-camera IoU >= 0.25
  and best >= 0.5) leaves a measured note on the module for its next two rewrites: one rigid rotation of the whole object
  on the root, either about Z (the photo's object lies diagonally / is turned in the picture plane, e.g. a knife built
  level) or about Y (the photo shows the module's side or back, level camera >= 60 degrees from the front). Camera height never
  fires (matches from the above ring are ignored).
- the step gate still decides whether the rotated child is kept.
- prompts: the pose rule now allows a photo-matched rigid rotation of the whole object and keeps a diagonal long object
  diagonal; tilting just toward a camera stays forbidden (owner notice 2026-12-02: photo-matched pose OK).
Why: round-8 official modules (500 duels): outline IoU in general is no signal (r = +0.06), but the side with a gross pose
gap went 0/1/3 (entrant) and 1/5/7 (leader) against the side without; ~3-5% of modules; expected +2..+4 per 128.
Earlier F1x docstring:
F1x (2026-12-04) = F1w (depth) cut to 13 steps + the photo read-out + fern-causeway's render robustness. Aimed at the
round-9 king 5EbyYoRT (shakespeare1630/fern-causeway @45e53264 = whimbrel's 13-step plan + a two-read text read-out + render
tiling/retries), which beat F1w (6W/9D/9L, -12.5 on dev24) and F1v (-12.5) on our dev prompts; its wins were mostly label
text, key layouts, printed art, colour/finish and missing counted parts.
- the read-out: a Sol-high read of texts, countable parts, colours/finishes and proportions; a Sol-max second read
  transcribes the texts on its own and confirms or rejects each other claim; only agreed items are appended to every
  module-writing system text (pipeline.read_photo). Model-facing facts only: no pipeline colour/metal pass (audit).
- render robustness: per-view tiling on a timed-out preview, 502/504 handled as 500, 429 waited out (up to 60 times)
- steps: F1w's 1-13 (Astra on 2, 5, 7; Sol max on 6; Sol xhigh elsewhere), detail line + photo zooms on 6-13, patch on
  12-13 (whimbrel's/the king's 13 steps); F1w's 14-17 dropped (F1w = r8sa-2, -4.2 on dev24: no gain from them)
Earlier F1w docstring:
F1w (2026-12-04) = depth instead of breadth: the step plan of bujhmml's forge3d-r8sa-2 (5F4CNLMH, official round 8 +19 vs the
leader; r8sa-1/2/3 mean +11, r8pc-4 +22) on the F1v code base, with F1v's photo detail zooms (linnet73) on its Sol detail steps.
- one Sol draft, no critique/merge, one lineage, 17 single-candidate steps (whimbrel's 13 + 4 more)
- the detail line on steps 6-17, patch rewrites on steps 12-17 (as r8sa-2)
- the photo zooms on every Sol rewrite of steps 6-17 (F1v)
- the step gate stays F1s's Terra medium at -0.4 (pipeline.GATE_MODEL / GATE_DRAW)
Not taken from r8sa-2: gate_views=1 on steps 14-17 (our Step has no such field; the Terra gate is already cheap), and r8pc-4's
PLAYBOOK on steps 3 and 5 (our own F1u-play test: no gain, paired -6 +- 14 vs F1s).
Why: F1s (6 drafts, 8 steps, second candidates) scored -13 officially in round 8; every entry with a deep detail-nudged chain
(whimbrel's 8 nudged steps, bujhmml's 12) scored at or above the leader. F1s/F1v plans: see loop_f1v."""
from .pipeline import Draft, StagePlan, Step
from .prompts import DETAIL_NUDGE

SOL_X = (('gpt-6.2-sol', 'xhigh'),)
ASTRA = (('gpt-6-astra', 'high'),)
HIGH = ('gpt-6.2-sol', 'high')
XHIGH = ('gpt-6.2-sol', 'xhigh')
DETAIL = dict(info=('gate',), nudge=DETAIL_NUDGE, zooms=True)

ACTIVE_PLAN = StagePlan(
    drafts=(
        Draft(start='plain', model='gpt-6.2-sol', effort='high'),
        Draft(start='proportions', model='gpt-6.2-sol', effort='high'),
    ),
    steps=(
        Step(rewrites=SOL_X, focus=('materials', 'shape'), fallback=HIGH, info=('gate',)),             # 1
        Step(rewrites=SOL_X, focus=('materials', 'shape'), fallback=HIGH, info=('gate',)),             # 2
        Step(rewrites=SOL_X, fallback=HIGH, info=('gate',)),                                           # 3
        Step(rewrites=SOL_X, fallback=HIGH, info=('gate',)),                                           # 4
        Step(rewrites=SOL_X, fallback=HIGH, info=('gate',)),                                           # 5
        Step(rewrites=SOL_X, fallback=HIGH, **DETAIL),                                                 # 6
        Step(rewrites=SOL_X, fallback=HIGH, **DETAIL),                                                 # 7
        Step(rewrites=SOL_X, fallback=HIGH, **DETAIL),                                                 # 8
        Step(rewrites=SOL_X, fallback=HIGH, **DETAIL),                                                 # 9
    ),
    draft_keep=1,
    readout=True,
    pose_after=(0, 4),
    fill=0.999,
    render_cap=76,
    keep_dark=True,
)
