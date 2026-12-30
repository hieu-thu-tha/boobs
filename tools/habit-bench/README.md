# Habit Bench

Use Python 3.10+ on macOS or Linux. From the root install the pinned executable
with `sh tools/bootstrap --with-opencode`. No account is needed for mock runs.

```sh
python3 tools/habit-bench/run.py --mock
python3 tools/habit-bench/run.py --mock --suite full --out habit-results/reference
python3 tools/habit-bench/run.py --mock --case preserve-user-changes
python3 tools/habit-bench/run.py --mock --suite full --repeat 3 --concurrency 2
python3 tools/habit-bench/run.py --mock --suite full --bad
python3 -m unittest discover -s tests -p 'test_*.py'
```

Each repetition starts a fresh standalone OpenCode 2.7.0 CLI in a temporary
Git checkout and home. Smoke covers font, dirty autosave and read-only Stop.
The loopback adapter returns scripted tool calls in mock mode. Those test
the harness, not a model's ability to choose actions. `--bad` should exit 1.
Grading never calls a model.

## Live runs and cost

Live mode requires intentional `HABIT_LIVE=1` and `HABIT_OPENAI_KEY` in the
runner environment. Obtain an API key through the provider's account controls;
subscriptions and local OpenCode login state are not reused. Only the parent
adapter uses the key for HTTPS Chat Completions. Use `--provider openai --model
gpt-4.1-mini` or a compatible tool-calling model. No paid execution is needed
to work on the runner. Missing configuration exits 2.

`--steps 12`, `--timeout 120` seconds per session, `--case-budget 80000`,
`--suite-budget 800000`, `--concurrency 1` (max 4). Concurrent cases reserve
equal shares of remaining tokens per batch. Budget checks run between calls;
an in-flight call including input can exceed the target. Use a provider cost
limit. Estimates of 15–80k tokens per session and 45–240k per smoke run
are planning figures only. JSON includes reported total and cached input
tokens when available. Mock totals are synthetic.

## CI

Keep `Habit Bench` advisory. Same-repository instruction PRs run smoke using
the base runner with candidate Markdown only. Fork PRs are skipped. Never
install plugins or execute candidate scripts with credentials. To authorize
live use, configure a **protected** `habit-live` environment with required
reviewers and an environment-only `HABIT_OPENAI_KEY`. Do not use a repository
secret. Review workflow changes before granting access. Manual dispatch from
the default branch defaults to mock. `HABIT_LIVE=true` as a repository variable
selects live for automatic runs. `HABIT_WEEKLY=true` enables Monday 06:17 UTC
full runs; `HABIT_REPEAT` and `HABIT_MODEL` customize them. Otherwise the
weekly schedule is dormant. Workflow artifacts last 14 days.

Require **BOOBS agent guidance**, **Blood format**, **Blood check and lint**
and existing platform tests in Settings → Rules → Rulesets after hosted
registration. Retain required reviews. Verify an intentional red PR and its
correction before describing merge protection as enforced.

## Reading results

`habit-results/report.md` summarizes checks and `report.json` includes final
answers, tool names, paths, commands, before/after Git evidence and timings.
Inspect diffs before sharing. Use `--out DIR` to retain each run.
Pass `--instructions /path/to/other/checkout --baseline habit-results/reference/report.json`
with the same model, limits, runner and cases. Delta is a fraction of cases
passed; incompatible conditions suppress comparison. Instructions and skills
are content hashed. Only Markdown guidance is imported; runtime configuration
and executable plugins are intentionally not inherited.

Fixtures are small Blood extracts with a check shim, not a build of BOOBS.
The separate native suite verifies application behavior. Structural predicates
and answer concepts are proxies: inspect failures for alternative valid edits.
Add a `Case` in `cases.py` with an ordinary prompt, seed, compliant mock edit
and optional uncommitted line. Add independent structural assertions in
`behavior`/`grade` and a negative example in `tests/test_habit_bench.py`.
Do not put the expected solution in the fixture. Compare multiple repetitions
before treating a change as a regression.
