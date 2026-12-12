# A 股信号驱动回测引擎 — 设计文档

- 日期：2026-12-12
- 状态：待评审
- 范围：后端回测体系（前端后续单独讨论）

---

## 1. 背景与目标

### 1.1 现状

现有项目 `stock_limit_analysis_system` 是一个 FastAPI + SQLAlchemy 的涨跌停/资金流分析系统，数据库为 MySQL，没有回测能力。

行情数据在另一个项目 `baostock` 的 SQLite 库中（`data/baostock.db`，约 13GB）：

| 数据 | 覆盖 | 说明 |
|---|---|---|
| 日线（不复权/前复权/后复权） | 1990-12-19 ~ 2026-12-11 | 5568 只 A 股，含 344 只已退市股票 |
| 分红送转 | 2007 年起 | 1630 只股票有记录，含派息/送股/转增/除权日 |
| 交易日历 | 1990 ~ 2026-12-31 | 8797 个交易日 |
| 指数日线 | 2006 年起 | 8 个价格指数（沪深300、中证500、上证综指、深证成指、中小板指、创业板指等） |
| 财务报表 | 利润表 22.7 万行；预告 12 万行；快报 3 万行 | 资产负债/现金流/杜邦为空 |
| 分钟线 | 无 | 5/15/30/60 分钟表均为 0 行 |
| 行业分类 | 单快照（2026-12-07） | 无历史行业归属 |
| 指数成分 | 单快照（300/500/50） | 无历史成分变动 |

### 1.2 要做什么

把回测做成一套**信号驱动的 A 股回测引擎**：

- 策略或外部系统产出历史信号（方向 + 股数），写入 SQLite；
- 引擎按 A 股真实规则撮合、维护资金与持仓、处理分红送转；
- 输出可复现的净值曲线、交易明细和专业风险指标；
- 结果用于指导真实交易，而不是只做曲线拟合。

### 1.3 成功标准

1. 同一份信号、同一份数据、同一份配置，重复回测结果完全一致。
2. 资金账和真实账户对得上：分红、送转、税费、停牌、涨跌停、T+1 都正确。
3. 能通过人工构造的小样本 golden test，关键规则可逐笔核对。
4. 10 年 × 5000 只股票的日频回测在普通开发机上 1 分钟内完成。
5. 回测报告能明确指出：成交假设、被拒订单、数据缺口和局限。

### 1.4 非目标（v1 不做）

- 前端界面（后续单独讨论）
- 系统内策略编写（保留扩展点，v1 只回放外部信号）
- 分钟级/日内/高频回测（核心按 Bar 抽象设计，后续接入）
- 实盘下单、券商接口
- 做空、融资融券、期权、期货
- 北交所（本地库无 `bj.` 数据）
- 配股（本地库无配股数据）
- 多策略共享资金、组合优化、机器学习因子挖掘

### 1.5 反目标（做了就算失败）

- 用复权价直接当成交价，导致资金账失真
- 用信号当根 K 线的收盘价成交（未来函数）
- 忽略停牌、涨跌停、T+1，回测收益虚高
- 忽略分红，长期收益被系统性低估
- 同一配置跑两次结果不同

---

## 2. 数据现实与约束

### 2.1 关键事实

- `all_stock_daily` 只有 `type=1` 的 A 股（5568 只），与 `stock_basic` 中 `type=1` 的数量完全一致。
- 已退市股票有完整历史：抽查 5 只退市股，最后一根 K 线均为 `out_date` 前一个交易日。
- `is_st`、`tradestatus`、`preclose`、`pct_chg` 均可用；停牌日有记录（`volume=0`，约 57.8 万行）。
- 坏数据：3 行 `open/close` 为空（`sz.000022 2018-12-26`、`sz.000043 2019-12-16`、`sz.300114 2025-02-17`），ETL 时剔除并记录。
- `dividend` 存在 `year=9999` 的脏数据；同一除权日有 `report`/`operate` 两套记录，需按 `year_type='operate'` 过滤并去重。
- 过户费/印花税历史费率有变化，必须支持按生效日期切换。
- 无北交所、无配股、无分钟线、无全收益指数、行业/成分只有快照。

### 2.2 对设计的直接影响

- 股票池必须按 `ipo_date/out_date` 做 point-in-time 过滤，不能只用今天的股票列表。
- 成交与估值使用**不复权价**；复权价只用于信号研究。
- 分红送转必须显式建模，否则除权日净值会凭空下跌。
- 基准只能用价格指数，报告需标注“价格指数基准，未含分红”。
- 行业中性、指数成分策略在 v1 只能做近似，报告需标注前视风险。

---

## 3. 方案选择

### 3.1 候选

