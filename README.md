# AI PPT Remix Skill

[中文说明](README.zh-CN.md)

AI PPT Remix Skill is a Codex skill for rebuilding an existing slide deck into a visually consistent AI-generated presentation without losing the original talk logic, evidence screenshots, key numbers, or case-study details.

This is not a generic one-click PPT converter. It is designed for cases where you already have a source `.pptx` deck and a matching speech script, transcript, narration draft, or detailed speaker notes. Codex uses those materials to group source slides by meaning, create reference boards, generate new slide images, and rebuild the final PowerPoint deck.

## Requirements

- Codex, preferably with the Presentations/PowerPoint workflow available.
- GPT Image 2.0, or the latest GPT Image model available to your account with strong text rendering and image-reference support.
- The source `.pptx` deck.
- The matching speech script, transcript, narration draft, or detailed speaker notes.
- Optional but useful: a target style-reference deck, or one approved AI-generated slide to lock the deck's visual direction.
- Python 3.10+ and Pillow for the helper scripts.

Do not use this skill with only a topic prompt. Without the source PPT and the talk script, the skill cannot know which facts, screenshots, and arguments must be preserved.

## What It Solves

AI slide redesign commonly fails in two ways:

- It creates a good-looking generic slide but drops the actual claim from the talk.
- It pastes old slide screenshots into a new background, which is a collage rather than a semantic remix.

This skill follows three core rules:

- Transcript first. Numbers, comparisons, causal claims, and caveats from the talk must become slide-level constraints.
- Screenshots and charts are evidence, not decoration. They may be fused or redrawn by AI, but they must not be replaced with generic filler.
- Write the manifest before image generation. Do not generate a pretty slide first and then backfill what facts it happened to preserve.

## Install

Clone or copy this repository into your Codex skills directory:

```powershell
mkdir $env:USERPROFILE\.codex\skills -Force
git clone <repo-url> $env:USERPROFILE\.codex\skills\ai-ppt-remix
```

Or copy it manually to:

```text
~/.codex/skills/ai-ppt-remix
```

Install the helper script dependency:

```powershell
pip install -r requirements.txt
```

Then ask Codex to use the skill:

```text
Use $ai-ppt-remix to remake this deck.
Source PPT: ./input/source.pptx
Speech script: ./input/script.md
Keep the factual screenshots and spoken numbers visible.
```

## Workflow

1. Render the source PPT into per-slide PNG previews with Codex/PowerPoint tooling.
2. Read the talk script first and group source slides by spoken meaning: one output slide equals one semantic beat.
3. Write a JSON manifest that lists required visible text, evidence, facts, and semantic rules.
4. Use `scripts/build_reference_boards.py` to create one reference board per output slide.
5. Generate one anchor slide with GPT Image 2.0 to establish the deck style.
6. Reuse the accepted anchor/style reference to generate later slide images.
7. Use `scripts/adopt_generated_slide.py` to adopt approved generated images.
8. Rebuild the `.pptx`, preserving unchanged slides and speaker notes.
9. Review each slide semantically, not only visually.

## Repository Layout

```text
.
├── SKILL.md
├── README.zh-CN.md
├── agents/openai.yaml
├── references/
│   ├── manifest-schema.md
│   └── prompting.md
├── scripts/
│   ├── build_reference_boards.py
│   └── adopt_generated_slide.py
├── examples/
│   ├── manifest.example.json
│   └── prompt.example.md
└── requirements.txt
```

## Manifest Example

Start with `examples/manifest.example.json`. Each `group` represents one output slide:

```json
{
  "output_slide_no": 3,
  "title": "投放不是结论，回收效率才是结论",
  "style_slide_no": 1,
  "source_slides": [5, 6],
  "script_excerpt": ["这里不是说预算越大越好，而是看投入之后能不能形成回收闭环。"],
  "visible_text": ["投放", "曝光", "转化", "回收"],
  "must_keep": ["原始投放漏斗图", "ROI 对比数字"],
  "must_keep_facts": ["预算增长本身不是优势，回收效率才是演讲中的判断标准"],
  "evidence_treatment": "ai_fused"
}
```

Build reference boards:

```powershell
python scripts/build_reference_boards.py examples/manifest.example.json `
  --source-preview-dir work/source-previews `
  --style-preview-dir work/style-previews `
  --output-dir work/reference-boards
```

Adopt an approved generated image:

```powershell
python scripts/adopt_generated_slide.py work/generated-slides/slide-03.png `
  --source path/to/approved-image.png `
  --size 1280x720
```

## Quality Bar

Reject a generated slide if:

- It keeps the title but drops the core spoken claim.
- It replaces concrete screenshots, charts, case names, platform names, or numbers with generic decoration.
- Key text is too small to read during a talk.
- It pastes old PPT pages into the new slide as small thumbnails.
- The speaker can no longer present the original script naturally while the slide is on screen.

## License

MIT. See `LICENSE`.
