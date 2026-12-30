---
name: BOOBS
description: Bloodline, the default visual direction for the native Blood IDE. Sizes are logical points.
colors:
  editor: "#0A0A0A"
  sidebar: "#101010"
  raised: "#151515"
  divider: "#262626"
  text: "#F2F2F2"
  muted: "#A2A2A2"
  primary: "#DC1F3A"
  focus: "#F4475F"
  selected: "#2D151A"
  onPrimary: "#FFFFFF"
  keyword: "#E8605B"
  type: "#93BAED"
  string: "#7CCD8E"
  number: "#E0AE57"
  success: "#7CCD8E"
  error: "#FB9890"
  comment: "#898989"
  function: "#F2F2F2"
  primaryHover: "#CF1C36"
  primaryPressed: "#B71930"
  hover: "#1A1A1A"
  controlBorder: "#6E6E6E"
  disabledText: "#898989"
  warning: "#E0AE57"
  info: "#93BAED"
  added: "#7CCD8E"
  addedSurface: "#141E17"
  removed: "#FB9890"
  removedSurface: "#281619"
  cameraLive: "#E0AE57"
typography:
  metadata: {fontFamily: "System UI", fontSize: "12pt", fontWeight: 400}
  control: {fontFamily: "System UI", fontSize: "13pt", fontWeight: 400}
  body: {fontFamily: "System UI", fontSize: "14pt", fontWeight: 400, lineHeight: 1.43}
  heading: {fontFamily: "System UI", fontSize: "15pt", fontWeight: 500}
  code: {fontFamily: "System monospace", fontSize: "14pt", fontWeight: 400, lineHeight: 1.55}
  composer: {fontFamily: "System monospace", fontSize: "13pt", fontWeight: 400, lineHeight: 1.55}
spacing:
  hairline: "1pt"
  indicator: "2pt"
  tight: "5pt"
  inset: "9pt"
  panel: "12pt"
  section: "14pt"
rounded:
  control: "5pt"
  field: "6pt"
components:
  action: {height: "28pt", typography: "{typography.control}", rounded: "{rounded.control}", padding: "5pt 9pt"}
  send: {backgroundColor: "{colors.primary}", textColor: "{colors.onPrimary}"}
  field: {height: "32pt", backgroundColor: "{colors.raised}", textColor: "{colors.text}", rounded: "{rounded.field}"}
  selectedRow: {backgroundColor: "{colors.selected}", textColor: "{colors.text}"}
  activeTab: {backgroundColor: "{colors.editor}", textColor: "{colors.text}"}
  codeBlock: {backgroundColor: "{colors.raised}", typography: "{typography.code}"}
---

# BOOBS · Bloodline

## Overview

**Bloodline is the approved default direction.** The tokens above are the design
reference for future work, not a theme loader or a description of every shipped
pixel. The current [native window](src/ui/window.blood) uses a charcoal canvas
(`#15171A`) and a shared mint accent (`#89E1BC`). Preserve existing surfaces
outside the requested change. Don't infer a palette migration from a bug fix.

The work should dominate the window. A developer editing a file while two
sessions run should be able to spot the dirty tab, identify the selected
session and find its Stop action without reading the transcript.

- **Zed:** keep the code column stable, with compact tabs and a quiet gutter.
- **Linear:** align dense rows, separate selection from status, and put
  secondary details a step below the object name.
- **Raycast:** make the focused item and its next keyboard action unambiguous.
- **OpenChamber:** keep project, session history, execution state, approval
  requests and the draft in a single coherent workspace.

## Colors

