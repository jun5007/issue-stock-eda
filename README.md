**English** | [한국어](./README.ko.md)

# News/Search Trends & Stock Market Response

[Portfolio / 포트폴리오](https://jun5007.github.io/ko/) · [GitHub profile](https://github.com/jun5007)

**Quick links / 빠른 탐색:** [Summary](#30-second-summary) · [Method](#methodology) · [My contribution](#my-contribution) · [Reproduction](#reproduction-status)

> Exploratory analysis of market-attention proxies and next-trading-day price and volume responses
> 4-person team project · Year 2, Semester 2, 2025

## 30-Second Summary

| Question | Answer |
|---|---|
| Research problem | Whether news and search activity are associated with next-trading-day market responses |
| My contribution | Joint collection and organization, final data consolidation, and main visualizations |
| Evidence available | [Sanitized analysis Notebook](./notebooks/01_team_integrated_analysis.ipynb), data contract, and documented historical records |
| Recomputed result | Attention is barely related to next-day returns (r=0.02). The volume correlation (r=0.70) falls to 0.07 after accounting for stock differences and same-day volume |
| Interpretation boundary | Market-attention proxy only; neither investor psychology nor causality was measured |

On 2026-12-27 the full public Notebook was run on the private source data and reproduced the historical 0.03 and 0.56. The source data cannot be shared, so others cannot repeat the calculation from this repository alone.

## Project Overview

This project explored whether changes in news volume and search activity were associated with next-trading-day stock-price and trading-volume responses. News counts and search volume were combined into an `issue_intensity` variable as an interpretive **market-attention proxy**.

In this project, the term FOMO does not mean that investor psychology or behavior was directly observed or measured. The analysis was exploratory and was not designed to establish causality or validate a trading strategy.

## Research Question

The project considered days with increased news and search activity as periods of higher market attention and explored three questions:

1. Is higher market attention associated with the direction of next-trading-day returns?
2. Is higher market attention associated with next-trading-day trading volume?
3. Can stock-level response patterns be grouped through exploratory clustering?

## Project Status

| Item | Current public status |
|---|---|
| Project type | **Team Project** |
| Repository type | **Documentation + sanitized refactored Notebook** |
| Project documentation | Public in this README |
| Data documentation | Public in [`data/README.md`](./data/README.md) |
| Analysis code and Notebook | [`notebooks/01_team_integrated_analysis.ipynb`](./notebooks/01_team_integrated_analysis.ipynb) |
| Original, derived, and sample data | Not public in this repository |
| Environment list | [`requirements.txt`](requirements.txt) is public but does not pin package versions |
| Independent reproduction | **Conditional.** Full run completed on the author's private source data |

The public Notebook shows the analysis flow. Recomputing the numbers requires permitted source data in the same format.

## Data Sources

| Source | Data | Intended use |
|---|---|---|
| [KRX Information Data System](https://data.krx.co.kr/) | Daily prices, trading volume, and investor-flow fields | Price, volume, and flow responses |
| [Naver DataLab](https://datalab.naver.com/) | Search volume by stock | Public-attention proxy |
| [BIGKinds](https://www.bigkinds.or.kr/) | News-article counts by stock | News-attention proxy |

The historical analysis covered 10 stocks: Samsung Electronics, NAVER, Kakao, Hyundai Motor, LG Energy Solution, Celltrion, Ecopro, Pearl Abyss, POSCO Future M, and Hanwha Ocean.

The original team documents record an integrated dataset of **3,620 rows × 29 variables**. A run on the archived source data produced the same shape, covering 2024-12-02 to 2025-11-28; 2,400 of those rows (240 days) are trading days. Collection dates and the rationale for selecting the 10 stocks cannot be confirmed.

The user approved publication of the reviewed team code on 2026-07-29. Original CSV, XLSX, and HWP files, copied figures, and the team report remain excluded because code approval does not establish data redistribution or document-publication rights.

## Methodology

The original team documents and the public refactored Notebook describe the following workflow. The Notebook was run end to end on the private source data.

The public Notebook follows this flow:

```mermaid
flowchart LR
  A["News counts and<br/>search volume"] --> C["Join by stock and date"]
  B["Price, volume,<br/>investor flows"] --> C
  C --> D["Compute issue intensity<br/>link next trading day"]
  D --> E["Volatility and volume spikes<br/>K-Means"]
  D --> F["Time series per stock"]
  D --> G["Compare 3 trading days<br/>before and after events"]
```

### Historical data processing

1. Reshape stock-level wide-format data into long format using `date`, `종목`, and `변수`.
2. Merge news, search, and market data using `date` and `종목`.
3. Create `next_trade_date` to associate events on market holidays with the next trading day.
4. Forward-fill price and holding-related fields.
5. Fill missing trading-volume and investor-flow fields with `0` according to the analysis definitions.
6. Apply `log1p` transformations to news counts and search volume.

| Variable | Historical definition |
|---|---|
| `뉴스_log` | `log1p(뉴스건수)` |
| `검색_log` | `log1p(검색량)` |
| `이슈강도` | `뉴스_log + 검색_log` |
| `등락률_abs` | Absolute value of the daily return |
| `거래량_log` | `log1p(거래량)` |
| `등락률_next` | Next-trading-day return |
| `거래량_log_next` | Next-trading-day log trading volume |

### Historical analysis design

- **Clustering:** Standardize summary measures related to return volatility and trading-volume spikes, then apply the historically recorded K-Means setting of `K=3`.
- **Event comparison:** Select the single highest-`이슈강도` date for each stock and compare returns and trading volume around that event.
- **Holiday handling:** Associate an event on a market holiday with the next trading day.
- **Correlation review:** Compare `이슈강도` with next-trading-day returns and trading volume, including stock-level differences.

These methods applied techniques learned in class to a limited exploratory dataset. They do not constitute a new algorithm or a validated causal model.

The public Notebook defines event days differently. Instead of picking the single highest day, it treats every day whose issue intensity exceeds the mean of the last 20 observations by more than two standard deviations as an event, and compares three trading days before and after. The Notebook does not contain code for the correlations listed below.

## My Contribution

- Collected Naver search-volume data together with the other team members.
- Organized BIGKinds news data together with the other team members.
- Completed the final consolidation of the collected data and analysis results.
- Was responsible for the main visualization work.

## Results

| Comparison | Correlation | 95% interval |
|---|---:|---|
| Historical method (3,620 rows incl. non-trading days): return | 0.035 | matches the recorded 0.03 |
| Historical method (3,620 rows incl. non-trading days): volume | 0.556 | matches the recorded 0.56 |
| 2,400 trading-day rows: next-day return | 0.019 | −0.019 to 0.054 |
| 2,400 trading-day rows: next-day volume | 0.696 | 0.673 to 0.714 |
| Volume, stock means removed | 0.368 | 0.298 to 0.425 |
| Volume, stock means removed + same-day volume controlled | **0.069** | 0.016 to 0.112 |

Intervals come from 400 resamples of consecutive 5-trading-day blocks, computed by [`scripts/check_association.py`](./scripts/check_association.py).

Stocks with high attention also trade more in general, and busy days follow busy days. Once both are removed, the attention score adds little about next-day volume. No relationship with return direction was found.

The team documents recorded a `K=3` cluster containing only Ecopro; in the public Notebook the single-stock cluster is Pearl Abyss instead. The result depends on the event definition, and K=2 has a higher silhouette score (0.50) than K=3 (0.39), so it is not treated as a market pattern.

These observations describe associations in one year of data for 10 stocks. They do not establish a causal relationship between news or search activity and subsequent price or volume changes.

## Limitations

- News volume and search volume are indirect market-attention proxies, not direct measurements of investor FOMO, psychology, or behavior.
- The analysis did not separate positive and negative news, so different meanings of increased attention may be mixed.
- The sample was limited to 10 stocks and one representative event per stock.
- The recomputation accounts for stock differences and same-day volume but not for market-wide movement. It must not be interpreted causally.
- Clustering used only 10 stocks, and its membership changes with the event definition.
- A sanitized refactored Notebook is public, but original, derived, and sample data are not.

## Lessons Learned and Next Steps

Organizing and visualizing search and news data reinforced that these variables are closer to indirect measures of market attention than direct measurements of investor psychology.

The project also showed that an interesting visualization does not justify a causal conclusion, and that a cluster containing only one stock is too unstable to generalize as a recurring market pattern.

Future work would test whether the observations remain stable across different analysis periods and cluster counts.

## Public Code

- [`notebooks/01_team_integrated_analysis.ipynb`](./notebooks/01_team_integrated_analysis.ipynb)

The Notebook is a `PORTFOLIO_REFACTORED_VERSION` of a team artifact. It may differ from the historically submitted or presented file and is not presented as solely authored code. Embedded outputs, execution counts, copied news excerpts, individual article links, local absolute paths, and inline installation commands were removed.

The separate two-stock visualization candidate was not selected because its sources and input files do not match the primary public flow.

## Reproduction Status

The full Notebook was run on the author's archived source data (2026-12-27). Original, derived, and sample data are not redistributed, so other environments need data obtained under each source's terms. `requirements.txt` does not pin versions.

```bash
python scripts/check_association.py --self-test   # check the calculation without data
python scripts/check_association.py               # recompute after running the Notebook
```

## License and Reuse

No open-source license is assigned. The code is based on team work, so please ask before reusing it. Market, search, and news data remain subject to the terms of each source.

---

[Back to English Profile](https://github.com/jun5007) · [View English Portfolio](https://jun5007.github.io/)

### Additional robustness checks / 추가 안정성 검사

The moving-block bootstrap validates date-stock keys, block size and repetition count; residualization handles constant controls without an ill-conditioned fit. Synthetic tests check deterministic sampling and invalid data. Historical numerical results are unchanged, not independently recomputed here.
