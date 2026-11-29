# darwin-calendar 开发指南

[English](https://github.com/darwinalpha/darwin-calendar/blob/main/docs/development-guide.md)

## 1. 范围

`darwin-calendar` 从 `darwin-fetch/src/darwin_fetch/utils/dates.py`（819 行）中提取交易日历与日期辅助函数。提取是刻意的，不是整体复制：原文件混合了三种应分属不同层的职责。

| 类别 | 函数 | 是否纳入本库 |
| --- | --- | --- |
| 交易日查询 | `is_trading_day`、`previous_sessions`、`sessions_in_range`、`next_session`、`get_last_trading_day` | 是，改名为 `trading_day(s)` |
| 纯日期辅助 | `normalize_date`、`compact_date`、`parse_flexible_date`、`date_to_millis_*`、`chunk_*_range` | 是 |
| CLI 参数辅助 | `normalize_dates_in_params`、`compact_dates_in_params`、`ensure_year_month_in_params`、`validate_date_params_mutually_exclusive` | 否 —— 依赖 CLI action 对象（`from_source`、`ActionError`），属于使用方应用 |

---

## 2. 关键决策

### 2.1 不分发静态 CSV

旧代码分发 `stock_calendar.csv`（13163 行）以补充 2006 年前的交易日。关键点：`get_calendar("XSHG")` 默认起始日是 `2006-11-29`，会静默丢弃这段历史。显式传入 `start="1990-12-19"` 可将 XSHG（以及 XHKG/XNYS/XKRX）扩展到旧 CSV 的全部区间；XTKS 是唯一例外，最早为 `1997-01-01`。因此本库在 `get_calendar` 中按日历设置 `CALENDAR_START`，不再分发 CSV。分发 CSV 会与库数据重复并形成第二个事实来源。

### 2.2 `sessions` 改名为 `trading_days`

`exchange_calendars` 使用「session」作为领域术语。本库公开 API 使用「trading day(s)」，与 Darwin 数据工具的术语一致：

| 旧名 | 本库 |
| --- | --- |
| `previous_sessions` | `previous_trading_days` |
| `sessions_in_range` | `trading_days_in_range` |
| `next_session` | `next_trading_day` |

`get_calendar` 返回的 `ExchangeCalendar` 对象仍保留其原生 `sessions` 属性。这是刻意的边界：包装层 API 已规范化，被委托的对象不做改写。

### 2.3 `cutoff_hours` 是参数而非常量

`get_last_trading_day` 编码了数据就绪策略：只有收盘后 N 小时才认为当日数据可用。旧版默认 3.0。该值属于领域策略而非日历数据，因此作为带默认值的显式参数。同时 `now` 可注入，使边界测试无需模拟系统时钟即可确定。

### 2.4 交易所映射面向业务

`SSE` 与 `SZSE` 都映射到 `XSHG`；`NASDAQ`、`NYSE`、`AMEX` 映射到 `XNYS`。沿用旧版映射，使调用方无需了解日历库的命名。每个业务标签有独立缓存条目，底层日历对象仍被复用，且不会混淆标签。

### 2.5 保留旧版返回结构

`previous_trading_days`、`trading_days_in_range`、`next_trading_day` 返回紧凑 `YYYYMMDD` 字符串，`trading_days_in_range` 按最近在前排序，与旧函数一致。`chunk_months_range` 保留四元组 `(start, end, start_ms, end_ms)` 契约（tickflow 适配器使用）。这样后续迁移 `darwin-fetch` 时可直接替换导入而无需改写调用点。

---

## 3. 行为说明

- `previous_trading_days` 使用 `sessions` 的左插入点，对交易日与非交易日都能精确表达「严格早于」。不使用 `date_to_session(direction="previous")`，因为参考日为交易日时它会返回当天。
- `trading_days_in_range` 在调用 `sessions_in_range` 前钳制到 `[first_session, last_session]`，因为底层方法对 `sessions` 做索引，未来日期会导致异常。
- `next_trading_day` 使用右插入点，确保参考日即使是交易日也会被跳过。
- `get_last_trading_day` 将无时区的 `now` 解释为 UTC+8，与旧实现在生产主机上的时区一致。
- 毫秒边界使用 UTC+8。完整一天跨越 86,399,999 毫秒（00:00:00.000 至 23:59:59.999，含端点）。
- `chunk_months_range` 复刻旧版月份运算：从参考日推进 N 个月再减一天；12 个月时按自然年对齐。

---

## 4. 测试

- `tests/unit` 使用确定性的 `FakeCalendar` 测试 `core.py` 行为，无需安装日历数据。
- `tests/integration` 使用 wheel 中随包分发的真实 `exchange_calendars` 数据，离线运行，无需联网。
- `tests/contract` 校验导出 API、docstring，以及全部源文件与 Markdown 文件的 UTF-8/LF 编码。

运行：

```bash
uv venv --python 3.12
uv pip install -e ".[test]"
uv run pytest
```