Use the [Blood language site's canvas and crimson](https://github.com/anomalyco/blood/blob/v0.0.28/site/vendor/landing-base/src/landing/landing.css#L64-L68)
with the [native UI ink palette](https://github.com/anomalyco/blood/blob/v0.0.28/pkg/ui/tokens/theme.blood).
Keep the surface neutral. Place `primary` on the small mark and the principal
action, `text` on the BOOBS wordmark, `focus` on the caret and active edges.
Use `success` for a completed session and `added` for a new line. These are
independent roles even where their values coincide. Never replace every
occurrence of the old mint with red.

Values are opaque sRGB. In Blood use `ui.Color.from_rgb(0xDC1F3A, 1.0)` for
the primary value. Keep roles out of business state; execution outcomes and
camera consent cannot depend on colors. Test the final composited pair:

- Normal text and placeholders ≥ 4.5:1. Meaningful boundaries, focus and
  large text ≥ 3:1. `divider` separates surfaces, not essential controls.
- `onPrimary` on `primary` is 4.88:1; ordinary `text` there is only 4.36:1.
  Keep white through hover and press. Brand crimson on `editor` is 4.05:1;
  small accent text needs `focus` (5.57:1).
- Use the same semantic ink in the editor and fenced code. For
  `pub fn limit(n: u64) -> u64`, color `pub fn` as `keyword`, `limit` as
  `function`, `u64` as `type` and punctuation as `text`. Use `number` for
  literals, `string` for quoted values and `comment` for comments and the gutter.

## Typography

Use the system face for chrome and prose, `ui.FACE_MEDIUM` for a short pane
title, `ui.FACE_MONO` for editable source, code, patches and the composer.
Honor the editor font preference. Match the [editor grid](src/editor/draw.blood):
measure native glyph advances and use `ceil(size × 1.55)` for row pitch
(22 pt at 14 pt). Align the caret, selection, hit testing and IME preedit to
that grid. The [transcript](src/transcript/draw.blood) uses a 20 pt line pitch.
Wrap prose to the available pane. Preserve indentation and allow code to
scroll rather than shrinking type. Check Vietnamese diacritics and long paths.

## Layout

Use logical points before display scaling. Top toolbar (44), workspace,
status bar (30). Follow the [OpenChamber desktop hierarchy](https://github.com/openchamber/openchamber/blob/cc3aa12a9c3dffddcc1dc313845407c6b20800d9/packages/ui/src/components/layout/MainLayout.tsx#L206-L264):

- Left: collapsible project and session sidebar (222). Running state and
  requests for input stay visible independently of which session is active.
- Center: the conversation owns the flexible space. Its header, scrollable
  history, pending actions and composer follow the selected session.
- Right: Files and Changes share an adjustable context pane (420 by default).
  Keep its controls reachable when collapsed. Let a developer expand the editor
  and then restore the previous split without losing the draft, dirty buffers,
  selected tab or scroll position. Narrow layouts may collapse a side pane,
  but must keep an obvious way to bring it back.

Keep a 1 pt separator between planes. Start at 1270 × 800, verify 1160 × 740,
and exercise the 920 × 620 minimum when changing layout. Test a long session
name and a long model name with pending input and an active Stop control.

Use `tight` between related controls, `inset` inside a rail or toolbar,
`panel` around a conversation and `section` between messages. Action padding
is vertical then horizontal in the tokens; `ui.Insets.xy(9.0, 5.0)` takes
horizontal first. Align gutter, baselines and repeated control edges.

Reserve space for Stop, Send and the status bar before measuring long text.
Truncate secondary labels first, with a way to recover the full value.
Keep the composer below the scrolling conversation and the active item visible
after resize. Place overlays where parent clipping cannot cut off the last item.

## Elevation & Depth

`editor` is the work plane. `sidebar` carries the rails, bars and conversation.
`raised` groups editable fields, the current line and code blocks. Separate
planes with a tone change or a hairline. Use inline recovery for failures;
reserve interrupting confirmation for destructive choices such as discarding
an unsaved edit.

## Shapes

Square pane joins. Use the two small radii above for controls and fields.
Use consistent, single-weight icons, paired with words for consequential
actions. Keep the click target at least as large as the visible control.
If drag changes a pane, provide a keyboard or button alternative.

## Components

| Element | Behavior and appearance |
|---|---|
| Files and sessions | `selectedRow` with a 2 pt leading `focus` indicator. Keep the name readable. A selected failed session still shows an error icon and “Failed”. |
| Tabs and editor | `activeTab` with a 2 pt top rule; inactive tabs use `muted` on `sidebar`. Keep dirty state separate from focus. Text selection must stay distinct from the current line and preserve syntax contrast. |
| Fields and composer | `controlBorder` where the outline identifies a field. Preserve drafts after errors and on session switches. Enter inserts a line; Cmd/Ctrl+Enter sends only from the composer after composition ends. |
| Conversation | Show the speaker, then content. Keep Copy on the fence it affects. Keep the reader's place when history grows. Don't move keyboard focus on a delta. |
| Send and Stop | Fill Send only. Give Stop a square icon, explicit label and `error` ink on a neutral surface. Bind it to the session selected at activation. |
| Tools and approvals | Keep the operation and affected resource visible. Show pending input in `warning`, with explicit choices such as Allow once and Reject. No implicit approval. |
| Diff | Keep `+` and `−` markers with `added`/`removed` ink and matching surfaces. Hunk headers use `info`, context `text`, metadata `muted`. |
| Status and gaze | Keep branch and connection quiet. Show “Public” in `muted`, “Replay” explicitly, and camera live with a distinct indicator and `cameraLive` label. No camera action from a theme or focus change. |

**Interaction states**

- Hover uses `hover` on neutral controls; Send uses `primaryHover`, then
  `primaryPressed` while down. No movement or change in hit area.
- Keyboard focus uses a 2 pt `focus` outline with a dark gap. Show it even
  on selected rows. Restore focus when a panel closes. Disabled means
  `disabledText` on `raised` and no activation by mouse or shortcut.
- Distinguish running (progress and label), completed (check and `success`),
  interrupted (stop mark and label, partial output retained), failed (`error`
  and recovery), and disconnected (stale state and reconnect). Never use
  color alone or present silence as completion.
- On first load reserve the shape of the result. Keep known rows during
  refresh. For empty results provide the next useful action. For a rejected
  input identify the field, reason and remedy. Keep motion local to the
  changed object; respect reduced motion and never delay input for animation.

## Do's and Don'ts

- Reuse the existing native control before making a new one. Change one
  relationship at a time. Preserve selection, scroll, unsaved files and
  session identity across redraws.
- Cut decorative metrics, giant welcome headings, nested cards, ornamental
  badges, neon glows, gradients and repeated accent fills. No fabricated
  activity, emoji controls, or monospace labels for atmosphere.
- Keep design changes in first-party code. Use [Impeccable](.agents/skills/boobs-impeccable/SKILL.md)
  to implement and [inspect native captures](.agents/skills/boobs-impeccable/references/native-review.md).
  Use [Taste](.agents/skills/boobs-taste/SKILL.md) for visual exploration only.
