# AI PPT Remix Skill

把已有 PPT 和演讲稿重制成一套视觉一致的 AI 幻灯片，同时不丢掉原始论证、截图证据、关键数字和案例信息。

这个仓库是一个 Codex Skill，不是普通的一键 PPT 转换器。它适合这样的场景：你已经有一份 `.pptx` 原稿，也有对应的演讲原稿、逐字稿、旁白稿或详细讲稿，希望让 Codex 按照演讲语义重新分组、生成参考板、调用图像模型生成新页面，再重建成新的 PPT。

## 需要什么

- Codex，最好搭配 Presentations/PowerPoint 相关能力使用。
- GPT Image 2.0，或你账号可用的最新 GPT Image 系列模型；模型需要支持较强的文字渲染和图像参考能力。
- PPT 原稿，也就是源 `.pptx` 文件。
- 演讲原稿、逐字稿、旁白稿或详细 speaker notes。
- 可选但很有用：目标风格参考 PPT，或已经满意的一张 AI 生成页，用来统一整套 deck 的视觉方向。
- Python 3.10+ 和 Pillow，用于运行辅助脚本。

不建议只给一个主题就使用这个 skill。没有 PPT 原稿和演讲稿时，它无法判断哪些事实、截图和论证必须保留。

## 它解决什么问题

普通 AI 重做 PPT 容易出现两个失败模式：

- 页面变漂亮了，但演讲里真正要讲的事实和判断消失了。
- 只是把旧幻灯片截图贴到新背景上，看起来像拼贴，不是重制。

这个 skill 的核心规则是：

- 演讲稿优先。讲稿里的数字、比较、因果关系和 caveat 必须进入每页约束。
- 截图和图表是证据，不是装饰。它们可以被 AI 融合重画，但不能被泛化成无关素材。
- 先写 manifest，再生成图片。不要先生成漂亮页面，再倒推它保留了什么事实。

## 安装

把这个仓库 clone 或复制到 Codex skills 目录：

```powershell
mkdir $env:USERPROFILE\.codex\skills -Force
git clone <repo-url> $env:USERPROFILE\.codex\skills\ai-ppt-remix
```

也可以手动复制到：

```text
~/.codex/skills/ai-ppt-remix
```

安装脚本依赖：

```powershell
pip install -r requirements.txt
```

在 Codex 里这样调用：

```text
Use $ai-ppt-remix to remake this deck.
Source PPT: ./input/source.pptx
Speech script: ./input/script.md
Keep the factual screenshots and spoken numbers visible.
```

中文也可以：

```text
用 $ai-ppt-remix 重做这份 PPT。
PPT 原稿在 ./input/source.pptx
演讲稿在 ./input/script.md
保留原来的截图证据、案例名和讲稿里的关键数字。
```

## 基本流程

1. 用 Codex/PowerPoint 能力把源 PPT 渲染成每页 PNG 预览。
2. 先读演讲稿，按“一个输出页 = 一个演讲语义点”给源页面分组。
3. 写 JSON manifest，列清楚每组必须保留的文字、截图、事实和语义规则。
4. 用 `scripts/build_reference_boards.py` 为每个输出页生成 reference board。
5. 先用 GPT Image 2.0 生成一张 anchor slide，确定整套风格。
6. 后续页面复用 anchor/style reference，逐页生成 AI slide image。
7. 用 `scripts/adopt_generated_slide.py` 采纳审核通过的生成图。
8. 重建 `.pptx`，保留不需要修改的原页和 speaker notes。
9. 逐页做语义审核：不只看美观，还要看原演讲是否还能自然讲出来。

## 目录结构

```text
.
├── SKILL.md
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

## Manifest 示例

从 `examples/manifest.example.json` 开始。每个 `group` 对应一张输出页：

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

生成 reference boards：

```powershell
python scripts/build_reference_boards.py examples/manifest.example.json `
  --source-preview-dir work/source-previews `
  --style-preview-dir work/style-previews `
  --output-dir work/reference-boards
```

采纳一张审核通过的生成图：

```powershell
python scripts/adopt_generated_slide.py work/generated-slides/slide-03.png `
  --source path/to/approved-image.png `
  --size 1280x720
```

## 质量标准

生成页出现下面任意情况，都应该拒绝并重新生成：

- 只保留标题，丢掉了演讲里的核心判断。
- 把具体截图、图表、案例名、平台名或数字换成了泛泛的装饰。
- 关键文字太小，无法在演讲屏幕上读清。
- 把旧 PPT 页面缩小后贴进新页面。
- 演讲者看着这页，已经无法自然讲出原来的讲稿。

## 许可证

MIT。见 `LICENSE`。
