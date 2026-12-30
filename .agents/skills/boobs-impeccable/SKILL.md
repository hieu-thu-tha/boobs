---
name: boobs-impeccable
description: Use before designing, changing or reviewing any native Blood view, control, layout, text, theme, interaction, or accessibility behavior. This is the primary UI engineering skill for BOOBS. Verify implemented changes in the native renderer.
---

# Impeccable for BOOBS

Read [DESIGN.md](../../../DESIGN.md) first. It owns the visual decisions.
Use [desktop-shell](../desktop-shell/SKILL.md) for host input and rendering
constraints and the nearest module guide for behavior. For a review alone,
report findings against the current build; don't implement a redesign.

## Frame the change

1. Identify the task, focused object, action and observable result. Inspect
   the current native surface and the code that owns it. Describe the defect
   in these terms: “A long model name pushes Stop outside the pane.”
2. Work in **Operate** mode. Preserve spatial memory. Prefer reusing a
   familiar control over adding a new pattern. For long responses switch
   attention to **Read**: measure, line breaks, code selection and scroll
   anchoring. Keep the task available while reading.
3. Choose the smallest correction. For an open visual question only, consult
   [boobs-taste](../boobs-taste/SKILL.md), then return here. A concept is
   not permission to replace the visual system.

## Engineer the native surface

- Trace the control through `ui.View<Msg>`, its emitted message and the action
  that consumes it. Separate paint from effects. Stable focus, scroll and
  selection depend on keys that follow the object, not its list position.
- Inspect the pinned API with `./blood guide ui` and `./blood show` before
  borrowing a pattern. Use `ui.Box` for geometry, `ui.Insets` for grouping
  and `ui.Style` for ink and state. Share styles within the frame; never keep
  a `ui.StyleId` in application state. Measure text with the actual font.
- Check constraints outside in. Reserve action widths, give content the
  remainder, then decide which secondary label may truncate. Ensure clipped
  children cannot hide focus rings, results, or menus. Test at a larger
  editor font before reaching for smaller type.
- Specify applicable states before painting: idle, hover, keyboard focus,
  pressed, selected, disabled, pending, empty, failed and recovered. Keep
  focus and selection independent. Test them together, including a failed
  selected session. A disabled control must reject the action by keyboard too.
- Check the actual composited colors. Use weight, whitespace and alignment
  before introducing another fill. Preserve caret and marked-text geometry,
  accessible names, contrast, reduced motion and keyboard return.

## Review the result

After implementation follow the [native capture procedure](references/native-review.md).
Open both fresh images, then inspect the actual changed interaction. Prioritize
blocked tasks, lost context and ambiguous states before cosmetic refinements.
Address findings in scope, recapture and report any gap. If capture fails,
record the blocker instead of certifying the appearance from tests.

## Origin

Native adaptation of Paul Bakaus's [Impeccable at 98b3a9d](https://github.com/pbakaus/impeccable/tree/98b3a9d307d5e2477bac5fba66b557c8728bf3ad/.agents/skills/impeccable)
(`SKILL.md`, `reference/operate.md`, `reference/craft-floor.md` and
`reference/document.md`). Modified for BOOBS: narrowed to desktop product
work, replaced the original setup, platform and verification procedures
with repository guidance and Blood rendering. [License](LICENSE) ·
[Upstream notices](NOTICE.md) cover the original distribution.