| 方案 | 优点 | 代价 | 结论 |
|---|---|---|---|
| **A. 自研事件驱动 + Parquet/DuckDB** | 完全贴合“信号=订单”；A 股规则、分红税、保守撮合完全可控；后续接分钟线只换 Bar 源；依赖轻 | 订单/账户/指标要自己写，需要严格测试 | **选用** |
| B. rqalpha 二次开发 | A 股规则成熟，RiceQuant 同源 | 入口是策略不是外部订单；13GB 数据要转 bundle；定制撮合/费率可能要改源码 | 不选 |
| C. qlib | 因子研究、PIT 数据、组合优化强 | 数据格式重；订单级撮合弱；外部信号回放别扭 | 不选 |
| vectorbt | 参数扫描极快 | 向量化假设，A 股规则要自己补 | 后期可作为参数扫描加速器，不做核心 |

### 3.2 选择理由

核心价值是“可信的 A 股撮合与资金账”，而不是“现成的策略框架”。信号来自外部、以订单形式表达，框架的策略 API 反而会成为阻力。自研核心小、边界清晰，后续接分钟线不需要重写。

### 3.3 对照验证

用 rqalpha 或 JoinQuant 的手工算例做 golden test，重点核对：涨跌停、T+1、分红送转、费用、停牌。不是逐行对齐，而是关键规则一致。

---

## 4. 总体架构

```
外部系统 / 脚本
      │  写入 backtest_signals (SQLite)
      ▼
┌─────────────────────────────────────────────┐
│ 回测引擎 (Python)                            │
│                                             │
│  DataLoader ──> Clock ──> Matcher ──> Portfolio
│  (Parquet/DuckDB)   │        │            │
│                     │        ├─ CostModel  │
│                     │        ├─ PriceLimit │
│                     │        └─ T+1 / Lot  │
│                     │                     ▼
│                     └──> CorporateActions ──> NAV / Metrics
│                                             │
│  Storage (backtest.db) <────────────────────┘
└─────────────────────────────────────────────┘
      │
      ▼
CLI / FastAPI 报告
```

模块划分：

```
src/backtest/
  config.py              # Pydantic 配置模型 + YAML 加载
  data/
    etl.py               # baostock SQLite -> Parquet
    loader.py            # DuckDB/Parquet 查询
    calendar.py          # 交易日历
    instruments.py       # 股票池、板块、PIT 过滤
  domain/
    models.py            # Bar / Order / Fill / Lot / Position / Account
    enums.py             # Side / OrderType / TIF / RejectReason
  engine/
    clock.py             # 日频时钟；预留分钟
    matcher.py           # 撮合规则
    costs.py             # 佣金/印花税/过户费/滑点
    price_limit.py       # 涨跌停计算与校验
    corporate_actions.py # 分红送转、红利税
    portfolio.py         # 现金、持仓、成本、NAV
    runner.py            # 主循环
  metrics/
    performance.py       # 指标计算
    report.py            # JSON 报告
  storage/
    db.py                # backtest.db 连接与建表
    repositories.py      # 读写封装
  api/
    routes.py            # FastAPI 路由
  cli.py                 # 命令行入口
```

---

## 5. 数据层

### 5.1 ETL 目标

把 `baostock.db` 一次性转成列式 Parquet，回测只读 Parquet，不再直接查 13GB SQLite。

```
data/backtest/
  manifest.json                       # 数据版本、源库 mtime、行数、日期范围
  instruments.parquet                 # code/name/ipo_date/out_date/type/status/board
  calendar.parquet                    # date/is_trading_day
  daily_raw/year=YYYY/part.parquet    # adjustflag=3（不复权），引擎使用
  daily_adj/year=YYYY/part.parquet    # adjustflag=1/2（研究用，可选）
  dividends.parquet                   # 清洗后的分红送转
  index_daily/year=YYYY/part.parquet  # 基准指数
```

### 5.2 清洗规则

- 剔除 `open/close <= 0` 或为 NULL 的行，写入 `manifest.quarantine`。
- `dividend` 只保留 `year_type='operate'`，按 `(code, divid_operate_date)` 去重，剔除 `year=9999`。
- 股票池只保留 `stock_basic.type='1'`；板块按代码前缀：
  - 主板：`sh.60*`、`sz.00*`
  - 创业板：`sz.30*`
  - 科创板：`sh.688*`
- 指数只保留 `index_daily` 中实际存在的 8 个代码，基准默认 `sh.000300`。

### 5.3 数据版本

`manifest.json` 记录：

