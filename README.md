# Three.js reconstruction from prompt images

Each prompt image is drafted and rewritten by the newest supported models through the competition witness, within the
cost limit. The renders are compared with the image every round, and the final module is tilted to the photo's
elevation. When the photo shows a low object from above, the chosen module is pitched toward the camera before it is
handed back (renders only, no model calls; `miner404/tilt.py`).

Entry point: `main.py` -> `async generate(image, seed, witness) -> str | None`. The plan is in `miner404/versions.py`.

## What runs for one image

- The photo's visible text is read once by gpt-6.2-sol (a second, independent read when anything is legible; only
  items both reads agree on are kept) and passed to every call that writes a module.
- One draft by gpt-6.2-sol at high effort, then up to 17 rounds. Rounds 1-6 rewrite the whole module with
  gpt-6.2-sol at xhigh effort; rounds 7-17 are review-led SEARCH/REPLACE edits, and one last edit (below). Every round keeps its rewrite or
  edit only if a check by gpt-6.2-sol on two front views (one in rounds 14 on) does not judge it worse. Round 1 works
  on colours and materials, round 2 on pose, silhouette and proportions; round 6 starts by adding or sharpening the
  small visible details the model leaves out.
- Rounds 7-17 each start with a review: gpt-6.2-sol at high gets the photo and four views of the current module and
  lists at most four differences that are plain at a glance (a part that is missing or should not be there, a wrong
  number of repeated parts, a part off by about a quarter of the whole object, a clearly different profile, a clearly
  wrong colour, pattern, print or text), or answers NONE. When it lists any, the round is one SEARCH/REPLACE edit by
  gpt-6.2-sol (max in rounds 7 and 8, xhigh later) that fixes them and changes nothing else. Once a review answers
  NONE, no later review runs. A review is sent only when the budget still leaves room for its edit and the check.
- At round 12, once its planned edit fits, the edit goes out on gpt-6.2-astra at high effort instead when it and its
  check fit at their exact price 5,000 credits below the limit; it gets the same review list, is checked like every
  round, and no round runs after it.
- Once a review answers NONE, or a review no longer fits the budget, one last SEARCH/REPLACE edit goes out in that
  round: it asks the writer to compare the photo with the model for small visible details that the model leaves out
  or simplifies and to add or sharpen the most visible of them, keeping shape, proportions, pose and colours, with the
  notes of the last check. It goes out on gpt-6.2-astra at high effort when it and its check fit at their exact price
  5,000 credits below the limit (its output cap is lowered to fit, never below 2,000 tokens), else on gpt-6.2-sol at
  xhigh (high when xhigh does not fit). It is checked like every round, it is sent at most once, and no review round
  runs after an astra edit.
- Once that last edit or the astra edit of round 12 has gone out, up to three more SEARCH/REPLACE edits go out on
  gpt-6.2-astra at high effort, one after another. Each asks the writer to find in the four close-ups the difference
  a strict judge would notice first (a part that is missing or should not be there, a wrong number of repeated parts,
  a key part whose size, length, thickness or position is off by about 15% of the whole object, a clearly different
  profile, or a wrong colour, pattern, print or text), to fix it in those parts' own geometry, materials or colours
  and change nothing else, or to answer NONE. Each goes out only when it and its check fit at their exact price 5,000
  credits below the limit, its input priced from the real input of the previous astra call when there is one; its
  output cap is lowered to fit, never below 3,000 tokens. Each is checked like every round. The edits stop at the first reply that
  writes no module (NONE included) or when the next one does not fit.
- Every rewrite and edit shows the writer the current module from the judge's four front cameras, each close-up next
  to the photo cropped to the object at the same size, so the two can be compared part by part.
- Below 5 million credits a planner lowers and drops the later rounds first so that every call fits the per-prompt
  limit at its full output cap: a max rewrite that would not leave room for the rounds after it goes out at xhigh, or
  lower (`miner404/budget.py` describes the order).
- Before the first render a module gets mechanical fixes of code the renderer would reject (`miner404/codefix.py`).
- The module that ships must not scale the whole object differently along different axes (`miner404/stretch.py`):
  such a module gets up to two rewrites that build the proportions into the parts, else an earlier module ships.
- A module whose texture loops are estimated to be too slow for the validator gets one edit that makes them lighter;
  a module whose rebuilt geometry is estimated to be too slow is replaced by an earlier, lighter one
  (`miner404/texcost.py`, `miner404/geocost.py`). When an end render still hits the validator's time limit, an earlier
  module ships.
- Only when the photo shows a long thin object slanting across it, rounds 3 and 5 tell the writer what to fix first:
  where each key part sits, then its size, and what not to break (`PLAYBOOK` in `miner404/prompts.py`). That guide and its numbers (how far a part may be off before it is a clear
  loss) come as published with the code credited below, whose text says they were measured on renders like the judge's.

## The tilt

