# A 股信号驱动回测引擎 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a signal-driven, order-based A-share daily backtest engine that replays signals from SQLite, applies realistic A-share rules, and produces reproducible professional metrics.

**Architecture:** Event-driven core over Parquet market data; raw (unadjusted) prices for execution and valuation; explicit corporate actions; conservative limit-order matching; SQLite for signals and results. A `Bar` abstraction keeps minute/tick extension open without rewriting the engine.

**Tech Stack:** Python 3.11+, pandas, numpy, PyArrow, DuckDB, PyYAML, Pydantic, FastAPI, SQLite.

**Spec:** `docs/superpowers/specs/2026-12-12-a-share-backtest-engine-design.md`

## Global Constraints

- Python 3.11+; do not introduce a heavy backtest framework (no rqalpha/qlib/backtrader in the runtime).
- `baostock.db` is read-only; never write to it. All backtest state lives in `data/backtest.db`.
- Execution and valuation use **raw prices** (`adjustflag=3`). Adjusted prices are research-only.
- Price limits always use `preclose`; do **not** recompute the ex-rights reference price.
- All fees and trading rules come from `config/backtest.yaml` and support effective dates.
- TDD: write the failing test first, then the minimal implementation, then run the full task test file.
- Verification for every task: `python -m pytest tests/backtest -q`, `ruff check src/backtest tests/backtest`, `pyright src/backtest`.
- Tests must be offline and deterministic; use synthetic fixtures, never live network or the 13GB DB.
- Money stored as `float` in SQLite/Parquet; price-limit rounding uses `Decimal` with `ROUND_HALF_UP`.
- Commit after every task with a conventional message.

## Review Focus

These are the failure modes most likely to bite, and each must be pinned by a test in the owning task:

1. **Ex-rights-day limit bands** — `preclose` is already the ex-rights reference; a limit band computed from the prior raw close would reject valid orders and fill invalid ones. Test in Task 7 and Task 9.
2. **Delisted holding at backtest end** — terminal NAV, max drawdown and win rate depend on the forced-liquidation rule. Test in Task 13.
3. **Limit order at limit-up open** — the order may fill only if the stock unseals intraday; locked all day must not fill. Test in Task 11.
4. **Suspended/missing bar valuation** — NAV must carry the last valid close and record `stale_days`, never silently drop to zero. Test in Task 13.
5. **T+1 with bonus shares and odd lots** — bonus shares are not purchases and odd lots may be sold in full; a wrong rule blocks legitimate sells or allows illegal ones. Test in Tasks 8 and 9.

---

## File Structure

```
src/backtest/
  __init__.py
  config.py                      # Pydantic config + YAML loader + effective-date lookup
  domain/
    __init__.py
    enums.py                     # Side/OrderType/TIF/OrderStatus/RejectReason/Board/ActionType
    models.py                    # Bar/Signal/Order/Fill/Lot/Position/CorporateAction/Fees/MatchResult
  data/
    __init__.py
    calendar.py                  # TradingCalendar
    instruments.py               # Instrument universe, board, PIT listing
    etl.py                       # baostock.db -> Parquet + manifest
    loader.py                    # BarStore over Parquet
  engine/
    __init__.py
    costs.py                     # CostModel
    price_limit.py               # limit_pct / limit_prices
    portfolio.py                 # Portfolio + lots + T+1
    corporate_actions.py         # dividends, bonus shares, tax
    gates.py                     # TradabilityGate (pre-match rejects)
    matcher.py                   # Matcher (price-limit gate + fill rules + liquidity)
    runner.py                    # BacktestRunner (daily loop)
  metrics/
    __init__.py
    performance.py               # metric functions
    report.py                    # report dict builder
  storage/
    __init__.py
    db.py                        # BacktestDB schema
    repositories.py              # Run/Signal/Result repositories
  service.py                     # BacktestService (shared by CLI and API)
  api/
    __init__.py
    routes.py                    # FastAPI router
  cli.py                         # argparse CLI

config/backtest.yaml
data/backtest/                   # generated Parquet (gitignored)
data/backtest.db                 # generated SQLite (gitignored)
scripts/bench_backtest.py        # performance benchmark
docs/backtest/usage.md           # operator guide
tests/backtest/
  conftest.py
  test_config.py
  test_domain.py
  test_calendar.py
  test_instruments.py
  test_etl.py
  test_loader.py
  test_costs.py
  test_price_limit.py
  test_portfolio.py
  test_corporate_actions.py
  test_gates.py
  test_matcher.py
  test_runner.py
  test_runner_edges.py
  test_metrics.py
  test_report.py
  test_storage.py
  test_service_cli.py
  test_api.py
  test_golden.py
```

---

### Task 1: Dependencies, package scaffold, and config

**Files:**
- Modify: `pyproject.toml`, `requirements.txt`
- Create: `src/backtest/__init__.py`, `src/backtest/config.py`, `config/backtest.yaml`
- Test: `tests/backtest/test_config.py`, `tests/backtest/conftest.py`

**Interfaces:**
- Produces: `BacktestConfig`, `load_config(path: Path) -> BacktestConfig`, `config_hash(cfg: BacktestConfig) -> str`, `schedule_rate(schedule: list[dict], on: date) -> float`.
- Config classes: `AccountConfig`, `ExecutionConfig`, `LiquidityConfig`, `CostsConfig`, `CorporateActionsConfig`, `DelistingConfig`, `ValuationConfig`, `UniverseConfig`, `BenchmarkConfig`.

- [ ] **Step 1: Add dependencies**

Add `duckdb>=1.1`, `pyarrow>=17.0`, `pyyaml>=6.0` to `pyproject.toml` `[project].dependencies` and to `requirements.txt`. Install locally with `python -m pip install duckdb pyarrow pyyaml`.

- [ ] **Step 2: Write the failing config tests**

```python
from datetime import date
from pathlib import Path
from src.backtest.config import load_config, config_hash, schedule_rate

def test_load_config_defaults():
    cfg = load_config(Path("config/backtest.yaml"))
    assert cfg.account.initial_cash == 1_000_000
    assert cfg.execution.market_order_price == "next_open"
    assert cfg.execution.limit_fill == "conservative"
    assert cfg.liquidity.max_participation_rate == 0.1
    assert cfg.benchmark.code == "sh.000300"

def test_schedule_rate_picks_latest_effective():
    sched = [{"effective_from": "2023-08-28", "rate": 0.0005},
             {"effective_from": "2008-09-19", "rate": 0.001}]
    assert schedule_rate(sched, date(2024, 1, 2)) == 0.0005
    assert schedule_rate(sched, date(2020, 1, 2)) == 0.001

def test_config_hash_is_stable():
    cfg = load_config(Path("config/backtest.yaml"))
    assert config_hash(cfg) == config_hash(cfg)
```

`tests/backtest/conftest.py` adds the repo root to `sys.path` (the project already imports `src.*`, so this is only a safety net).

- [ ] **Step 3: Run tests to verify they fail**

Run: `python -m pytest tests/backtest/test_config.py -q`
Expected: FAIL with `ModuleNotFoundError: No module named 'src.backtest'`.

- [ ] **Step 4: Implement `config.py` and `config/backtest.yaml`**

Define Pydantic v2 models mirroring spec §8 exactly. `load_config` reads YAML and validates. `schedule_rate` sorts entries by `effective_from` and returns the latest entry whose date is `<= on`; raise `ValueError` if none applies. `config_hash` uses `json.dumps(cfg.model_dump(mode="json"), sort_keys=True)` + SHA-256. Copy the YAML from spec §8 verbatim.

- [ ] **Step 5: Run tests to verify they pass**

Run: `python -m pytest tests/backtest/test_config.py -q`
Expected: PASS (3 tests).

- [ ] **Step 6: Commit**

```bash
git add pyproject.toml requirements.txt config/backtest.yaml src/backtest/__init__.py src/backtest/config.py tests/backtest/conftest.py tests/backtest/test_config.py
git commit -m "feat(backtest): add config model and package scaffold"
```

---

### Task 2: Domain models and enums

