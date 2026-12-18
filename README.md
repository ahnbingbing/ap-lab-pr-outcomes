# AP.Lab | AX Insight Report 재현 자료: 공개 저장소의 AI agent PR 처리 상태

[English](README.en.md)

「AI 전환은 무엇으로 평가해야 하는가」(AP.Lab, 2026)의 Exhibit 4(p5)를 재현하는 자료입니다.

## 보고서

- 한국어(원본): [report/AP-Lab_AX-Insight-Report_2026-12_KO.pdf](report/AP-Lab_AX-Insight-Report_2026-12_KO.pdf)
- 영어: [report/AP-Lab_AX-Insight-Report_2026-12_EN.pdf](report/AP-Lab_AX-Insight-Report_2026-12_EN.pdf)

## 구성

| 파일 | 내용 |
|---|---|
| `gh_pr_outcomes.py` | 집계 script. GitHub Search API를 호출해 그룹별·상태별 PR 건수를 집계 |
| `results_2026-12-17.json` | 원자료. 실행한 검색 조건 전체, 쿼리별 `total_count`와 `incomplete_results`, 수집 시각 |
| `results_2026-12-17.csv` | 그룹별 집계표 |
| `report/` | 보고서 전문 PDF(한국어, 영어) |
| `README.md` | 방법, 계정 목록, 검증 방법, 한계 |

## 실행 방법

```bash
gh auth login            # 임의의 GitHub 계정 토큰
python3 gh_pr_outcomes.py --from 2026-10-01 --to 2026-10-31 --out results
```

Search API의 호출 한도는 분당 30회이며, script는 쿼리 사이에 2.2초를 쉽니다. 전체 30개 쿼리는 약 2분이 걸립니다.

## 집계 대상과 조건

- **대상 기간:** 2026년 10월 1일~31일에 생성된 PR(`created:2026-10-01..2026-10-31`)
- **집계 시점:** 2026년 12월 17일 01:25(KST). 모든 PR이 생성 후 6주 이상 지난 시점
- **상태 구분(관측된 상태만 사용):**
  - `all`: `is:pr`
  - `merged`: `is:merged`
  - `closed_without_merge`: `is:unmerged is:closed`
  - `open`: `is:open`
  - `merged_with_approving_review`: `is:merged review:approved`

### AI agent 계정(작성자 기준)

| 도구 | 계정 |
|---|---|
| GitHub Copilot | `app/copilot-swe-agent` |
| Devin | `app/devin-ai-integration` |
| Claude | `app/claude` |
| Cursor | `app/cursor` |
| Jules | `app/google-labs-jules` |

### 사람 PR(비교 기준)에서 제외한 계정

위 agent 계정 5개와 다음 자동화 봇 8개입니다.
`app/dependabot`, `app/renovate`, `app/github-actions`, `app/pre-commit-ci`, `app/allcontributors`, `app/imgbot`, `app/snyk-bot`, `app/mergify`

실제 검색 조건 문자열은 `results_2026-12-17.json`의 `queries[].query`에 그대로 남아 있습니다.

## 결과(2026년 12월 17일 수집)

| 그룹 | 전체 | merge됨 | merge 없이 종료 | 열린 상태 | merge되지 않음 | merge 중 승인 리뷰 |
|---|---:|---:|---:|---:|---:|---:|
| GitHub Copilot | 58,685 | 72% | 14% | 14% | 28% | 4% |
| Devin | 52,461 | 73% | 10% | 17% | 27% | 13% |
| Claude | 11,927 | 85% | 9% | 6% | 15% | 14% |
| Cursor | 27,925 | 19% | 12% | 69% | 81% | 18% |
| Jules | 10,582 | 47% | 26% | 27% | 53% | 10% |
| **AI agent 전체** | **161,580** | **62%** | **13%** | **25%** | **38%** | **10%** |
| 사람(봇 제외) | 27,238,798 | 87% | 8% | 5% | 13% | 8% |

비율은 세 상태(merge됨, merge 없이 종료, 열린 상태)의 합을 분모로 계산했습니다.

## 누락과 오차의 확인 방법

1. **검색 누락:** 모든 쿼리 응답의 `incomplete_results`가 `false`인지 확인했습니다(30개 모두 `false`).
2. **상태 합계:** 그룹별로 세 상태의 합이 `all`과 일치하는지 확인했습니다(`check_sum_matches`). agent 5개 그룹은 모두 일치했고, 사람 그룹은 2,700만여 건 중 1건 차이가 있었습니다. 쿼리 사이에 상태가 바뀐 PR로 판단합니다.
3. **재실행 안정성:** 같은 날 약 1시간 간격으로 두 번 집계했습니다. 그룹별 건수 차이는 최대 수 건이며, 보고서의 비율은 변하지 않았습니다. 열린 PR은 시간이 지나며 merge되거나 종료되므로, 집계 시점이 다르면 수치가 달라집니다.

## 해석의 범위와 한계

- **관측과 해석의 구분:** 집계는 PR의 상태만 관측합니다. 열린 PR이 모두 검증을 기다리는 것은 아니며, 작성자가 방치한 PR도 포함됩니다. merge 없이 종료된 PR도 모두 품질 문제로 기각된 것은 아니며, 중복, 방향 변경, 실험 목적의 PR이 포함될 수 있습니다.
- **AI 보조 PR:** 사람 계정으로 제출된 AI 보조 PR은 사람 그룹에 포함됩니다. agent 계정이 직접 작성한 PR만 AI agent 그룹으로 분류됩니다.
- **대표성:** 공개 저장소에는 개인 프로젝트의 자체 merge가 많아 기업 환경을 대표하지 않습니다. 결과는 방향의 근거로만 사용했습니다.
- **인과:** 상관관계를 보여 줄 뿐이며, 도구 간 차이의 원인(도구 품질, 사용 방식, 저장소 특성)을 판정하지 않습니다.

## 인용

AP.Lab(Yuri Ahn). 「AI 전환은 무엇으로 평가해야 하는가」. 2026. Exhibit 4, 본 보고서 분석(GitHub Search API).

© 2026 AP.Lab (Yuri Ahn). 집계 script는 자유롭게 재사용할 수 있습니다.
