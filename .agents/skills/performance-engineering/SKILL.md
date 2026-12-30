---
name: performance-engineering
description: Measure BOOBS startup, idle cost, typing latency, scrolling or performance regressions.
---

Record the host, display, compiler flags and workload. Measure a release build
with five fresh process launches to interactive, idle CPU and resident memory,
p95 input latency under two streams and scrolling over 10,000 messages.
Separate native app, tracker and server costs; count shared processes once.
For a comparison match the project, provider fixture, OpenCode version and
display, including renderer children. Report raw samples and unmeasured cases.
Do not infer input latency from a parser benchmark.