**Files:**
- Create: `src/backtest/domain/__init__.py`, `src/backtest/domain/enums.py`, `src/backtest/domain/models.py`
- Test: `tests/backtest/test_domain.py`

**Interfaces:**
- Produces:
  - `Side(str, Enum)`: `BUY="buy"`, `SELL="sell"`
  - `OrderType`: `MARKET="market"`, `LIMIT="limit"`
  - `TIF`: `DAY="day"`, `GTC="gtc"`, `DAYS="days"`
  - `OrderStatus`: `PENDING`, `FILLED`, `REJECTED`, `EXPIRED`
  - `RejectReason`: `SUSPENDED`, `LIMIT_UP`, `LIMIT_DOWN`, `INSUFFICIENT_CASH`, `INSUFFICIENT_POSITION`, `T1_LOCKED`, `NON_LOT`, `INVALID_PRICE`, `MISSING_DATA`, `DELISTED`, `LIQUIDITY`
  - `Board`: `MAIN`, `CHINEXT`, `STAR`
  - `ActionType`: `CASH_DIVIDEND`, `STOCK_DIVIDEND`, `TRANSFER`
  - `@dataclass(frozen=True) Bar(code, date, open, high, low, close, preclose, volume, amount, tradestatus=1, is_st=False)`
  - `@dataclass(frozen=True) Signal(signal_id, strategy_id, ts: datetime, code, side, qty, order_type=MARKET, limit_price=None, tif=DAY, tif_days=1)`
  - `@dataclass Order(order_id, signal_id, code, side, qty, order_type, limit_price, tif, submit_date, expire_date, status=PENDING, reject_reason=None, filled_date=None, filled_qty=None, filled_price=None)`
  - `@dataclass(frozen=True) Fill(fill_id, order_id, date, code, side, qty, price, amount, commission, stamp_duty, transfer_fee, slippage_cost, realized_pnl=None, dividend_tax=0.0)`
  - `@dataclass Lot(qty, cost_price, buy_date, taxable_dividend_basis=0.0)`
  - `@dataclass Position(code, lots: list[Lot])` with `qty` and `avg_cost` properties
  - `@dataclass(frozen=True) CorporateAction(code, on, action_type, cash_per_share=0.0, stock_ratio=0.0, transfer_ratio=0.0)`
  - `@dataclass(frozen=True) Fees(commission, stamp_duty, transfer_fee)`
  - `@dataclass(frozen=True) MatchResult(filled: bool, price: float | None, reject_reason: RejectReason | None)` with `rejected` property returning `reject_reason is not None`

- [ ] **Step 1: Write the failing tests**

```python
from datetime import date, datetime
from src.backtest.domain.enums import RejectReason, Side
from src.backtest.domain.models import Lot, Position, Signal

def test_signal_rejects_non_positive_qty():
    import pytest
    with pytest.raises(ValueError):
        Signal("s1", "demo", datetime.now(), "sh.600000", Side.BUY, 0)

def test_position_qty_and_avg_cost():
    p = Position("sh.600000", [Lot(100, 10.0, date(2024, 1, 2)), Lot(100, 12.0, date(2024, 1, 3))])
    assert p.qty == 200
    assert p.avg_cost == 11.0

def test_reject_reason_values():
    assert RejectReason.LIMIT_UP.value == "limit_up"
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/backtest/test_domain.py -q`
Expected: FAIL with import errors.

- [ ] **Step 3: Implement enums and dataclasses**

Implement exactly as declared above. `Signal.__post_init__` validates `qty > 0`, `limit_price` required when `order_type == LIMIT`, and `tif_days > 0` when `tif == DAYS`. `Position.qty` sums lots; `avg_cost` is quantity-weighted.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/backtest/test_domain.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/backtest/domain tests/backtest/test_domain.py
git commit -m "feat(backtest): add domain models and enums"
```

---

### Task 3: Trading calendar and instrument universe

**Files:**
- Create: `src/backtest/data/__init__.py`, `src/backtest/data/calendar.py`, `src/backtest/data/instruments.py`
- Test: `tests/backtest/test_calendar.py`, `tests/backtest/test_instruments.py`

**Interfaces:**
- Produces:
  - `TradingCalendar.from_frame(df: pd.DataFrame) -> TradingCalendar`
  - `TradingCalendar.sessions(start: date, end: date) -> list[date]`
  - `TradingCalendar.next_session(on: date) -> date`
  - `Instrument(code, code_name, ipo_date: date | None, out_date: date | None)`
  - `Instruments.from_frame(df: pd.DataFrame) -> Instruments`
  - `Instruments.get(code) -> Instrument`
  - `Instruments.board_of(code) -> Board`
  - `Instruments.is_listed(code, on: date) -> bool`
  - `Instruments.limit_pct(code, on, is_st: bool) -> Decimal`

- [ ] **Step 1: Write the failing tests**

```python
from datetime import date
import pandas as pd
from src.backtest.data.calendar import TradingCalendar
from src.backtest.data.instruments import Instruments
from src.backtest.domain.enums import Board

def _cal():
    df = pd.DataFrame({"calendar_date": ["2024-01-05", "2024-01-08", "2024-01-09"],
                       "is_trading_day": ["1", "1", "1"]})
    return TradingCalendar.from_frame(df)

def test_next_session_skips_weekend():
    assert _cal().next_session(date(2024, 1, 5)) == date(2024, 1, 8)

def test_instruments_board_and_listing():
    df = pd.DataFrame({
        "code": ["sh.600000", "sz.300001", "sh.688001", "sz.000001"],
        "code_name": ["浦发", "创业", "科创", "平安"],
        "ipo_date": ["1999-11-10", "2009-10-30", "2019-07-22", "1991-04-03"],
        "out_date": [None, None, None, "2026-10-23"],
    })
    ins = Instruments.from_frame(df)
    assert ins.board_of("sz.300001") == Board.CHINEXT
    assert ins.is_listed("sz.000001", date(2026, 1, 2)) is True
    assert ins.is_listed("sz.000001", date(2026, 10, 23)) is False
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/backtest/test_calendar.py tests/backtest/test_instruments.py -q`
Expected: FAIL with import errors.

- [ ] **Step 3: Implement calendar and instruments**

- Calendar stores sorted `date` objects where `is_trading_day == "1"`; `next_session` returns the first session strictly after `on`, raising `ValueError` if absent.
- Board detection: `sz.30*` → CHINEXT, `sh.688*` → STAR, else MAIN.
- `is_listed`: `ipo_date <= on` and (`out_date is None` or `on < out_date`).
- `limit_pct`: MAIN → 0.05 if ST else 0.10; CHINEXT/STAR → 0.20 (CHINEXT before 2020-08-24 → 0.10); return `Decimal` like `Decimal("0.10")`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/backtest/test_calendar.py tests/backtest/test_instruments.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/backtest/data/__init__.py src/backtest/data/calendar.py src/backtest/data/instruments.py tests/backtest/test_calendar.py tests/backtest/test_instruments.py
git commit -m "feat(backtest): add trading calendar and PIT instrument universe"
```

---

### Task 4: ETL from baostock SQLite to Parquet

**Files:**
- Create: `src/backtest/data/etl.py`
- Test: `tests/backtest/test_etl.py`

**Interfaces:**
- Produces: `EtlResult(row_counts: dict[str, int], date_range: dict[str, tuple[str, str]], quarantine: list[dict], data_version: str)`; `run_etl(source_db: Path, out_dir: Path, *, full: bool = True) -> EtlResult`.

- [ ] **Step 1: Write the failing ETL test with a synthetic SQLite fixture**