The tilt is the last step (`miner404/tilt.py`). When the photo shows the object from above and the module is low (no
taller than 0.65 of its width or depth), the whole module is turned about the X axis toward the height the photo was
taken from, by 8, 15 or 22 degrees. The height comes from comparing the outline of the photo with renders of the module
at five elevations. Tilting changes only the pose in the unit cube: the shape, parts and materials stay the same, and the
module is centered and scaled uniformly afterwards. The judge looks at the model from fixed cameras, and the tilt brings
those views closer to the photo. The main fit (step 3 in `tilt.py`) follows the rule of our earlier submissions, whose
numbers we chose by verdicts of a local copy of the round judge on pictures of past rounds; KerfLine rewrote it and added
the other steps.

When that tilt keeps the module level, a low and wide object (less than half as high as it is wide, and not long and
thin) is turned 22 degrees toward the cameras instead, unless the module already pitches the whole object itself
(`miner404/selfpitch.py` reads that from the module text). One probe render decides it.

## Failed calls

Each choice below follows only the recorded outcome of a call, never a clock, so a replay of the recorded calls takes
the same path. A failed call counts neither toward the credits nor toward the calls of the image.

- Every call that is not on gpt-6.1-sol, and every call at max effort, has a spare: the same request on gpt-6.1-sol
  (at xhigh instead of max). When the witness records such a call as failed (a provider error, an unusable reply, or a
  capture that failed), the spare is sent in its place. A failed capture of such a call is first sent once more (at
  most once per image) before its spare. A gpt-6.1-sol call without a spare that meets an overload or a failed capture
  is sent again after waits of 5, 15, 30 and 60 seconds.
- A check or a text read on gpt-6.2-sol that fails with an overload, an HTTP 5xx error or a failed capture is sent
  again after waits of 5, 15, 30 and 60 seconds. When it is still recorded as failed, its spare decides, gpt-6.2-sol is
  taken as refused for this image, and every later call goes to gpt-6.1-sol instead (same effort, same request
  otherwise); gpt-6-astra and gpt-6.2-astra calls stay as they are.
- A failed spare leaves that round's module as it is and the chain goes on.

## Failed renders

A preview the Pods do not save (an HTTP 500, 502 or 504, or no reply at all) is sent again: twice after an HTTP error,
up to six times after waits of 5 to 60 seconds when nothing comes back. When it still fails, the module is treated like
one the renderer ran out of time on, and the next rewrite is asked to make it lighter. This happens at most four times
for an image. The fifth such render ends the rounds, and the latest module that rendered is shipped unless it stretches
its whole object; when no module has rendered yet, the image goes back to the runner as before. On the Pods a module
too heavy for the preview deadline fails the same way on every pass, so handing the image back would only repeat the
same requests until the window closes. A replay takes the same path: a render without a saved result ends as a
give-up when the replay assumes no reply, a time-out or an HTTP 500, 502 or 504 for it.

## Budget

`miner404/pricing.json` is the published price table, 3,000,000 credits and 60 calls per image. Every call is sent only
if its worst case at its full output cap, with what the image has spent and holds for calls in flight, stays under 99%
of the limit, and under 94% at what the budget holds for it; the gpt-6.2-astra edits and their checks are
admitted at their exact price 5,000 credits below the limit.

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

The pipeline is the public round-11 submission [every523Thing/sorrel27](https://github.com/every523Thing/sorrel27) at
2a21851, taken as published: the low-object tilt, `miner404/geocost.py`, `miner404/selfpitch.py`, the guide kept to
slanting long objects, the budget lines and the gpt-6.2-astra edit of round 12 are its work. It builds on the public
round-10 submission [TiltGilt/KerfLine](https://github.com/TiltGilt/KerfLine) at 1efd3c1, part of the every523Thing
family of public submissions (the whole-object stretch check in `miner404/stretch.py` is the same file as
every523Thing/bracken21 in round 9). Our changes are the six whole rewrites at xhigh effort, the up to three astra edits of the plainest difference at
the end, the review-led edits from round 7
that stop once a review sees nothing plain, the last astra edit at that point (sorrel27's round-12 edit, moved), the spare calls and the switch to gpt-6.1-sol above, the side-by-side
close-ups, round 2 working on shape, the second text read at high effort below 5 million credits, and shipping the
latest rendered module after the fifth failed preview. The side-by-side close-ups and the shape focus of round 2
follow the public round-11 submission
[bottleneck-earbud/avocet-holm-wick](https://github.com/bottleneck-earbud/avocet-holm-wick) at 055c285.

That code in turn grew out of our own earlier public submissions (for example bujhmml/forge3d-r8sa-1 in round 8),
which were a fork of TiltGilt/VertexLoom at 2385ec1, itself built on taohunter251/lark-ridge, SmoothTight/newvictor,
Rabbit692/sedge-hollow and research-somthing-t/lumen-kit, with the step plan, step gate, stretch fix and
`miner404/powfix.py` following the public round-7 submission Olauge-Secret/whimbrel-carr-dub at a64d02a.

The spare calls and the switch to gpt-6.1-sol follow our own round-10 and round-11 submissions.

`miner404/patch.py` and the SEARCH/REPLACE edit format come from kaito0311/3d-gen-sub (MIT License, see `NOTICE.md`).