```json
{
  "data_version": "2026-12-12T10:30:00+08:00",
  "source": "/Users/.../baostock/data/baostock.db",
  "source_mtime": "...",
  "row_counts": {"daily_raw": 18777465, "dividends": 50853},
  "date_range": {"daily_raw": ["1990-12-19", "2026-12-11"]},
  "quarantine": [...]
}
```

每次 run 把 `data_version` 写进 `bt_runs`，保证可复现。

### 5.4 增量更新

- `etl --full`：全量重建。
- `etl --update`：按日期追加最近 N 天，重写受影响的年份分区。
- v1 默认 `--full`，文档写明每日更新流程。

### 5.5 PIT 股票池

某日 `d` 可交易的股票满足：

1. `ipo_date <= d`
2. `out_date IS NULL OR d < out_date`
3. 当日有日线记录
4. `tradestatus = 1` 且 `volume > 0`（停牌不可成交）

`is_st` 取当日值，用于涨跌停幅度和 ST 过滤（是否排除 ST 由配置决定，默认**不排除**，但涨跌停按 5% 处理）。

---

## 6. 信号与订单契约

### 6.1 信号表（backtest.db）

```sql
CREATE TABLE backtest_signals (
  signal_id   TEXT PRIMARY KEY,
  strategy_id TEXT NOT NULL,
  ts          TEXT NOT NULL,              -- ISO8601 带时区，如 2026-12-11T15:00:00+08:00
  code        TEXT NOT NULL,              -- sh.600000
  side        TEXT NOT NULL CHECK (side IN ('buy','sell')),
  qty         INTEGER NOT NULL CHECK (qty > 0),
  order_type  TEXT NOT NULL DEFAULT 'market' CHECK (order_type IN ('market','limit')),
  limit_price REAL,
  tif         TEXT NOT NULL DEFAULT 'day' CHECK (tif IN ('day','gtc','days')),
  tif_days    INTEGER DEFAULT 1,
  note        TEXT,
  created_at  TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_signals_strategy_ts ON backtest_signals(strategy_id, ts);
```

规则：

- `signal_id` 全局唯一，重复导入忽略（幂等）。
- `qty` 为股数，不是手数。
- `order_type='limit'` 时 `limit_price` 必填且 > 0。
- `tif='days'` 时用 `tif_days`，从生效日起算。

### 6.2 时间语义

- 日频：信号生效日 = `ts` 所在日期之后的**第一个交易日**。
- 例：`2026-12-11T15:00+08:00` 的信号在 `2026-12-14`（下一交易日）撮合。
- 若 `ts` 正好是交易日 09:30 前，也统一按“下一交易日”处理，v1 不支持当日盘中生效。
- 分钟频扩展时：信号生效 = 下一根分钟 bar，语义保持一致。

### 6.3 订单生命周期

```
pending → active → filled
                 → partially_filled（v1 不做）
                 → rejected（终态）
                 → expired（tif 到期）
```

拒单原因（枚举）：

- `suspended`：停牌/无成交
- `limit_up`：开盘一字涨停，买不进
- `limit_down`：开盘一字跌停，卖不出
- `insufficient_cash`：现金不足
- `insufficient_position`：可卖持仓不足
- `t1_locked`：T+1 锁定
- `non_lot`：非 100 股整数倍
- `invalid_price`：限价非法
- `missing_data`：当日无行情
- `delisted`：已退市
- `liquidity`：超过单日成交量占比上限

### 6.4 撮合规则（日频）

**统一前置闸门（所有订单类型，按顺序）**

1. 无 bar / 停牌 / 退市 → 拒单（`missing_data` / `suspended` / `delisted`）。
2. 买入：`open >= limit_up` 时，市价单直接拒单；限价单转入“盘中开板”判断（见下）。
3. 卖出：`open <= limit_down` 时，市价单直接拒单；限价单转入“盘中开板”判断。
4. 流动性上限：`qty > floor(bar.volume × max_participation_rate / lot_size) × lot_size` 时，按配置拒单或裁剪（`liquidity`）。
5. T+1 可卖数量、整手、现金/持仓校验。

**市价单**

- 默认成交价 = 下一根 bar 的 `open`；可配置为 `vwap`（`amount/volume`）或 `close`。
- 滑点：`slippage.mode=bps` 时买价 × (1 + bps/10000)，卖价 × (1 - bps/10000)；`ticks` 模式按 0.01 元跳动。
- 开盘一字涨停（买）/跌停（卖）→ 拒单；可配置 `retry_next_day`。

**限价单（保守）**

开盘未触发涨跌停闸门时：

- 买单：若 `open <= limit_price`，按 `open` 成交；否则若 `low < limit_price`，按 `limit_price` 成交；否则不成交。
- 卖单：若 `open >= limit_price`，按 `open` 成交；否则若 `high > limit_price`，按 `limit_price` 成交；否则不成交。
- `low == limit_price` / `high == limit_price` 不算穿过（保守）。