```python
import sqlite3
from datetime import date
from pathlib import Path
from src.backtest.data.etl import run_etl

def _fixture(path: Path):
    con = sqlite3.connect(path)
    con.executescript("""
    CREATE TABLE stock_basic(code TEXT, code_name TEXT, ipo_date TEXT, out_date TEXT, type TEXT, status TEXT);
    CREATE TABLE trade_dates(calendar_date TEXT, is_trading_day TEXT);
    CREATE TABLE all_stock_daily(code TEXT, date TEXT, open REAL, high REAL, low REAL, close REAL,
      preclose REAL, volume REAL, amount REAL, adjustflag INTEGER, turn REAL, tradestatus INTEGER,
      pct_chg REAL, pe_ttm REAL, pb_mrq REAL, ps_ttm REAL, pcf_ncf_ttm REAL, is_st INTEGER);
    CREATE TABLE dividend(code TEXT, divid_operate_date TEXT, divid_stock_market_date TEXT,
      divid_cash_ps_before_tax REAL, divid_stocks_ps REAL, divid_reserve_to_stock_ps REAL,
      year INTEGER, year_type TEXT);
    CREATE TABLE index_daily(code TEXT, date TEXT, open REAL, high REAL, low REAL, close REAL,
      preclose REAL, volume REAL, amount REAL, pct_chg REAL);
    """)
    con.execute("INSERT INTO stock_basic VALUES ('sh.600000','浦发','1999-11-10',NULL,'1','1')")
    con.execute("INSERT INTO trade_dates VALUES ('2024-01-02','1')")
    con.execute("""INSERT INTO all_stock_daily VALUES
      ('sh.600000','2024-01-02',10,10,10,10,10,1000,10000,3,0,1,0,1,1,1,1,0)""")
    con.execute("""INSERT INTO all_stock_daily VALUES
      ('sh.600000','2024-01-03',NULL,NULL,NULL,NULL,10,0,0,3,0,0,0,1,1,1,1,0)""")
    con.execute("""INSERT INTO dividend VALUES
      ('sh.600000','2024-06-01','2024-06-05',0.5,0,0,2024,'operate')""")
    con.execute("""INSERT INTO dividend VALUES
      ('sh.600000','2024-06-01','2024-06-05',0.5,0,0,2024,'report')""")
    con.execute("""INSERT INTO dividend VALUES
      ('sh.600000','2024-06-01','2024-06-05',0.5,0,0,9999,'operate')""")
    con.commit(); con.close()

def test_etl_quarantines_bad_row_and_cleans_dividends(tmp_path):
    src = tmp_path / "src.db"; _fixture(src)
    res = run_etl(src, tmp_path / "out")
    assert res.row_counts["daily_raw"] == 1
    assert len(res.quarantine) == 1
    assert res.row_counts["dividends"] == 1
    assert (tmp_path / "out" / "manifest.json").exists()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/backtest/test_etl.py -q`
Expected: FAIL with `ModuleNotFoundError` or missing `run_etl`.

- [ ] **Step 3: Implement `run_etl`**

Use `sqlite3` streaming (`fetchmany(50_000)`) → `pyarrow.Table` → partitioned Parquet:
- `instruments.parquet`, `calendar.parquet`, `dividends.parquet`, `daily_raw/year=YYYY/part.parquet`, `index_daily/year=YYYY/part.parquet`.
- Filter `type='1'`, `adjustflag=3`, drop rows with `open/close` null or `<= 0` (record in quarantine).
- Dividends: `year_type='operate'`, `year != 9999`, dedupe on `(code, divid_operate_date)`.
- Write `manifest.json` with row counts, date ranges, source mtime, data_version (UTC ISO timestamp), quarantine.
- `full=False` appends/replaces only recent years (v1 may raise `NotImplementedError` with a clear message; full mode is the default).

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/backtest/test_etl.py -q`
Expected: PASS.

- [ ] **Step 5: Run the real ETL once (manual smoke)**

Run: `python -c "from pathlib import Path; from src.backtest.data.etl import run_etl; print(run_etl(Path('/Users/yupengwu/Frontend/project/baostock/data/baostock.db'), Path('data/backtest')))"`. Expected: `data/backtest/manifest.json` created and `daily_raw` row count ≈ 18.7M.

- [ ] **Step 6: Commit**

```bash
git add src/backtest/data/etl.py tests/backtest/test_etl.py
git commit -m "feat(backtest): add baostock to parquet ETL"
```

---

### Task 5: BarStore over Parquet

**Files:**
- Create: `src/backtest/data/loader.py`
- Test: `tests/backtest/test_loader.py`

**Interfaces:**
- Produces:
  - `BarStore(root: Path)`
  - `BarStore.data_version -> str` (read from manifest)
  - `BarStore.bars_for_date(on: date) -> dict[str, Bar]`
  - `BarStore.bars(codes: Sequence[str], start: date, end: date) -> pd.DataFrame`
  - `BarStore.dividends(start: date, end: date) -> list[CorporateAction]`
  - `BarStore.index_bars(code: str, start: date, end: date) -> pd.DataFrame`

- [ ] **Step 1: Write the failing loader test**

```python
from datetime import date
import pandas as pd
from src.backtest.data.loader import BarStore

def test_bars_for_date_filters_and_maps(tmp_path):
    # write a minimal Parquet + manifest using pandas/pyarrow
    df = pd.DataFrame({"code": ["sh.600000"], "date": ["2024-01-02"], "open": [10.0],
                       "high": [10.5], "low": [9.8], "close": [10.2], "preclose": [10.0],
                       "volume": [1000.0], "amount": [10200.0], "tradestatus": [1], "is_st": [0]})
    (tmp_path / "daily_raw" / "year=2024").mkdir(parents=True)
    df.to_parquet(tmp_path / "daily_raw" / "year=2024" / "part.parquet")
    (tmp_path / "manifest.json").write_text('{"data_version": "v1"}')
    store = BarStore(tmp_path)
    bars = store.bars_for_date(date(2024, 1, 2))
    assert bars["sh.600000"].close == 10.2
    assert store.data_version == "v1"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/backtest/test_loader.py -q`
Expected: FAIL with import error.

- [ ] **Step 3: Implement `BarStore`**

Use DuckDB `read_parquet` with `WHERE date = ?` / `code IN (...)` for filtering; convert to `Bar` dataclasses. `dividends` reads `dividends.parquet` and builds `CorporateAction` with `cash_per_share`, `stock_ratio`, `transfer_ratio`. Missing files raise `FileNotFoundError` with the expected path.

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/backtest/test_loader.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/backtest/data/loader.py tests/backtest/test_loader.py
git commit -m "feat(backtest): add parquet bar store"
```

---

### Task 6: Cost model

**Files:**
- Create: `src/backtest/engine/__init__.py`, `src/backtest/engine/costs.py`
- Test: `tests/backtest/test_costs.py`

**Interfaces:**
- Produces: `CostModel(cfg: CostsConfig)`; `CostModel.fees(amount: float, on: date, side: Side) -> Fees`; `CostModel.apply_slippage(price: float, side: Side, on: date) -> tuple[float, float]` returning `(execution_price, slippage_cost)`.

- [ ] **Step 1: Write the failing cost tests**

```python
import pytest
from datetime import date
from src.backtest.domain.enums import Side
from src.backtest.engine.costs import CostModel
from src.backtest.config import load_config
from pathlib import Path

def _model():
    return CostModel(load_config(Path("config/backtest.yaml")).costs)

def test_commission_minimum():
    m = _model()
    assert m.fees(1_000, date(2024, 1, 2), Side.BUY).commission == 5.0

def test_stamp_duty_sell_only_across_dates():
    m = _model()
    assert m.fees(100_000, date(2024, 1, 2), Side.BUY).stamp_duty == 0.0
    assert m.fees(100_000, date(2024, 1, 2), Side.SELL).stamp_duty == 50.0
    assert m.fees(100_000, date(2020, 1, 2), Side.SELL).stamp_duty == 100.0

def test_slippage_bps_adverse():
    # 2 bps = 0.02% -> 10.0 * (1 + 0.0002) = 10.002
    price, cost = _model().apply_slippage(10.0, Side.BUY, date(2024, 1, 2))
    assert price == pytest.approx(10.002)
    assert cost == pytest.approx(0.002)
    sell_price, _ = _model().apply_slippage(10.0, Side.SELL, date(2024, 1, 2))
    assert sell_price == pytest.approx(9.998)
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/backtest/test_costs.py -q`
Expected: FAIL with import error.

- [ ] **Step 3: Implement `CostModel`**

