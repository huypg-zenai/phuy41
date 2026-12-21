from .pipeline import Draft, StagePlan, Step

ACTIVE_PLAN = StagePlan(
    drafts=(
        # one plain draft: with a single draft the draft select, the critique and the merge do not run
        Draft(start='plain', model='gpt-6.2-sol', effort='high'),
    ),
    steps=(
        Step(rewrites=(('gpt-6.2-sol', 'xhigh'),), focus=('materials', 'shape'), fallback=('gpt-6.2-sol', 'high'), info=('gate',)),
        Step(rewrites=(('gpt-6-astra', 'high'),), focus=('materials', 'shape'), fallback=('gpt-6.2-sol', 'xhigh'), info=('gate',)),
        Step(rewrites=(('gpt-6.2-sol', 'xhigh'),), fallback=('gpt-6.2-sol', 'high'), info=('gate',)),
        Step(rewrites=(('gpt-6.2-sol', 'xhigh'),), fallback=('gpt-6.2-sol', 'high'), info=('gate',)),
        Step(rewrites=(('gpt-6-astra', 'high'),), fallback=('gpt-6.2-sol', 'xhigh'), info=('gate',)),
        Step(rewrites=(('gpt-6.2-sol', 'max'),), fallback=('gpt-6.2-sol', 'xhigh'), info=('gate',), nudge=' Before anything else, compare the reference photo with the current model for small visible details that the model leaves out or simplifies, and add or sharpen the most visible of them, keeping the overall shape, proportions, pose and colours as they are.'),
        Step(rewrites=(('gpt-6-astra', 'high'),), fallback=('gpt-6.2-sol', 'xhigh'), info=('gate',), nudge=' Before anything else, compare the reference photo with the current model for small visible details that the model leaves out or simplifies, and add or sharpen the most visible of them, keeping the overall shape, proportions, pose and colours as they are.'),
        Step(rewrites=(('gpt-6.2-sol', 'xhigh'),), fallback=('gpt-6.2-sol', 'high'), info=('gate',), nudge=' Before anything else, compare the reference photo with the current model for small visible details that the model leaves out or simplifies, and add or sharpen the most visible of them, keeping the overall shape, proportions, pose and colours as they are.'),
        Step(rewrites=(('gpt-6.2-sol', 'xhigh'),), fallback=('gpt-6.2-sol', 'high'), info=('gate',), nudge=' Before anything else, compare the reference photo with the current model for small visible details that the model leaves out or simplifies, and add or sharpen the most visible of them, keeping the overall shape, proportions, pose and colours as they are.'),
        Step(rewrites=(('gpt-6.2-sol', 'xhigh'),), fallback=('gpt-6.2-sol', 'high'), info=('gate',), nudge=' Before anything else, compare the reference photo with the current model for small visible details that the model leaves out or simplifies, and add or sharpen the most visible of them, keeping the overall shape, proportions, pose and colours as they are.'),
        Step(rewrites=(('gpt-6.2-sol', 'xhigh'),), fallback=('gpt-6.2-sol', 'high'), info=('gate',), nudge=' Before anything else, compare the reference photo with the current model for small visible details that the model leaves out or simplifies, and add or sharpen the most visible of them, keeping the overall shape, proportions, pose and colours as they are.'),
        Step(rewrites=(('gpt-6.2-sol', 'xhigh'),), fallback=('gpt-6.2-sol', 'high'), patch=True, info=('gate',), nudge=' Before anything else, compare the reference photo with the current model for small visible details that the model leaves out or simplifies, and add or sharpen the most visible of them, keeping the overall shape, proportions, pose and colours as they are.'),
        Step(rewrites=(('gpt-6.2-sol', 'xhigh'),), fallback=('gpt-6.2-sol', 'high'), patch=True, info=('gate',), nudge=' Before anything else, compare the reference photo with the current model for small visible details that the model leaves out or simplifies, and add or sharpen the most visible of them, keeping the overall shape, proportions, pose and colours as they are.'),
        # rounds 14-17: four more patch rounds, each kept only if the left front view judges it no worse
        Step(rewrites=(('gpt-6.2-sol', 'xhigh'),), fallback=('gpt-6.2-sol', 'high'), patch=True, info=('gate',), gate_views=1, nudge=' Before anything else, compare the reference photo with the current model for small visible details that the model leaves out or simplifies, and add or sharpen the most visible of them, keeping the overall shape, proportions, pose and colours as they are.'),
        Step(rewrites=(('gpt-6.2-sol', 'xhigh'),), fallback=('gpt-6.2-sol', 'high'), patch=True, info=('gate',), gate_views=1, nudge=' Before anything else, compare the reference photo with the current model for small visible details that the model leaves out or simplifies, and add or sharpen the most visible of them, keeping the overall shape, proportions, pose and colours as they are.'),
        Step(rewrites=(('gpt-6.2-sol', 'xhigh'),), fallback=('gpt-6.2-sol', 'high'), patch=True, info=('gate',), gate_views=1, nudge=' Before anything else, compare the reference photo with the current model for small visible details that the model leaves out or simplifies, and add or sharpen the most visible of them, keeping the overall shape, proportions, pose and colours as they are.'),
        Step(rewrites=(('gpt-6.2-sol', 'xhigh'),), fallback=('gpt-6.2-sol', 'high'), patch=True, info=('gate',), gate_views=1, nudge=' Before anything else, compare the reference photo with the current model for small visible details that the model leaves out or simplifies, and add or sharpen the most visible of them, keeping the overall shape, proportions, pose and colours as they are.'),
    ),
    draft_keep=1,
    fill=0.999,
    render_cap=76,
    keep_dark=True,
)