开盘一字涨停（买）/跌停（卖）时：

- 只在盘中开板时成交：买 `low < limit_price` 且 `limit_price <= limit_up` → 按 `limit_price` 成交；卖 `high > limit_price` 且 `limit_price >= limit_down` → 按 `limit_price` 成交。
- 全天封死（买 `low >= limit_up` / 卖 `high <= limit_down`）→ 不成交。
- `limit_price > limit_up`（买）或 `< limit_down`（卖）→ 拒单 `invalid_price`（可配置改为裁剪到涨跌停价）。

其他：

- 未成交按 `tif` 保留或过期；每日重新校验涨跌停、停牌、T+1、流动性。
- v1 不做部分成交，按全成/不成；流动性裁剪是下单前调整数量，不算部分成交。

**处理顺序**

- 同一交易日：先卖后买（可配置），同方向按 `ts`、`signal_id` 排序。
- 先卖后买可以减少“现金不足”的误拒。

**整手与资金**

- 买入数量必须是 100 股整数倍；`reject_non_lot=true` 时拒单，否则向下取整。
- 现金不足默认拒单；可配置 `clip_to_cash=true` 按可买数量向下取整。
- 卖出不能超过可用持仓；不做裸卖空。

---

## 7. 账户与公司行为

### 7.1 账户模型

- 单账户、单币种（CNY）、long-only。
- 初始现金默认 1,000,000 元，可配置。
- 持仓按 **lot** 管理：每笔买入生成一个 lot（数量、成本价、买入日、已收分红）。
- 卖出按 FIFO 消耗 lot，用于计算已实现盈亏和红利税。

### 7.2 公司行为

在除权日开盘前，按上一交易日收盘持仓处理：

- **现金分红**：`cash += qty × cash_ps`（税前），并把该笔分红挂到对应 lot 上，卖出时按持有期补扣税。
- **送股**：`shares += floor(qty × stocks_ps)`；按面值 1 元/股计入该 lot 的红利税基（卖出时按持有期扣），新增股份继承原 lot 的买入日。
- **转增**：`shares += floor(qty × reserve_ps)`；资本公积转增不计红利税，新增股份继承原 lot 的买入日。
- **零股**：不足 1 股的部分舍去并记录；因送转产生的零股允许**一次性全部卖出**（不受 100 股整手限制）。
- **到账与可卖日**：优先用 `divid_stock_market_date`（红股上市日），缺失时用 `divid_operate_date`；送转股份不是买入，不受 T+1 锁定。
- **配股**：v1 不支持，数据也缺失；报告中提示该局限。
- **除权日不改价格**：不复权价自然回落，账户通过现金和股数变化保持净值连续。
- **除权日遇停牌/非交易日**：顺延到该股票下一个有 bar 的交易日开盘前处理。

### 7.3 红利税（专业口径）

- 持股 ≤ 1 个月：20%
- 1 个月 < 持股 ≤ 1 年：10%
- > 1 年：0%
- 默认在**卖出时**按 lot 的实际持有期补扣（更接近券商实务）；可配置 `at_ex_date` 在除权日按当时持有期计提。
- 税基 = 现金分红（税前）+ 送股面值（转增不计）。
- 公式：`tax = Σ lot.taxable_dividend_basis × rate(sell_date - lot.buy_date)`
- **未卖出的 lot 不计提**：NAV 为税前口径；报告额外给出 memo 指标 `unrealized_dividend_tax_liability`。
- **部分卖出**：按卖出数量比例分摊税基，剩余 lot 保留买入日和剩余税基；不做“首次卖出一次性扣完”。

### 7.4 退市处理

- 配置 `delisting.policy`，默认 `liquidate_last_close`。
- 默认：在 `out_date` 前最后一个有 bar 的交易日，按当日 `close` 强制卖出全部剩余股份，正常计费并加滑点。
- 若最后一日停牌、跌停封死或无有效价格：按最后有效 `close` 估值并标记 `forced_writeoff`，在报告中列为限制；可选 `write_off_zero` 做压力测试。
- `freeze` 仅用于研究对比，不作为默认。
- 退市不产生“未来函数”：只使用 `out_date` 之前的数据。

### 7.5 停牌、缺失数据与估值

- `tradestatus=0` 或 `volume=0`：当日不可交易，估值沿用**最后一个有效收盘价**。
- bar 缺失/被 ETL 隔离：同样沿用最后有效收盘价，并记录 `stale_days`；超过 `max_stale_days_warn`（默认 20）在报告中告警。
- 停牌期间不做涨跌停撮合，也不产生成交。
- 若从未有过有效收盘价（极端情况）：按成本估值并标记，不静默归零。

