# AP.Lab | AX Insight Report reproduction material: processing state of AI agent PRs in public repositories

[한국어](README.md)

This repository reproduces Exhibit 4 (p. 5) of "How Should AI Transformation Be Evaluated" (AP.Lab, 2026; report in Korean).

## The report

- English: [report/AP-Lab_AX-Insight-Report_2026-12_EN.pdf](report/AP-Lab_AX-Insight-Report_2026-12_EN.pdf)
- Korean (original): [report/AP-Lab_AX-Insight-Report_2026-12_KO.pdf](report/AP-Lab_AX-Insight-Report_2026-12_KO.pdf)

## Contents

| File | Content |
|---|---|
| `gh_pr_outcomes.py` | Counting script. Calls the GitHub Search API and counts PRs per group and state |
| `results_2026-12-17.json` | Raw data: every search query executed, `total_count` and `incomplete_results` per query, collection time |
| `results_2026-12-17.csv` | Aggregated table per group |
| `report/` | The full report as PDF, in English and Korean |
| `README.md` / `README.en.md` | Method, account lists, checks, limitations (Korean / English) |

## How to run

```bash
gh auth login            # a token of any GitHub account
python3 gh_pr_outcomes.py --from 2026-10-01 --to 2026-10-31 --out results
```

The Search API allows 30 calls per minute; the script waits 2.2 seconds between queries. All 30 queries take about two minutes.

## Scope and conditions

- **Period:** PRs created between 1 and 31 October 2026 (`created:2026-10-01..2026-10-31`)
- **Collected:** 17 December 2026, 01:25 KST. Every PR was at least six weeks old at that time
- **States (observed states only):**
  - `all`: `is:pr`
  - `merged`: `is:merged`
  - `closed_without_merge`: `is:unmerged is:closed`
  - `open`: `is:open`
  - `merged_with_approving_review`: `is:merged review:approved`

### AI agent accounts (by author)

| Tool | Account |
|---|---|
| GitHub Copilot | `app/copilot-swe-agent` |
| Devin | `app/devin-ai-integration` |
| Claude | `app/claude` |
| Cursor | `app/cursor` |
| Jules | `app/google-labs-jules` |

### Accounts excluded from human PRs (baseline)

The five agent accounts above and the following eight automation bots:
`app/dependabot`, `app/renovate`, `app/github-actions`, `app/pre-commit-ci`, `app/allcontributors`, `app/imgbot`, `app/snyk-bot`, `app/mergify`

The exact query strings are kept in `queries[].query` of `results_2026-12-17.json`.

## Results (collected 17 December 2026)

| Group | Total | Merged | Closed without merge | Open | Not merged | Approving review among merged |
|---|---:|---:|---:|---:|---:|---:|
| GitHub Copilot | 58,685 | 72% | 14% | 14% | 28% | 4% |
| Devin | 52,461 | 73% | 10% | 17% | 27% | 13% |
| Claude | 11,927 | 85% | 9% | 6% | 15% | 14% |
| Cursor | 27,925 | 19% | 12% | 69% | 81% | 18% |
| Jules | 10,582 | 47% | 26% | 27% | 53% | 10% |
| **All AI agents** | **161,580** | **62%** | **13%** | **25%** | **38%** | **10%** |
| Humans (bots excluded) | 27,238,798 | 87% | 8% | 5% | 13% | 8% |

Shares use the sum of the three states (merged, closed without merge, open) as denominator.

## How omissions and errors were checked

1. **Search omissions:** every query response has `incomplete_results` equal to `false` (all 30).
2. **State sums:** for each group, the sum of the three states equals `all` (`check_sum_matches`). All five agent groups match; the human group differs by one PR out of more than 27 million, which I read as a PR that changed state between queries.
3. **Rerun stability:** the count was run twice on the same day, about one hour apart. Group counts differ by a few PRs at most, and the shares in the report do not change. Open PRs are merged or closed over time, so a different collection time gives different numbers.

## Scope of interpretation and limitations

- **Observation versus interpretation:** the count observes only the state of PRs. Not every open PR is waiting for verification; PRs abandoned by their authors are included. Not every PR closed without merge was rejected for quality; duplicates, changes of direction and experimental PRs can be included.
- **AI-assisted PRs:** AI-assisted PRs submitted from human accounts fall into the human group. Only PRs written directly by agent accounts are classified as AI agent PRs.
- **Representativeness:** public repositories contain many self-merges in personal projects and do not represent company environments. The result is used only as evidence of direction.
- **Causality:** the data shows correlation only. It does not decide the cause of differences between tools (tool quality, way of use, repository characteristics).

## Citation

AP.Lab (Yuri Ahn). "How Should AI Transformation Be Evaluated" (AI 전환은 무엇으로 평가해야 하는가). 2026. Exhibit 4, own analysis (GitHub Search API).
