"""이슈강도와 다음 거래일 반응의 상관을 종목 차이와 당일 거래량을 고려해 다시 계산한다.

입력은 공개 Notebook이 만드는 outputs/derived/이슈기준_통합데이터_final.csv 이다.
    python scripts/check_association.py             # 상관계수와 95% 구간
    python scripts/check_association.py --self-test # 자료 없이 계산식만 확인
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

CSV = Path(__file__).resolve().parents[1] / "outputs/derived/이슈기준_통합데이터_final.csv"
COLS = ["이슈강도", "거래량_log", "거래량_log_next", "등락률_next"]


def residual(y, x):
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    centered = x - x.mean()
    denominator = np.dot(centered, centered)
    # Constant control variable: only the intercept is identifiable.
    slope = np.dot(centered, y - y.mean()) / denominator if denominator > 0 else 0.0
    return y - y.mean() - slope * centered


def associations(df):
    if len(df) < 2 or df[["종목", *COLS]].isna().any().any():
        raise ValueError("At least two complete observations are required")
    if not np.isfinite(df[COLS].to_numpy(dtype=float)).all():
        raise ValueError("Non-finite observation")
    within = df[COLS] - df.groupby("종목")[COLS].transform("mean")
    issue, today, tomorrow, ret = (within[c] for c in COLS)
    return pd.Series({
        "수익률: 단순": df["이슈강도"].corr(df["등락률_next"]),
        "수익률: 종목 평균 제거": issue.corr(ret),
        "거래량: 단순": df["이슈강도"].corr(df["거래량_log_next"]),
        "거래량: 종목 평균 제거": issue.corr(tomorrow),
        "거래량: 종목 평균 제거 + 당일 거래량 통제": np.corrcoef(
            residual(issue, today), residual(tomorrow, today))[0, 1],
    })


def bootstrap(df, repeats=400, block=5, seed=42):
    """같은 날의 종목을 함께 묶고 연속한 5거래일 단위로 다시 뽑는다."""
    if not isinstance(repeats, int) or isinstance(repeats, bool) or repeats < 1:
        raise ValueError("repeats must be a positive integer")
    if not isinstance(block, int) or isinstance(block, bool) or block < 1:
        raise ValueError("block must be a positive integer")
    frame = df.copy()
    frame["date"] = pd.to_datetime(frame["date"], errors="raise")
    if frame["date"].isna().any() or frame.duplicated(["date", "종목"]).any():
        raise ValueError("Missing date or duplicate date-stock observation")
    days = [g for _, g in frame.groupby("date", sort=True)]
    if len(days) < block:
        raise ValueError("Not enough trading days for the requested block")
    rng = np.random.default_rng(seed)
    rows = []
    for _ in range(repeats):
        starts = rng.integers(0, len(days) - block + 1, -(-len(days) // block))
        picked = (starts[:, None] + np.arange(block)).ravel()[: len(days)]
        rows.append(associations(pd.concat([days[i] for i in picked], ignore_index=True)))
    return pd.DataFrame(rows).quantile([0.025, 0.975])


def self_test():
    """종목 수준과 당일 거래량만으로 만든 관계는 통제 뒤 사라져야 한다."""
    rng = np.random.default_rng(0)
    level = np.repeat(np.arange(10.0), 400)
    today = level + rng.normal(size=4000)
    df = pd.DataFrame({
        "종목": level.astype(int), "거래량_log": today,
        "이슈강도": today + rng.normal(size=4000),
        "거래량_log_next": today + rng.normal(size=4000),
        "등락률_next": rng.normal(size=4000),
    })
    r = associations(df)
    assert r["거래량: 단순"] > 0.8
    assert 0.4 < r["거래량: 종목 평균 제거"] < 0.6
    assert abs(r["거래량: 종목 평균 제거 + 당일 거래량 통제"]) < 0.05
    print("self-test 통과")


def main():
    df = pd.read_csv(CSV)
    print(f"전체 {len(df)}행 (휴장일 포함): 수익률 r={df['이슈강도'].corr(df['등락률_next']):.3f}, "
          f"거래량 r={df['이슈강도'].corr(df['거래량_log_next']):.3f}")
    traded = df[df["거래량"] > 0].dropna(subset=COLS)
    print(f"거래일만 {len(traded)}행, {traded['date'].nunique()}일")
    interval = bootstrap(traded)
    for name, value in associations(traded).items():
        print(f"{name}: {value:.3f} (95% {interval[name].iloc[0]:.3f} ~ {interval[name].iloc[1]:.3f})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    self_test() if parser.parse_args().self_test else main()