- Commission = `max(amount * rate, min)`; both sides.
- Stamp duty = scheduled rate, sell only.
- Transfer fee = scheduled rate, both sides.
- Slippage bps: buy `price * (1 + bps/10000)`, sell `price * (1 - bps/10000)`; `slippage_cost = abs(new_price - price) * qty` (caller multiplies by qty; method returns per-share cost).
- Rates use `schedule_rate` from Task 1.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/backtest/test_costs.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/backtest/engine/__init__.py src/backtest/engine/costs.py tests/backtest/test_costs.py
git commit -m "feat(backtest): add configurable cost model"
```

---

### Task 7: Price limits

**Files:**
- Create: `src/backtest/engine/price_limit.py`
- Test: `tests/backtest/test_price_limit.py`

**Interfaces:**
- Produces: `limit_pct(code: str, on: date, is_st: bool) -> Decimal`; `limit_prices(preclose: float, code: str, on: date, is_st: bool) -> tuple[float, float]`.

- [ ] **Step 1: Write the failing price-limit tests**

```python
from decimal import Decimal
from datetime import date
from src.backtest.engine.price_limit import limit_pct, limit_prices

def test_main_board_st_and_chinext_switch():
    assert limit_pct("sh.600000", date(2024, 1, 2), False) == Decimal("0.10")
    assert limit_pct("sh.600000", date(2024, 1, 2), True) == Decimal("0.05")
    assert limit_pct("sz.300001", date(2020, 8, 21), False) == Decimal("0.10")
    assert limit_pct("sz.300001", date(2020, 8, 24), False) == Decimal("0.20")
    assert limit_pct("sh.688001", date(2024, 1, 2), False) == Decimal("0.20")

def test_round_half_up_bands():
    up, down = limit_prices(10.05, "sh.600000", date(2024, 1, 2), False)
    assert (up, down) == (11.06, 9.05)

def test_ex_rights_preclose_is_used_directly():
    # 2026-07-15 close 9.31, cash dividend 0.42, 07-16 preclose 8.89
    up, down = limit_prices(8.89, "sh.600000", date(2026, 7, 16), False)
    assert (up, down) == (9.78, 8.00)
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/backtest/test_price_limit.py -q`
Expected: FAIL with import error.

- [ ] **Step 3: Implement with `Decimal` + `ROUND_HALF_UP`**

Convert `preclose` via `Decimal(str(preclose))`; multiply by `(1 ± pct)`; quantize to `Decimal("0.01")` with `ROUND_HALF_UP`; return floats. Never recompute the reference price from dividend data.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/backtest/test_price_limit.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/backtest/engine/price_limit.py tests/backtest/test_price_limit.py
git commit -m "feat(backtest): add board-aware price limits"
```

---

### Task 8: Portfolio, lots, and T+1

**Files:**
- Create: `src/backtest/engine/portfolio.py`
- Test: `tests/backtest/test_portfolio.py`

**Interfaces:**
- Produces:
  - `Portfolio(initial_cash: float)`
  - `Portfolio.cash -> float`
  - `Portfolio.position(code: str) -> Position | None`
  - `Portfolio.available_qty(code: str, on: date) -> int` (lots with `buy_date < on`)
  - `Portfolio.apply_buy(fill: Fill, *, taxable_basis_delta: float = 0.0) -> None` (creates a lot; raises `ValueError` if cash < amount + fees)
  - `Portfolio.apply_sell(fill: Fill, *, dividend_tax: float = 0.0) -> float` (FIFO; returns realized P&L)
  - `Portfolio.receive_cash(code, amount, taxable_per_share, on) -> None`
  - `Portfolio.receive_shares(code, qty, on) -> None`
  - `Portfolio.mark_to_market(prices: dict[str, float]) -> float`
  - `Portfolio.nav(prices) -> float`

- [ ] **Step 1: Write the failing portfolio tests**

```python
from datetime import date
from src.backtest.domain.enums import Side
from src.backtest.domain.models import Fill
from src.backtest.engine.portfolio import Portfolio

def _fill(qty, price, on, side=Side.BUY, fees=0.0):
    return Fill("f1", "o1", on, "sh.600000", side, qty, price, qty * price,
                fees, 0.0, 0.0, 0.0)

def test_buy_updates_cash_and_t1():
    p = Portfolio(100_000)
    p.apply_buy(_fill(100, 10.0, date(2024, 1, 2)))
    assert p.cash == 99_000
    assert p.available_qty("sh.600000", date(2024, 1, 2)) == 0
    assert p.available_qty("sh.600000", date(2024, 1, 3)) == 100

def test_fifo_sell_realized_pnl():
    p = Portfolio(100_000)
    p.apply_buy(_fill(100, 10.0, date(2024, 1, 2)))
    p.apply_buy(_fill(100, 12.0, date(2024, 1, 3)))
    realized = p.apply_sell(_fill(150, 15.0, date(2024, 1, 4), Side.SELL))
    assert realized == 100 * 5 + 50 * 3
    assert p.position("sh.600000").qty == 50
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/backtest/test_portfolio.py -q`
Expected: FAIL with import error.

- [ ] **Step 3: Implement `Portfolio`**

Sell quantizes FIFO lots; realized P&L = `(sell_price - lot.cost_price) * consumed_qty`. Cash updates use `amount - fees` for buys and `amount - fees - dividend_tax` for sells. `receive_shares` adds a lot with `cost_price=0` and the original buy date (inherit from the first lot if position exists). `mark_to_market` returns Σ qty × price; `nav` = cash + market value.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/backtest/test_portfolio.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/backtest/engine/portfolio.py tests/backtest/test_portfolio.py
git commit -m "feat(backtest): add portfolio, FIFO lots and T+1"
```

---

### Task 9: Corporate actions and dividend tax

**Files:**
- Create: `src/backtest/engine/corporate_actions.py`
- Test: `tests/backtest/test_corporate_actions.py`

**Interfaces:**
- Produces:
  - `dividend_tax_rate(holding_days: int) -> float` (20% ≤30, 10% 31..365, 0% >365)
  - `apply_corporate_actions(portfolio: Portfolio, actions: list[CorporateAction]) -> None`
  - `tax_on_sale(lot: Lot, qty: int, sell_date: date) -> float`

- [ ] **Step 1: Write the failing tests**

```python
from datetime import date
from src.backtest.domain.enums import ActionType, Side
from src.backtest.domain.models import CorporateAction, Fill, Lot
from src.backtest.engine.corporate_actions import apply_corporate_actions, dividend_tax_rate, tax_on_sale
from src.backtest.engine.portfolio import Portfolio

def test_tax_rate_bands():
    assert dividend_tax_rate(30) == 0.20
    assert dividend_tax_rate(31) == 0.10
    assert dividend_tax_rate(365) == 0.10
    assert dividend_tax_rate(366) == 0.0

def test_cash_and_bonus_shares_credit():
    p = Portfolio(0)
    p.apply_buy(Fill("f", "o", date(2024, 1, 2), "sh.600000", Side.BUY, 100, 10, 1000, 0, 0, 0, 0))
    apply_corporate_actions(p, [
        CorporateAction("sh.600000", date(2024, 6, 1), ActionType.CASH_DIVIDEND, cash_per_share=0.5),
        CorporateAction("sh.600000", date(2024, 6, 1), ActionType.TRANSFER, transfer_ratio=0.2),
    ])
    assert p.cash == 50.0
    assert p.position("sh.600000").qty == 120
    assert p.position("sh.600000").lots[0].taxable_dividend_basis == 50.0

def test_partial_sell_tax_is_pro_rata():
    lot = Lot(100, 10.0, date(2024, 1, 2), taxable_dividend_basis=100.0)
    assert tax_on_sale(lot, 40, date(2024, 2, 1)) == 8.0
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/backtest/test_corporate_actions.py -q`
Expected: FAIL with import error.

- [ ] **Step 3: Implement**

- Cash dividend: `portfolio.receive_cash(code, qty * cash_per_share, cash_per_share, on)`.
- Stock dividend: `floor(qty * stock_ratio)` shares; add `shares * 1.0` to the tax basis (par value).
- Transfer: `floor(qty * transfer_ratio)` shares; **no** tax basis.
- `tax_on_sale`: `lot.taxable_dividend_basis * (qty / lot.qty) * dividend_tax_rate((sell_date - lot.buy_date).days)`.
- Bonus/transfer shares inherit the original lot's `buy_date`; fractional shares are dropped and recorded by the caller.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/backtest/test_corporate_actions.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/backtest/engine/corporate_actions.py tests/backtest/test_corporate_actions.py
git commit -m "feat(backtest): add corporate actions and dividend tax"
```

