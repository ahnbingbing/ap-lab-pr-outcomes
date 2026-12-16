"""AP.Lab | AX Insight Report: PR outcome counts for AI coding agents vs humans on public GitHub.

Reproduces Exhibit 4 (p5) of "AI 전환은 무엇으로 평가해야 하는가" (2026).
Requires the GitHub CLI (`gh`) authenticated with any token. Uses the Search API (issues endpoint),
which returns exact `total_count` values; every query result is checked for `incomplete_results`.

Usage:  python3 gh_pr_outcomes.py [--from 2026-10-01 --to 2026-10-31] [--out results]
"""
import argparse, csv, datetime, json, subprocess, sys, time

AGENTS = {  # official app (bot) accounts that author PRs directly
    "GitHub Copilot": "app/copilot-swe-agent",
    "Devin": "app/devin-ai-integration",
    "Claude": "app/claude",
    "Cursor": "app/cursor",
    "Jules": "app/google-labs-jules",
}
# Accounts excluded from the human baseline: the agents above plus common automation bots.
EXCLUDED_BOTS = ["app/dependabot", "app/renovate", "app/github-actions", "app/pre-commit-ci",
                 "app/allcontributors", "app/imgbot", "app/snyk-bot", "app/mergify"] + list(AGENTS.values())
STATES = {  # observed PR states (no interpretation)
    "all": "",
    "merged": "is:merged",
    "closed_without_merge": "is:unmerged is:closed",
    "open": "is:open",
    "merged_with_approving_review": "is:merged review:approved",
}


def search_count(q, retries=5):
    for i in range(retries):
        r = subprocess.run(["gh", "api", "-X", "GET", "search/issues", "-f", f"q={q}", "-f", "per_page=1"],
                           capture_output=True, text=True)
        try:
            d = json.loads(r.stdout)
            if "total_count" in d:
                return d["total_count"], d["incomplete_results"]
        except json.JSONDecodeError:
            pass
        time.sleep(20 * (i + 1))  # search rate limit: 30 requests/min
    sys.exit(f"query failed: {q}\n{r.stdout[:300]}{r.stderr[:300]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="d0", default="2026-10-01")
    ap.add_argument("--to", dest="d1", default="2026-10-31")
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    created = f"created:{a.d0}..{a.d1}"
    groups = {name: f"author:{acc}" for name, acc in AGENTS.items()}
    groups["Human (bots excluded)"] = " ".join(f"-author:{b}" for b in EXCLUDED_BOTS)
    rows, queries = [], []
    for g, flt in groups.items():
        row = {"group": g}
        for k, st in STATES.items():
            q = " ".join(x for x in ["is:pr", flt, st, created] if x)
            n, inc = search_count(q)
            row[k] = n
            queries.append({"group": g, "state": k, "query": q, "total_count": n, "incomplete_results": inc})
            time.sleep(2.2)
        row["check_sum_matches"] = row["merged"] + row["closed_without_merge"] + row["open"] == row["all"]
        rows.append(row)
        print(row, flush=True)
    stamp = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    json.dump({"collected_at_utc": stamp, "created_range": [a.d0, a.d1], "queries": queries, "rows": rows},
              open(f"{a.out}.json", "w"), indent=1, ensure_ascii=False)
    with open(f"{a.out}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    print("incomplete_results in any query:", any(q["incomplete_results"] for q in queries))


if __name__ == "__main__":
    main()
