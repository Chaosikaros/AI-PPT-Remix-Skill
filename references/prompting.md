# Prompting

The prompt should describe the new slide as a semantic reconstruction, not a collage.

## Prompt skeleton

```text
Use the visible reference board in context. The left side is the style reference. The right side is the factual source reference.

Create a brand-new full-slide 16:9 Chinese lecture slide image.
Do not paste the board itself into the output.
Do not paste old slide thumbnails into the output.
Do not create empty placeholder frames, white mockup panels, browser chrome, or rigid screenshot-collage blocks.
The reference screenshots should be reinterpreted and fused into one coherent new slide.
All required visible text must stay large and readable.
Visual style should stay consistent with the accepted deck style.

Topic: <topic>
Include these exact visible text lines: "<line 1>" "<line 2>" ...
Must-keep evidence: <specific screenshots, examples, labels, charts, numbers>
Must-keep transcript facts: <numbers, dates, platforms, comparisons, caveats, causal links>
Semantic rules: <remap by meaning, not by original position>
Avoid: generic filler that replaces specific source evidence.
```

## Evidence-fusion prompt pattern

Use this pattern when screenshots must survive but the output must still be a new AI-generated slide:

```text
Use the reference screenshots as factual evidence, not as pasted panels.
Rebuild the evidence as integrated artifacts inside the new design:
- keep these names readable: <case names / platform names>
- keep these numbers readable: <numbers / ratios / dates>
- keep these visual proofs recognizable: <chart, Steam page, video page, email, award wall>
- add short labels explaining why each proof matters to the spoken argument
The slide should look like one authored lecture infographic, not a collage of old slides.
```

If a must-keep fact is high risk, put it in both `visible_text` and `must_keep_facts`. Image models often preserve explicit labels more reliably than prose-only constraints.

## Consistency rules

- Reuse the first accepted generated slide as a style reference for later pages when possible.
- Keep palette, texture, detail density, and icon language aligned across pages.
- Avoid switching between flat infographic, photobash collage, and poster styles unless the deck explicitly wants that.

## Semantic-fidelity rules

- Preserve the source slide's argument, not its raw layout.
- If the source contains a concrete case study, name it directly in the prompt.
- If the source contains an important screenshot, ask for that evidence to remain visible in a harmonized way.
- If the transcript contains a concrete factual claim that the slide supports, state that claim directly in the prompt instead of assuming the model will infer it.
- If the transcript contains numbers, dates, geography, platform names, or benchmark comparisons, write them explicitly into the prompt or the model will often wash them out.
- Translate causal claims into visible arrows, equations, timelines, or labeled flows when possible.
- If a diagram changes orientation in the new design, explicitly say how items should be remapped.

## Failure patterns to reject

- The model keeps the title but drops the key examples.
- The model keeps the title and theme but drops transcript-specific facts, comparisons, or caveats.
- The model invents generic scenes instead of specific screenshots or game cases.
- The model leaves giant empty frames meant to be filled later.
- The model turns important readable labels into tiny unreadable texture.
- The model preserves old positions even when the new semantic axes changed.
- The output is a nice AI background with old slides pasted on top.
- The output is visually strong but the speaker can no longer point to the exact fact, number, case, or risk chain from the transcript.