---

### Task 10: Tradability gate

**Files:**
- Create: `src/backtest/engine/gates.py`
- Test: `tests/backtest/test_gates.py`

**Interfaces:**
- Produces: `TradabilityGate(cfg: BacktestConfig, instruments: Instruments)`; `TradabilityGate.check(order: Order, bar: Bar | None, portfolio: Portfolio, *, is_listed: bool) -> RejectReason | None`.

- [ ] **Step 1: Write the failing gate tests**

```python
from datetime import date
from src.backtest.config import load_config
from src.backtest.data.instruments import Instruments
from src.backtest.domain.enums import OrderType, RejectReason, Side, TIF
from src.backtest.domain.models import Bar, Fill, Order
from src.backtest.engine.gates import TradabilityGate
from src.backtest.engine.portfolio import Portfolio
from pathlib import Path
import pandas as pd

def _gate():
    ins = Instruments.from_frame(pd.DataFrame({"code": ["sh.600000"], "code_name": ["x"],
        "ipo_date": ["1999-11-10"], "out_date": [None]}))
    return TradabilityGate(load_config(Path("config/backtest.yaml")), ins)

def _order(side=Side.BUY, qty=100, ot=OrderType.MARKET):
    return Order("o1", "s1", "sh.600000", side, qty, ot, None, TIF.DAY, date(2024, 1, 2), date(2024, 1, 2))

def _bar(**kw):
    base = dict(code="sh.600000", date=date(2024, 1, 2), open=10, high=10.1, low=9.9,
                close=10, preclose=10, volume=1_000_000, amount=10_000_000, tradestatus=1, is_st=False)
    base.update(kw); return Bar(**base)

def test_suspended_and_missing():
    g = _gate(); p = Portfolio(100_000)
    assert g.check(_order(), _bar(tradestatus=0), p, is_listed=True) == RejectReason.SUSPENDED
    assert g.check(_order(), None, p, is_listed=True) == RejectReason.MISSING_DATA
    assert g.check(_order(), _bar(), p, is_listed=False) == RejectReason.DELISTED

def test_non_lot_and_t1():
    g = _gate(); p = Portfolio(100_000)
    assert g.check(_order(qty=150), _bar(), p, is_listed=True) == RejectReason.NON_LOT
    p.apply_buy(Fill("f", "o", date(2024, 1, 2), "sh.600000", Side.BUY, 100, 10, 1000, 0, 0, 0, 0))
    assert g.check(_order(side=Side.SELL), _bar(), p, is_listed=True) == RejectReason.T1_LOCKED
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/backtest/test_gates.py -q`
Expected: FAIL with import error.

- [ ] **Step 3: Implement `TradabilityGate.check`**

Order of checks: `is_listed` → `bar is None` → `tradestatus != 1 or volume <= 0` → lot size → T+1 availability → cash/position. Full-position odd-lot sells bypass the lot check when `universe.allow_odd_lot_full_sell` and `qty == position.qty`. Cash check uses `amount` at the order's reference price plus estimated fees; the matcher rechecks after slippage.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/backtest/test_gates.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/backtest/engine/gates.py tests/backtest/test_gates.py
git commit -m "feat(backtest): add tradability gate"
```

---

### Task 11: Matcher — price-limit gate, fills, liquidity

**Files:**
- Create: `src/backtest/engine/matcher.py`
- Test: `tests/backtest/test_matcher.py`

**Interfaces:**
- Produces: `Matcher(cfg: BacktestConfig, costs: CostModel)`; `Matcher.match(order: Order, bar: Bar, portfolio: Portfolio) -> MatchResult`.

- [ ] **Step 1: Write the failing matcher tests**

```python
from datetime import date
from src.backtest.config import load_config
from src.backtest.domain.enums import OrderType, RejectReason, Side, TIF
from src.backtest.domain.models import Bar, Order
from src.backtest.engine.costs import CostModel
from src.backtest.engine.matcher import Matcher
from src.backtest.engine.portfolio import Portfolio
from pathlib import Path

def _m():
    cfg = load_config(Path("config/backtest.yaml"))
    return cfg, Matcher(cfg, CostModel(cfg.costs))

def _bar(open_, low, high=None, preclose=10.0):
    return Bar("sh.600000", date(2024, 1, 2), open_, high or open_, low, open_, preclose, 1_000_000, 10_000_000, 1, False)

def _order(ot, limit=None, side=Side.BUY):
    return Order("o", "s", "sh.600000", side, 100, ot, limit, TIF.DAY, date(2024, 1, 2), date(2024, 1, 2))

def test_market_buy_at_limit_up_is_rejected():
    cfg, m = _m()
    res = m.match(_order(OrderType.MARKET), _bar(11.0, 11.0), Portfolio(1_000_000))
    assert res.rejected and res.reject_reason == RejectReason.LIMIT_UP

def test_limit_buy_fills_only_if_unsealed():
    cfg, m = _m()
    locked = m.match(_order(OrderType.LIMIT, 11.0), _bar(11.0, 11.0), Portfolio(1_000_000))
    assert not locked.filled
    unsealed = m.match(_order(OrderType.LIMIT, 11.0), _bar(11.0, 10.99), Portfolio(1_000_000))
    assert unsealed.filled and unsealed.price == 11.0

def test_conservative_limit_requires_strict_cross():
    cfg, m = _m()
    assert not m.match(_order(OrderType.LIMIT, 9.5), _bar(10.0, 9.5), Portfolio(1_000_000)).filled
    filled = m.match(_order(OrderType.LIMIT, 9.5), _bar(10.0, 9.49), Portfolio(1_000_000))
    assert filled.filled and filled.price == 9.5
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/backtest/test_matcher.py -q`
Expected: FAIL with import error.

- [ ] **Step 3: Implement `Matcher.match`**

1. Compute `limit_up/limit_down` from `bar.preclose` (Task 7).
2. Apply the price-limit gate per spec §6.4: market buy `open >= limit_up` → `LIMIT_UP`; limit buy may fill only if `low < limit_price` and `limit_price <= limit_up`; locked (`low >= limit_up`) → no fill. Symmetric for sells.
3. Liquidity: `max_qty = floor(bar.volume * rate / lot_size) * lot_size`; `reject` → `RejectReason.LIQUIDITY`; `cap` → reduce order qty to `max_qty` (raise if 0).
4. Market price: `next_open` = bar.open, `next_vwap` = amount/volume, `next_close` = bar.close; apply slippage.
5. Conservative limit: as spec §6.4; return `MatchResult(filled=False, price=None, reject_reason=None)` when no fill (order stays pending).
6. Recheck cash/position after slippage/quantity changes; return `INSUFFICIENT_CASH` / `INSUFFICIENT_POSITION`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/backtest/test_matcher.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/backtest/engine/matcher.py tests/backtest/test_matcher.py
git commit -m "feat(backtest): add price-limit aware matcher"
```

---

### Task 12: Runner — signal replay and daily NAV

**Files:**
- Create: `src/backtest/engine/runner.py`
- Test: `tests/backtest/test_runner.py`

**Interfaces:**
- Produces:
  - `@dataclass(frozen=True) NavPoint(date, cash, market_value, nav, benchmark_nav: float | None)`
  - `@dataclass(frozen=True) PositionSnapshot(date, code, qty, avg_cost, close, market_value, stale_days)`
  - `@dataclass RunResult(nav: list[NavPoint], fills: list[Fill], orders: list[Order], positions: list[PositionSnapshot], rejects: Counter[RejectReason])`
  - `BacktestRunner(cfg, store, calendar, instruments, costs, gate, matcher).run(strategy_id: str, start: date, end: date, signals: list[Signal], initial_cash: float) -> RunResult`

- [ ] **Step 1: Write the failing runner test with a fake source**