### 7.6 净值

```
NAV_t = cash_t + Σ (qty_i × close_raw_i,t)
```

- 无外部申购赎回，v1 不需要时间加权/资金加权调整。
- 基准净值按同一初始资金归一化。

---

## 8. 费用与规则配置

配置文件 `config/backtest.yaml`，全部可改：

```yaml
account:
  initial_cash: 1000000
  base_currency: CNY

execution:
  market_order_price: next_open     # next_open | next_vwap | next_close
  limit_fill: conservative          # conservative | optimistic
  partial_fill: false
  sell_before_buy: true
  lot_size: 100
  reject_non_lot: true
  clip_to_cash: false
  retry_limit_up: false
  tif_default: day

liquidity:
  enabled: true
  max_participation_rate: 0.1       # 单日成交量占比上限
  action: reject                    # reject | cap

costs:
  commission:
    rate: 0.00025
    min: 5.0
  stamp_duty:
    side: sell
    schedule:
      - effective_from: "2023-08-28"
        rate: 0.0005
      - effective_from: "2008-09-19"
        rate: 0.001
      - effective_from: "1990-12-19"
        rate: 0.003
  transfer_fee:
    side: both
    schedule:
      - effective_from: "2022-04-29"
        rate: 0.00001
      - effective_from: "2015-08-01"
        rate: 0.00002
      - effective_from: "1990-12-19"
        rate: 0.0
  slippage:
    mode: bps                       # bps | ticks
    value: 2

corporate_actions:
  dividend_tax_mode: at_sell        # at_sell | at_ex_date
  reinvest_dividends: false

delisting:
  policy: liquidate_last_close      # liquidate_last_close | write_off_zero | freeze
  apply_costs: true

valuation:
  carry_forward: true               # 停牌/缺数据沿用最后有效收盘价
  max_stale_days_warn: 20

universe:
  include_st: true
  exclude_delisted: false           # 回测中必须包含当时未退市的股票
  min_listing_days: 0
  allow_odd_lot_full_sell: true     # 送转零股可一次性全部卖出

benchmark:
  code: sh.000300
  risk_free_rate: 0.02
```

涨跌停规则按板块 + ST + 日期生效：

| 板块 | 代码前缀 | 正常 | ST | 生效说明 |
|---|---|---|---|---|
| 主板 | sh.60 / sz.00 | 10% | 5% | — |
| 创业板 | sz.30 | 20% | 20% | 2020-08-24 起 20%；之前 10% |
| 科创板 | sh.688 | 20% | 20% | 2019-07-22 起 |
| 北交所 | bj. | 30% | 30% | 无数据，v1 不覆盖 |

涨跌停价计算：

```
limit_up   = ROUND_HALF_UP(preclose × (1 + pct), 2)
limit_down = ROUND_HALF_UP(preclose × (1 - pct), 2)
```

**`preclose` 的口径已用真实数据验证**：除权日的 `preclose` 就是交易所除权参考价，不是上一日原始收盘价。

- `sh.600000`：2026-07-15 收盘 9.31，现金分红 0.42 → 07-16 `preclose = 8.89 = 9.31 - 0.42`
- `sh.603709`：2026-07-22 收盘 12.21，现金 0.08 + 转增 0.30 → 07-23 `preclose = 9.33 ≈ (12.21 - 0.08) / 1.30`

因此涨跌停直接使用 `preclose`，**不根据分红表重算参考价**。ETL 阶段做一次 QA：用分红表重算参考价，若与 `preclose` 偏差 > 0.02 元则记录告警（不阻断回测）。

`divid_operate_date` 是除权除息日；若该日停牌或非交易日，公司行为顺延到下一个有 bar 的交易日。

新股无涨跌停期（主板/创业板/科创板规则不同）v1 用配置近似，报告中标注。

---

## 9. 指标与报告

### 9.1 指标定义

以日频净值序列 `NAV_t`，交易日数 `N`，年化因子 252：

- 累计收益：`NAV_N / NAV_0 - 1`
- 年化收益 CAGR：`(NAV_N / NAV_0)^(252/N) - 1`
- 年化波动：`std(r_t, ddof=1) × sqrt(252)`
- Sharpe：`(mean(r_t) - rf/252) / std(r_t) × sqrt(252)`
- Sortino：`(mean(r_t) - rf/252) / downside_dev × sqrt(252)`
- 最大回撤：`min(NAV_t / cummax(NAV_t) - 1)`
- Calmar：`CAGR / abs(MaxDD)`
- Beta：`cov(r_p, r_b) / var(r_b)`
- Alpha（年化）：`(mean(r_p - rf_d) - beta × mean(r_b - rf_d)) × 252`
- 信息比率：`mean(r_p - r_b) / std(r_p - r_b) × sqrt(252)`
- 跟踪误差：`std(r_p - r_b) × sqrt(252)`
- 换手率（年化，双边）：`Σ|成交额| / mean(NAV) / (N/252)`
- 胜率（按卖出交易）：FIFO 平仓后已实现盈亏 > 0 的笔数 / 总平仓笔数
- 盈亏比：总盈利 / 总亏损
- 资金利用率：`mean(持仓市值 / NAV)`

