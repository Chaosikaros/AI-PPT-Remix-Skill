# Manifest Schema

Use a JSON manifest to lock semantic grouping before image generation. The manifest is a contract: build it from the source PPT and transcript first, then generate slides from it.

## Required Fields

The root object must contain:

- `groups`: array of output-slide groups

Each group should contain:

- `output_slide_no`: final slide number.
- `title`: target slide title.
- `style_slide_no` or `style_slide_path`: one visual-style reference.
- `source_slides` or `source_slide_paths`: one or more source slides that belong to the same script beat.
- `script_excerpt`: string or string array with the relevant narration.
- `visible_text`: exact text that should remain readable on the generated slide.
- `must_keep`: screenshots, labels, examples, charts, numbers, or other evidence that must survive the redesign.
- `must_keep_facts`: transcript-derived claims that must survive the redesign, especially numbers, dates, platform names, comparisons, caveats, and cause-effect links.

## Optional Fields

- `evidence_treatment`: how evidence should appear in the final slide, such as `ai_fused`, `verbatim_screenshot`, `redrawn_chart`, or `native_rebuild`.
- `semantic_rules`: remapping rules such as quadrant meaning, card ordering, timeline direction, or before/after relationships.
- `prompt_notes`: extra prompt constraints for that slide.
- `reuse_existing_image`: boolean when the slide should be kept from the current deck instead of regenerated.
- `acceptance_checks`: yes/no checks used during review to reject semantically incomplete generations.

## Example

```json
{
  "groups": [
    {
      "output_slide_no": 3,
      "title": "投放不是结论，回收效率才是结论",
      "style_slide_no": 1,
      "source_slides": [5, 6],
      "script_excerpt": [
        "这里不是说预算越大越好，而是看投入之后能不能形成回收闭环。",
        "如果转化和留存没有跟上，曝光本身只是成本。"
      ],
      "visible_text": [
        "投放",
        "曝光",
        "转化",
        "回收",
        "判断标准：回收效率"
      ],
      "must_keep": [
        "原始投放漏斗图",
        "ROI 对比数字",
        "预算增长与回收效率之间的关系"
      ],
      "must_keep_facts": [
        "演讲重点不是预算越大越好，而是投放后能否形成回收闭环",
        "如果转化和留存没有跟上，曝光会变成成本而不是资产"
      ],
      "evidence_treatment": "ai_fused",
      "semantic_rules": [
        "用流程图或闭环箭头表达投放到回收的因果关系",
        "不要把原始漏斗图缩成小截图，要把它重画成可读证据"
      ],
      "acceptance_checks": [
        "是否能一眼看到投放、曝光、转化、回收的闭环",
        "是否保留了 ROI 或回收效率这个判断标准",
        "演讲者是否还能自然讲出原脚本里的成本与回收关系"
      ]
    }
  ]
}
```

## Authoring Notes

- Keep `must_keep` factual and short.
- Keep `must_keep_facts` blunt and testable. If a reviewer cannot answer yes/no on whether the fact survived, rewrite it.
- Use `evidence_treatment: "ai_fused"` when old screenshots should be visually reinterpreted inside a new generated image rather than pasted verbatim.
- Put high-risk numbers, dates, and ratios in both `visible_text` and `must_keep_facts` if they must be readable in the final slide.
- Put the highest-risk evidence in `semantic_rules` if the model is likely to misplace it.
- Use `acceptance_checks` to reject slides that look good but no longer support the actual spoken script.
- If a slide is unchanged, mark it early and do not build a board for it.