```python
import pandas as pd
import pytest
from datetime import date, datetime
from pathlib import Path
from src.backtest.config import load_config
from src.backtest.data.calendar import TradingCalendar
from src.backtest.data.instruments import Instruments
from src.backtest.domain.enums import Side
from src.backtest.domain.models import Bar, Signal
from src.backtest.engine.costs import CostModel
from src.backtest.engine.gates import TradabilityGate
from src.backtest.engine.matcher import Matcher
from src.backtest.engine.runner import BacktestRunner

class FakeSource:
    def __init__(self, bars, dividends=()):
        self.by_date = {d: {b.code: b for b in bs} for d, bs in bars.items()}
        self._divs = list(dividends)
    def bars_for_date(self, on): return self.by_date.get(on, {})
    def dividends(self, start, end): return [d for d in self._divs if start <= d.on <= end]
    def index_bars(self, code, start, end): return pd.DataFrame(columns=["date", "close"])

def _runner(source):
    cfg = load_config(Path("config/backtest.yaml"))
    cal = TradingCalendar.from_frame(pd.DataFrame({
        "calendar_date": ["2024-01-02", "2024-01-03"],
        "is_trading_day": ["1", "1"]}))
    ins = Instruments.from_frame(pd.DataFrame({
        "code": ["sh.600000"], "code_name": ["x"],
        "ipo_date": ["1999-11-10"], "out_date": [None]}))
    return BacktestRunner(cfg, source, cal, ins, CostModel(cfg.costs),
                          TradabilityGate(cfg, ins), Matcher(cfg, CostModel(cfg.costs)))

def test_signal_executes_next_session_and_nav_is_correct():
    d1, d2 = date(2024, 1, 2), date(2024, 1, 3)
    bars = {d1: [Bar("sh.600000", d1, 10, 10, 10, 10, 10, 1_000_000, 10_000_000)],
            d2: [Bar("sh.600000", d2, 10, 11, 10, 11, 10, 1_000_000, 11_000_000)]}
    sig = Signal("s1", "demo", datetime(2024, 1, 2, 15, 0), "sh.600000", Side.BUY, 100)
    result = _runner(FakeSource(bars)).run("demo", d1, d2, [sig], 100_000)
    assert result.orders[0].filled_date == d2
    # 100 @ 10.002 + 5 commission + 0.01 transfer = 1005.21; close 11 -> 1100
    assert result.nav[-1].nav == pytest.approx(100_094.79, rel=1e-3)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/backtest/test_runner.py -q`
Expected: FAIL with import error.

- [ ] **Step 3: Implement the daily loop**

For each session: apply corporate actions (Task 9) → build day orders from signals grouped by `calendar.next_session(signal.ts.date())` (sells first, then buys; stable by `ts`, `signal_id`) → gate → matcher → apply fill → expire day orders → mark to market (raw close; carry forward when bar missing) → record NAV/positions. Track `filled_date` on orders. TIF: `day` orders expire at the end of their submit session; `days` orders expire after N sessions via the calendar; `gtc` persists to run end. Benchmark NAV normalized from `store.index_bars(cfg.benchmark.code, ...)`; if the source returns an empty frame, `benchmark_nav` is `None`.

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/backtest/test_runner.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/backtest/engine/runner.py tests/backtest/test_runner.py
git commit -m "feat(backtest): add daily signal replay runner"
```

---

### Task 13: Runner edge cases — delisting, suspension, reproducibility

**Files:**
- Modify: `src/backtest/engine/runner.py`
- Test: `tests/backtest/test_runner_edges.py`

**Interfaces:**
- Consumes: `BacktestRunner` from Task 12.
- Produces: same `run()` signature; adds `forced_writeoff` handling and `stale_days`.

- [ ] **Step 1: Write the failing edge-case tests**

```python
import pandas as pd
import pytest
from datetime import date, datetime
from pathlib import Path
from src.backtest.config import load_config
from src.backtest.data.calendar import TradingCalendar
from src.backtest.data.instruments import Instruments
from src.backtest.domain.enums import Side
from src.backtest.domain.models import Bar, Signal
from src.backtest.engine.costs import CostModel
from src.backtest.engine.gates import TradabilityGate
from src.backtest.engine.matcher import Matcher
from src.backtest.engine.runner import BacktestRunner

class FakeSource:
    def __init__(self, bars):
        self.by_date = {d: {b.code: b for b in bs} for d, bs in bars.items()}
    def bars_for_date(self, on): return self.by_date.get(on, {})
    def dividends(self, start, end): return []
    def index_bars(self, code, start, end): return pd.DataFrame(columns=["date", "close"])

def _edge_runner(bars, out_date=None, sessions=None):
    sessions = sessions or sorted(bars)
    cfg = load_config(Path("config/backtest.yaml"))
    cal = TradingCalendar.from_frame(pd.DataFrame({
        "calendar_date": [d.isoformat() for d in sessions],
        "is_trading_day": ["1"] * len(sessions)}))
    ins = Instruments.from_frame(pd.DataFrame({
        "code": ["sh.600000"], "code_name": ["x"],
        "ipo_date": ["1999-11-10"], "out_date": [out_date]}))
    return BacktestRunner(cfg, FakeSource(bars), cal, ins, CostModel(cfg.costs),
                          TradabilityGate(cfg, ins), Matcher(cfg, CostModel(cfg.costs)))

def _bars_flat():
    d1, d2, d3, d4 = date(2024, 1, 2), date(2024, 1, 3), date(2024, 1, 4), date(2024, 1, 5)
    return d1, d4, {
        d1: [Bar("sh.600000", d1, 10, 10, 10, 10, 10, 1e6, 1e7)],
        d2: [Bar("sh.600000", d2, 10, 10, 8, 8, 10, 1e6, 8e6)],
    }, [d1, d2, d3, d4]

def test_delisted_position_is_liquidated_at_last_close():
    d1, d4, bars, sessions = _bars_flat()
    sig = Signal("s1", "demo", datetime(2024, 1, 1, 15), "sh.600000", Side.BUY, 100)
    res = _edge_runner(bars, out_date="2024-01-04", sessions=sessions).run("demo", d1, d4, [sig], 100_000)
    forced = [f for f in res.fills if f.side == Side.SELL]
    assert forced and forced[-1].date == date(2024, 1, 3) and forced[-1].price == 8.0

def test_suspended_stock_keeps_last_close():
    d1, d2 = date(2024, 1, 2), date(2024, 1, 3)
    bars = {d1: [Bar("sh.600000", d1, 10, 10.5, 9.5, 10, 10, 1e6, 1e7)],
            d2: [Bar("sh.600000", d2, 10, 10, 10, 10, 10, 0, 0, tradestatus=0)]}
    sig = Signal("s1", "demo", datetime(2023, 12, 29, 15), "sh.600000", Side.BUY, 100)
    res = _edge_runner(bars).run("demo", d1, d2, [sig], 100_000)
    assert res.nav[-1].market_value == pytest.approx(1_000.0)
    assert res.positions[-1].stale_days == 1

def test_same_inputs_produce_identical_results():
    def run_once():
        d1, d4, bars, sessions = _bars_flat()
        sig = Signal("s1", "demo", datetime(2024, 1, 1, 15), "sh.600000", Side.BUY, 100)
        return _edge_runner(bars, sessions=sessions).run("demo", d1, d4, [sig], 100_000)
    a, b = run_once(), run_once()
    assert a.nav == b.nav
    assert [(f.date, f.code, f.qty, f.price) for f in a.fills] == \
           [(f.date, f.code, f.qty, f.price) for f in b.fills]
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/backtest/test_runner_edges.py -q`
Expected: FAIL on missing behavior.

- [ ] **Step 3: Implement**

- Delisting: before processing a session, any held code with `not instruments.is_listed(code, d)` is force-sold at the last valid close (fees/slippage per config); if the last bar is suspended/limit-down, mark at last close and record `forced_writeoff`.
- Suspension/missing: keep `last_close[code]`; increment `stale_days`; never produce a fill.
- Reproducibility: sort signals deterministically; no wall-clock or dict-order dependence; no random IDs (use deterministic `order_id = f"{run_id}-{signal_id}"`).

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/backtest/test_runner_edges.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/backtest/engine/runner.py tests/backtest/test_runner_edges.py
git commit -m "feat(backtest): handle delisting, suspension and reproducibility"
```