### 9.2 报告结构（JSON）

```json
{
  "run": {"run_id": "...", "strategy_id": "...", "start": "...", "end": "...",
          "initial_cash": 1000000, "data_version": "...", "config_hash": "..."},
  "summary": {"total_return": 0.0, "cagr": 0.0, "max_drawdown": 0.0, ...},
  "returns": {"daily": [...], "monthly": [...], "yearly": [...]},
  "relative": {"benchmark": "sh.000300", "excess_return": 0.0, "alpha": 0.0,
               "beta": 0.0, "information_ratio": 0.0, "tracking_error": 0.0},
  "trades": {"count": 0, "win_rate": 0.0, "profit_factor": 0.0, "turnover": 0.0},
  "rejects": {"suspended": 0, "limit_up": 0, "insufficient_cash": 0, ...},
  "positions": {"avg_count": 0, "top10_concentration": 0.0},
  "limitations": ["benchmark is price index, excludes dividends", "..."]
}
```

v1 输出 JSON + CLI 摘要表；HTML 报告后续再加。

### 9.3 基准

- 默认 `sh.000300`（沪深300价格指数）。
- 风险无风险利率默认 2%。
- 报告固定标注：`benchmark is price index (no dividends)`；避免把价格指数当成全收益指数。

---

## 10. 存储设计（backtest.db）

```sql
CREATE TABLE bt_runs (
  run_id TEXT PRIMARY KEY,
  strategy_id TEXT NOT NULL,
  start_date TEXT NOT NULL,
  end_date TEXT NOT NULL,
  initial_cash REAL NOT NULL,
  config_json TEXT NOT NULL,
  config_hash TEXT NOT NULL,
  data_version TEXT NOT NULL,
  signal_hash TEXT NOT NULL,
  status TEXT NOT NULL,              -- pending/running/done/failed
  error TEXT,
  created_at TEXT DEFAULT CURRENT_TIMESTAMP,
  finished_at TEXT
);

-- run 启动时把本次消费的信号复制成快照，保证信号表后续变化不影响复现
CREATE TABLE bt_run_signals (
  run_id TEXT NOT NULL,
  signal_id TEXT NOT NULL,
  strategy_id TEXT NOT NULL,
  ts TEXT NOT NULL,
  code TEXT NOT NULL,
  side TEXT NOT NULL,
  qty INTEGER NOT NULL,
  order_type TEXT NOT NULL,
  limit_price REAL,
  tif TEXT NOT NULL,
  tif_days INTEGER,
  PRIMARY KEY (run_id, signal_id)
);

CREATE TABLE bt_orders (
  order_id TEXT PRIMARY KEY,
  run_id TEXT NOT NULL,
  signal_id TEXT,
  code TEXT NOT NULL,
  side TEXT NOT NULL,
  qty INTEGER NOT NULL,
  order_type TEXT NOT NULL,
  limit_price REAL,
  tif TEXT NOT NULL,
  submit_date TEXT NOT NULL,
  status TEXT NOT NULL,              -- filled/rejected/expired
  reject_reason TEXT,
  filled_date TEXT,
  filled_qty INTEGER,
  filled_price REAL
);
CREATE INDEX idx_orders_run ON bt_orders(run_id, submit_date);

CREATE TABLE bt_fills (
  fill_id TEXT PRIMARY KEY,
  run_id TEXT NOT NULL,
  order_id TEXT NOT NULL,
  date TEXT NOT NULL,
  code TEXT NOT NULL,
  side TEXT NOT NULL,
  qty INTEGER NOT NULL,
  price REAL NOT NULL,
  amount REAL NOT NULL,
  commission REAL NOT NULL,
  stamp_duty REAL NOT NULL,
  transfer_fee REAL NOT NULL,
  slippage_cost REAL NOT NULL,
  realized_pnl REAL,
  dividend_tax REAL DEFAULT 0
);
CREATE INDEX idx_fills_run ON bt_fills(run_id, date);

CREATE TABLE bt_positions_daily (
  run_id TEXT NOT NULL,
  date TEXT NOT NULL,
  code TEXT NOT NULL,
  qty INTEGER NOT NULL,
  avg_cost REAL NOT NULL,
  close REAL NOT NULL,
  market_value REAL NOT NULL,
  unrealized_pnl REAL NOT NULL,
  stale_days INTEGER DEFAULT 0,      -- 停牌/缺数据沿用旧价的交易日数
  PRIMARY KEY (run_id, date, code)
);

CREATE TABLE bt_nav_daily (
  run_id TEXT NOT NULL,
  date TEXT NOT NULL,
  cash REAL NOT NULL,
  market_value REAL NOT NULL,
  nav REAL NOT NULL,
  benchmark_nav REAL,
  drawdown REAL,
  PRIMARY KEY (run_id, date)
);

CREATE TABLE bt_metrics (
  run_id TEXT NOT NULL,
  name TEXT NOT NULL,
  value REAL,
  PRIMARY KEY (run_id, name)
);

CREATE TABLE bt_corporate_actions (
  run_id TEXT NOT NULL,
  date TEXT NOT NULL,
  code TEXT NOT NULL,
  action_type TEXT NOT NULL,         -- cash_dividend/stock_dividend/transfer
  cash_amount REAL DEFAULT 0,
  shares_delta INTEGER DEFAULT 0,
  tax_liability REAL DEFAULT 0,
  PRIMARY KEY (run_id, date, code, action_type)
);
```