# rounds 3 and 5: a short guide to which differences from the photo matter most
from dataclasses import replace as _replace
from .prompts import PLAYBOOK as _PLAYBOOK
ACTIVE_PLAN = _replace(ACTIVE_PLAN, steps=tuple(_replace(step, nudge=step.nudge + _PLAYBOOK) if index in (2, 4) else step
                                               for index, step in enumerate(ACTIVE_PLAN.steps)))


# rounds 18-19: two more patch rounds after round 17, as rounds 14-17 (detail nudge, left-only gate); each runs only while its
# rewrite and gate ask fit the budget at their worst case with the end reserve and two calls kept (pipeline.run_tail); the
# planner does not see them, so rounds 1-17 are planned and run as before
ACTIVE_PLAN = _replace(ACTIVE_PLAN, tail=(ACTIVE_PLAN.steps[-1],) * 2)


PROPORTION_ROUNDS = (6, 7)
PROPORTION_NUDGE = (
    " Before anything else, compare the reference photo with the current model part by part for size and shape: each key"
    " part's height, width, thickness and length relative to the whole object, and its profile (flat or domed, straight"
    " or tapered, rounded or sharp-edged, stepped or plain). If a key part is off by about 20% or more, or its profile is"
    " visibly different, correct the one or two worst such parts in their own geometry, keeping the pose, the other parts"
    " and the colours as they are. If no key part is that far off, add or sharpen the most visible small details that the"
    " model leaves out or simplifies, keeping the overall shape, proportions, pose and colours as they are.")
ACTIVE_PLAN = _replace(ACTIVE_PLAN, steps=tuple(
    _replace(step, nudge=PROPORTION_NUDGE, info=step.info + ("review",)) if index in PROPORTION_ROUNDS else step
    for index, step in enumerate(ACTIVE_PLAN.steps)))


ACTIVE_PLAN = _replace(ACTIVE_PLAN, steps=(ACTIVE_PLAN.steps[0], _replace(ACTIVE_PLAN.steps[1], focus=('shape', 'materials')),
                                           *ACTIVE_PLAN.steps[2:]))


REVIEW_EDIT_FROM = 6
ACTIVE_PLAN = _replace(ACTIVE_PLAN, tail=(), steps=tuple(
    _replace(step, rewrites=(('gpt-6.2-sol', 'max' if index in PROPORTION_ROUNDS else 'xhigh'),),
             fallback=('gpt-6.2-sol', 'xhigh' if index in PROPORTION_ROUNDS else 'high'), patch=True, nudge='',
             info=('gate', 'review', 'only_review'))
    if index >= REVIEW_EDIT_FROM else step for index, step in enumerate(ACTIVE_PLAN.steps)))


EARLY_MAX_ROUNDS = (0, 1, 2, 3, 4)
ACTIVE_PLAN = _replace(ACTIVE_PLAN, steps=tuple(
    _replace(step, rewrites=(('gpt-6.2-sol', 'max'),), fallback=('gpt-6.2-sol', 'xhigh'))
    if index in EARLY_MAX_ROUNDS else step for index, step in enumerate(ACTIVE_PLAN.steps)))


LAST_PATCH_NUDGE = (' Before anything else, compare the reference photo with the current model for small visible details that the'
                    ' model leaves out or simplifies, and add or sharpen the most visible of them, keeping the overall shape,'
                    ' proportions, pose and colours as they are.')
ACTIVE_PLAN = _replace(ACTIVE_PLAN, last_patch=LAST_PATCH_NUDGE)


VISIBLE_PATCH_NUDGE = (' Before anything else, compare the reference photo with the current model in each of the four close-ups and'
                       ' find the difference a strict judge would notice first: a part that is missing or should not be there, a wrong'
                       ' number of repeated parts, a key part whose size, length, thickness or position is off by about 15% or more of'
                       ' the whole object, a clearly different profile, or a wrong colour, pattern, print or text. Fix that difference,'
                       ' and the next one only if it is just as plain, in those parts\' own geometry, materials or colours, and change'
                       ' nothing else: keep the pose, the other parts and everything that already matches as it is. If no such'
                       ' difference is left, reply with exactly NONE and no edits.')
ACTIVE_PLAN = _replace(ACTIVE_PLAN, end_patches=(VISIBLE_PATCH_NUDGE,) * 3, end_known=True)


XHIGH_REWRITE_ROUNDS = (0, 1, 2, 3, 4, 5)
ACTIVE_PLAN = _replace(ACTIVE_PLAN, steps=tuple(
    _replace(step, rewrites=(('gpt-6.2-sol', 'xhigh'),), fallback=('gpt-6.2-sol', 'high'))
    if index in XHIGH_REWRITE_ROUNDS else step for index, step in enumerate(ACTIVE_PLAN.steps)))