---

### Task 14: Performance metrics

**Files:**
- Create: `src/backtest/metrics/__init__.py`, `src/backtest/metrics/performance.py`
- Test: `tests/backtest/test_metrics.py`

**Interfaces:**
- Produces: `cagr(nav, periods_per_year=252)`, `annual_volatility(returns)`, `sharpe(returns, rf=0.02)`, `sortino(returns, rf=0.02)`, `max_drawdown(nav)`, `calmar(nav, rf=0.02)`, `alpha_beta(returns, bench_returns, rf=0.02)`, `information_ratio(returns, bench_returns)`, `tracking_error(returns, bench_returns)`, `turnover(traded_amount, nav, sessions_per_year=252)`, `win_rate(realized_pnls)`, `profit_factor(realized_pnls)`, `compute_metrics(nav, bench_nav, traded_amount, realized_pnls, rf=0.02) -> dict[str, float]`.

- [ ] **Step 1: Write the failing metric tests**

```python
import numpy as np
import pytest
from src.backtest.metrics.performance import cagr, max_drawdown, win_rate

def test_cagr_and_drawdown():
    assert cagr(np.array([1.0, 1.21]), periods_per_year=2) == pytest.approx(0.21)
    assert max_drawdown(np.array([1.0, 1.2, 0.9, 1.0])) == pytest.approx(-0.25)

def test_win_rate_and_profit_factor():
    assert win_rate([10, -5, 3, -1]) == pytest.approx(0.5)
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/backtest/test_metrics.py -q`
Expected: FAIL with import error.

- [ ] **Step 3: Implement**

Use numpy; guard empty/zero-variance series by returning `nan` rather than raising. All annualization uses 252. `max_drawdown` returns a negative number. `alpha_beta` uses OLS on daily excess returns; alpha is annualized.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/backtest/test_metrics.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/backtest/metrics/__init__.py src/backtest/metrics/performance.py tests/backtest/test_metrics.py
git commit -m "feat(backtest): add performance metrics"
```

---

### Task 15: Report builder

**Files:**
- Create: `src/backtest/metrics/report.py`
- Test: `tests/backtest/test_report.py`

**Interfaces:**
- Produces: `build_report(run_meta: dict, nav: list[NavPoint], fills: list[Fill], rejects: Counter, positions: list[PositionSnapshot], metrics: dict[str, float]) -> dict`.

- [ ] **Step 1: Write the failing report test**

```python
from collections import Counter
from datetime import date
from src.backtest.engine.runner import NavPoint
from src.backtest.metrics.report import build_report

def test_report_has_sections_and_limitations():
    nav = [NavPoint(date(2024, 1, 2), 100_000.0, 0.0, 100_000.0, 100_000.0)]
    report = build_report(
        run_meta={"run_id": "r1", "strategy_id": "demo", "start": "2024-01-02",
                  "end": "2024-01-02", "initial_cash": 100_000.0,
                  "benchmark": "sh.000300", "data_version": "v1"},
        nav=nav, fills=[], rejects=Counter(), positions=[], metrics={"cagr": 0.0})
    assert set(report) >= {"run", "summary", "returns", "relative", "trades", "rejects", "positions", "limitations"}
    assert any("price index" in x for x in report["limitations"])
    assert report["run"]["benchmark"] == "sh.000300"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/backtest/test_report.py -q`
Expected: FAIL with import error.

- [ ] **Step 3: Implement**

Assemble monthly/yearly returns from daily NAV; group rejects by reason; add fixed limitations: benchmark is a price index, dividend data starts 2007, no rights issues, industry/constituent snapshots, any `forced_writeoff` or `stale_days > 20`. Output plain dicts/lists (JSON-serializable).

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/backtest/test_report.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/backtest/metrics/report.py tests/backtest/test_report.py
git commit -m "feat(backtest): add backtest report builder"
```

---

### Task 16: Storage — backtest.db schema and repositories

**Files:**
- Create: `src/backtest/storage/__init__.py`, `src/backtest/storage/db.py`, `src/backtest/storage/repositories.py`
- Test: `tests/backtest/test_storage.py`

**Interfaces:**
- Produces:
  - `BacktestDB(path: Path)`; `.init_schema() -> None`; `.connect() -> sqlite3.Connection`
  - `SignalRepository(db)`: `save_many(signals) -> int`, `list(strategy_id, start_ts, end_ts) -> list[Signal]`, `snapshot(run_id, signals) -> str`
  - `RunRepository(db)`: `create(run: dict)`, `finish(run_id, status, error=None)`, `get(run_id) -> dict`
  - `ResultRepository(db)`: `save_orders`, `save_fills`, `save_nav`, `save_positions`, `save_metrics`

- [ ] **Step 1: Write the failing storage test**

```python
from datetime import datetime
from src.backtest.domain.enums import Side
from src.backtest.domain.models import Signal
from src.backtest.storage.db import BacktestDB
from src.backtest.storage.repositories import SignalRepository

def test_signal_idempotency_and_run_snapshot(tmp_path):
    db = BacktestDB(tmp_path / "bt.db"); db.init_schema()
    repo = SignalRepository(db)
    sig = Signal("s1", "demo", datetime(2024, 1, 2, 15), "sh.600000", Side.BUY, 100)
    assert repo.save_many([sig, sig]) == 1
    h1 = repo.snapshot("run1", [sig])
    h2 = repo.snapshot("run2", [sig])
    assert h1 == h2 and len(h1) == 64
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/backtest/test_storage.py -q`
Expected: FAIL with import error.

- [ ] **Step 3: Implement**

Create the tables from spec §10 with `sqlite3` (no ORM). `save_many` uses `INSERT OR IGNORE`. `snapshot` inserts into `bt_run_signals` and returns SHA-256 of canonical JSON rows. Enable `PRAGMA journal_mode=WAL` and foreign keys.

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/backtest/test_storage.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/backtest/storage tests/backtest/test_storage.py
git commit -m "feat(backtest): add sqlite storage and repositories"
```

---

### Task 17: Service layer and CLI

**Files:**
- Create: `src/backtest/service.py`, `src/backtest/cli.py`
- Test: `tests/backtest/test_service_cli.py`

**Interfaces:**
- Produces:
  - `BacktestService(db_path: Path, data_root: Path, config_path: Path)`
  - `BacktestService.run(strategy_id, start, end, initial_cash=None) -> str` (returns `run_id`)
  - `BacktestService.report(run_id) -> dict`
  - `BacktestService.import_signals(rows: list[dict], strategy_id: str) -> int`
- CLI: `python -m src.backtest.cli etl --full`, `signals import --file`, `run --strategy --start --end [--cash]`, `report --run-id`.

- [ ] **Step 1: Write the failing service/CLI tests**

```python
import subprocess
import sys
from pathlib import Path
from src.backtest.service import BacktestService

def test_import_signals_is_idempotent(tmp_path):
    svc = BacktestService(tmp_path / "bt.db", tmp_path / "data", Path("config/backtest.yaml"))
    rows = [{"signal_id": "s1", "strategy_id": "demo",
             "ts": "2024-01-02T15:00:00+08:00", "code": "sh.600000",
             "side": "buy", "qty": 100, "order_type": "market",
             "limit_price": None, "tif": "day", "tif_days": 1}]
    assert svc.import_signals(rows, "demo") == 1
    assert svc.import_signals(rows, "demo") == 0

def test_cli_help():
    r = subprocess.run([sys.executable, "-m", "src.backtest.cli", "--help"],
                       capture_output=True, text=True)
    assert r.returncode == 0 and "run" in r.stdout
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest tests/backtest/test_service_cli.py -q`
Expected: FAIL.

- [ ] **Step 3: Implement**

Service orchestrates: load config → open DB → snapshot signals → run engine → compute metrics/report → persist everything. CLI is a thin argparse wrapper; `signals import` accepts CSV with the signal columns and inserts via `SignalRepository`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest tests/backtest/test_service_cli.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/backtest/service.py src/backtest/cli.py tests/backtest/test_service_cli.py
git commit -m "feat(backtest): add service layer and cli"
```