---

## 11. API 与 CLI

### 11.1 CLI（研究主入口）

```bash
python -m backtest.cli etl --full
python -m backtest.cli signals import --file signals.csv --strategy demo
python -m backtest.cli run --strategy demo --start 2020-01-01 --end 2025-12-31 \
  --cash 1000000 --config config/backtest.yaml
python -m backtest.cli report --run-id <id>
```

### 11.2 FastAPI（供外部系统调用）

- `POST /api/v1/backtests`：创建 run（strategy_id、日期、初始资金、配置覆盖）
- `GET /api/v1/backtests/{run_id}`：状态与摘要
- `GET /api/v1/backtests/{run_id}/report`：完整 JSON 报告
- `GET /api/v1/backtests/{run_id}/trades`：成交与拒单明细
- `POST /api/v1/signals/import`：批量导入信号
- `GET /api/v1/signals`：按 strategy/日期查询

v1 的 run 默认同步执行；后续可接 Celery 异步。

---

## 12. 扩展性

- **分钟级**：`Bar` 抽象统一为 `(code, ts, open, high, low, close, volume, amount)`；Clock 从日频换成分钟频，Matcher 不变。
- **Tick/高频**：预留 `Tick` 协议和 `OrderBook` 接口，v1 不实现；真正 HFT 需要逐笔/盘口数据，报告中明确不承诺。
- **系统内策略**：未来 `StrategyRunner` 可以在每根 bar 调用 `on_bar(ctx)`，把生成的信号写入同一张表，复用同一引擎。
- **多策略**：`strategy_id` 已隔离信号；未来可扩展为多账户/组合层。
- **实盘**：同一订单事件流可接模拟盘或券商网关，但不在 v1。

---

## 13. 测试与验收

### 13.1 单元测试

- 费用：各生效日期的佣金/印花税/过户费/滑点。
- 涨跌停：主板/创业板/科创板/ST/日期切换/四舍五入。
- 撮合：市价、限价保守/乐观、未成交、tif 过期。
- T+1：当日买入不可卖；次日可卖。
- 整手：拒单/向下取整。
- 公司行为：现金分红、送股、转增、红利税三档、FIFO。
- 净值连续性：除权日前后无异常跳变（除市场波动外）。

### 13.2 集成测试

- 构造 3~5 只股票的合成数据，手算 5 个交易日的现金/持仓/NAV，逐日比对。
- 同一输入重复跑两次，结果完全一致。
- 现金永不为负、持仓永不为负、成交数量守恒。

### 13.3 Golden test

- 用 rqalpha 或 JoinQuant 对同一简单策略（如等权买入持有）跑 1 年，核对：
  - 期末净值差异 < 0.5%（允许数据源差异）
  - 分红/送转处理一致
  - 费用量级一致

### 13.4 性能

- 10 年 × 5000 只股票日频，数据加载 < 5s，撮合 < 10s，全流程 < 60s（M 系列 Mac）。
- 1 万条订单的回测 < 30s。

---

## 14. 风险与限制

| 风险 | 影响 | 缓解 |
|---|---|---|
| 分红数据 2007 年前不全 | 早期回测低估收益 | 报告标注；2007 年前结果谨慎使用 |
| 无配股数据 | 配股除权日资金账偏差 | 报告标注；后续补数据 |
| 行业/成分只有快照 | 行业中性/成分策略前视 | v1 不做严格行业归因；报告标注 |
| 基准是价格指数 | 超额收益被高估 | 报告固定标注 |
| 涨跌停/新股规则复杂 | 边缘日撮合偏差 | 配置化 + golden test；报告标注 |
| 自研引擎 bug | 结果不可信 | 单元/集成/golden + 不变量测试 |
| 13GB SQLite 性能 | 回测慢 | Parquet/DuckDB，一次性 ETL |
| 3 条坏数据 | 个别日期缺失 | ETL 隔离并记录 |
| 退市持仓按最后收盘价处理 | 可能高估或低估终值 | 默认 `liquidate_last_close`，报告标注 `forced_writeoff`；可切换 `write_off_zero` 压力测试 |
| 流动性上限是近似 | 大单成交仍可能偏乐观 | 默认 10% 日成交量参与率，报告统计流动性拒单 |
| 未卖出分红税不计提 | NAV 为税前口径 | 报告给出 `unrealized_dividend_tax_liability` memo |

---

## 15. 实施里程碑

1. **M1 数据层**：ETL、Parquet、manifest、PIT 股票池、数据校验。
2. **M2 引擎核心**：订单、撮合、费用、T+1、整手、涨跌停、停牌。
3. **M3 公司行为**：分红送转、红利税、净值连续性。
4. **M4 存储与 CLI**：backtest.db、run、报告 JSON。
5. **M5 指标**：收益/风险/相对/交易质量指标。
6. **M6 API 与信号导入**：FastAPI 路由、CSV/SQLite 导入。
7. **M7 验证**：golden test、性能优化、文档。

---

## 16. 我的默认决定（可纠正）

1. 市价单默认 `next_open`，VWAP 可选。
2. 卖出先于买入处理。
3. 非整手默认拒单，不默认裁剪资金。
4. 分红税默认卖出时按 FIFO lot 补扣。
5. 现金分红默认不再投资（保持现金）。
6. 初始资金默认 100 万。
7. 基准默认沪深300价格指数，无风险利率 2%。
8. v1 不做参数批量优化，但 CLI 支持配置覆盖，外部脚本可循环。
9. 报告 v1 只出 JSON + CLI 摘要，HTML 后续。
10. API 与 CLI 共用同一 service 层，API 是薄封装。
11. 退市默认在最后有效收盘价强制卖出；停牌/跌停无法成交时按最后价估值并标记 `forced_writeoff`。
12. 限价单在开盘涨跌停时允许“盘中开板”成交；全天封死不成交。
13. 涨跌停直接使用 `preclose`（除权日已是参考价），不重算；ETL 做偏差 QA。
14. 未卖出 lot 不计提红利税，NAV 为税前口径，报告给 memo 指标。
15. 送股按面值计入税基，转增不计税；送转零股允许整笔卖出。
16. 每次 run 复制信号快照并记录 `signal_hash`，信号表后续变化不影响复现。
17. 流动性默认启用 10% 日成交量参与率，超限拒单。

---

## 17. 评审记录（2026-12-12）

独立 reviewer 从“拿到文档就要排计划”的视角提出 8 个问题，处理结果：

| # | 问题 | 结论 | 落点 |
|---|---|---|---|
| 1 | 退市时仍持有的仓位怎么处理 | 默认最后有效收盘价强制卖出；无法成交则按最后价估值并标记；可配置 `write_off_zero`/`freeze` | §7.4、§8 |
| 2 | 涨跌停闸门与限价成交规则冲突 | 闸门对所有订单类型生效；开盘涨跌停时，限价单只在盘中开板时成交，全天封死不成交 | §6.4 |
| 3 | 除权日 `preclose` 是不是参考价 | 已用真实数据验证：是。直接使用 `preclose`，不重算 | §8 |
| 4 | 未卖出 lot 的红利税怎么算 | 不计提，NAV 为税前；部分卖出按比例分摊税基，剩余 lot 保留买入日 | §7.3 |
| 5 | 送股/转增的税、取整、可卖日、零股 | 送股按面值计税、转增不计税；向下取整；优先按红股上市日到账；零股可整笔卖出 | §7.2 |
| 6 | 停牌/缺数据时怎么估值 | 沿用最后有效收盘价，记录 `stale_days`，超 20 日告警；停牌不撮合 | §7.5、§10 |
| 7 | 是否快照本次消费的信号 | 是。`bt_run_signals` + `signal_hash`，信号表 append-only | §10 |
| 8 | v1 是否完全不做流动性约束 | 默认启用 10% 日成交量参与率，超限拒单；可关闭并标注局限 | §6.4、§8 |