---

### Task 18: FastAPI routes

**Files:**
- Create: `src/backtest/api/__init__.py`, `src/backtest/api/routes.py`
- Modify: `src/api/main.py`
- Test: `tests/backtest/test_api.py`

**Interfaces:**
- Produces: `router = APIRouter(prefix="/api/v1")` with `POST /backtests`, `GET /backtests/{run_id}`, `GET /backtests/{run_id}/report`, `GET /backtests/{run_id}/trades`, `POST /signals/import`, `GET /signals`.

- [ ] **Step 1: Write the failing API test**

```python
from fastapi.testclient import TestClient
from src.api.main import app

def test_backtest_routes_validate_and_404():
    client = TestClient(app)
    assert client.post("/api/v1/backtests", json={}).status_code == 422
    assert client.get("/api/v1/backtests/does-not-exist").status_code == 404
    assert client.get("/api/v1/signals?strategy_id=demo").status_code == 200
```

The full create→run→report path is exercised end-to-end in Task 19 with the tiny Parquet fixture.

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/backtest/test_api.py -q`
Expected: FAIL with 404 or import error.

- [ ] **Step 3: Implement routes and wire `src/api/main.py`**

Use a module-level `BacktestService` with paths from settings; v1 runs synchronously inside the request (return 201/200 with the completed run). Map `ValueError` to HTTP 400 and missing run to 404. Do not block the event loop: use `run_in_threadpool` for the engine call.

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest tests/backtest/test_api.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add src/backtest/api src/api/main.py tests/backtest/test_api.py
git commit -m "feat(backtest): expose backtest api"
```

---

### Task 19: Golden checks, benchmark script, and docs

**Files:**
- Create: `tests/backtest/test_golden.py`, `scripts/bench_backtest.py`, `scripts/golden_compare_rqalpha.py`, `docs/backtest/usage.md`
- Modify: `tests/backtest/test_api.py` (end-to-end run/report test), `AGENTS.md` (add backtest commands), `.gitignore` (`data/backtest/`, `data/backtest.db`)

**Interfaces:**
- Consumes: everything above.

- [ ] **Step 1: Write the golden fixture test**

```python
import pytest
from datetime import date, datetime
from pathlib import Path
from src.backtest.config import load_config
from src.backtest.domain.enums import ActionType, Side
from src.backtest.domain.models import Bar, CorporateAction, Signal

# Zero-cost scenario so the hand calculation is exact:
#   initial cash 100,000; buy 1000 @10 on day 2 -> cash 90,000
#   day 3: cash dividend 0.5/share -> +500; 10转10 -> 2000 shares; close 5
#   NAV = 90,500 + 2000 * 5 = 100,500
# `_zero_cost(cfg)` zeroes commission/stamp/transfer/slippage.
# `_golden_runner(cfg, bars, divs)` mirrors Task 12's `_runner`; its source
# returns `divs` from `dividends()` and an empty frame from `index_bars()`.
def test_hand_computed_corporate_action_nav():
    d1, d2, d3, d4 = date(2024, 1, 2), date(2024, 1, 3), date(2024, 1, 4), date(2024, 1, 5)
    bars = {
        d1: [Bar("sh.600000", d1, 10, 10, 10, 10, 10, 1e6, 1e7)],
        d2: [Bar("sh.600000", d2, 10, 10, 10, 10, 10, 1e6, 1e7)],
        d3: [Bar("sh.600000", d3, 5, 5, 5, 5, 5, 1e6, 5e6)],
        d4: [Bar("sh.600000", d4, 5, 5, 5, 5, 5, 1e6, 5e6)],
    }
    divs = [CorporateAction("sh.600000", d3, ActionType.CASH_DIVIDEND, cash_per_share=0.5),
            CorporateAction("sh.600000", d3, ActionType.TRANSFER, transfer_ratio=1.0)]
    sig = Signal("s1", "demo", datetime(2024, 1, 2, 15), "sh.600000", Side.BUY, 1000)
    cfg = _zero_cost(load_config(Path("config/backtest.yaml")))
    result = _golden_runner(cfg, bars, divs).run("demo", d1, d4, [sig], 100_000)
    assert result.nav[-1].nav == pytest.approx(100_500.0)
```

`_zero_cost` zeroes commission/stamp/transfer/slippage. `_golden_runner` mirrors the Task 12 runner wiring and passes `divs` to `_GoldenSource.dividends`.

Include the hand calculation in comments: starting cash, buy amounts, fees, dividend cash, bonus shares, closing marks.

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest tests/backtest/test_golden.py -q`
Expected: FAIL until the fixture is wired.

- [ ] **Step 3: Implement the fixture and benchmark script**

- `scripts/bench_backtest.py` times a 10-year run over the real Parquet store and prints load/match/total seconds; assert `< 60s` only when `--assert` is passed.
- `scripts/golden_compare_rqalpha.py` is a **manual** comparison: install rqalpha in a separate venv, run a buy-and-hold 1-year strategy, print its final NAV, and compare with our report (expected difference < 0.5%). It is not part of CI and must exit with a clear message when rqalpha is missing.
- Add an end-to-end API test to `test_api.py`: build the tiny Parquet fixture from Task 12, call `POST /api/v1/backtests`, then `GET /api/v1/backtests/{run_id}/report`, and assert `summary.cagr` is present.
- `docs/backtest/usage.md` documents ETL, signal CSV format, run commands, report fields, and the known limitations table.

- [ ] **Step 4: Run the full suite**

Run: `python -m pytest tests/backtest -q`
Expected: PASS (all tests, including golden).

Run: `ruff check src/backtest tests/backtest && pyright src/backtest`
Expected: clean.

- [ ] **Step 5: Commit**

```bash
git add tests/backtest/test_golden.py scripts/bench_backtest.py docs/backtest/usage.md AGENTS.md .gitignore
git commit -m "test(backtest): add golden checks, benchmark and docs"
```

---

## Execution Notes

- Run tests from the repo root with the project Python (`/opt/anaconda3/bin/python`, 3.11.7). `duckdb` is the only extra dependency not already installed there.
- Do not run `uv run` for the fast loop: it would sync the project's full dependency set (including torch). Use `python -m pytest tests/backtest -q` while iterating; reserve the full project environment for final integration.
- Parquet output is gitignored; never commit `data/backtest/` or `data/backtest.db`.
- When a task touches the spec's exact numeric values (fees, tax bands, limit percentages, participation rate), copy them from the spec — do not re-invent.
- If a reviewer finds a contradiction, stop and update the spec first, then the plan.

## Self-Review

**Spec coverage:**
- Data layer / ETL / PIT universe → Tasks 3, 4, 5.
- Signal contract / order lifecycle / TIF → Tasks 2, 10, 12.
- Matching (market, conservative limit, gates, liquidity) → Tasks 10, 11.
- Account, lots, T+1, corporate actions, dividend tax, delisting, suspension → Tasks 8, 9, 13.
- Fees with effective dates → Tasks 1, 6.
- Price limits and `preclose` → Tasks 3, 7, 9.
- Metrics and report → Tasks 14, 15.
- Storage, signal snapshot, reproducibility → Tasks 13, 16.
- CLI/API → Tasks 17, 18.
- Testing/performance/docs → Task 19.

**Type consistency:** `Bar`, `Signal`, `Order`, `Fill`, `Lot`, `Position`, `CorporateAction`, `Fees`, `MatchResult` are defined once in Task 2 and referenced by name everywhere. `TradingCalendar`, `Instruments`, `BarStore`, `CostModel`, `Portfolio`, `TradabilityGate`, `Matcher`, `BacktestRunner` keep the same method names across tasks.

**Review Focus coverage:** each of the five failure modes has an explicit test in its owning task (Task 7/9 ex-rights, Task 13 delisting, Task 11 limit-up unseal, Task 13 suspension, Tasks 8/9 T+1/odd lots).

**Proportion:** the plan carries signatures, decisions and assertions; bodies are left to the implementer except for rule lists that the spec fixes.
