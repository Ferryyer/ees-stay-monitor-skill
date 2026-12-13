# Check a local cutoff / 核对本地截止时间

This optional [Python helper](../scripts/check_window.py) compares clock values.
It does not start a monitor, contact the traveller service or calculate stay days.
A clock decision cannot establish travel eligibility. EES guidance is informational.
Visa and entry decisions belong to the competent authorities.

## Inputs

Use Python 3.9+ in the skill directory. Named zones require IANA time zone data.
UTC also works without a local zone database. Send **only** a clock object to
standard input. Do not pass a document number, input reference, destination,
travel dates, user identity, full saved prompt or any other field.

| Field | Meaning |
| --- | --- |
| `timezone` | The approved IANA zone such as `Europe/Paris`, or `UTC`. Avoid abbreviations. |
| `stop_local` | Local cutoff in that zone, written as `YYYY-MM-DDTHH:MM` or with seconds. Use hours 00–23. For midnight, write 00:00 with the intended date. Add `±HH:MM` to resolve a repeated time. The offset must match the local zone at that time. `Z` means zero offset. |
| `started_at` | Optional start of this attempt, written with an explicit offset or `Z`. Keep it only for this attempt. Include it when rechecking before a submission or after a handoff. |

The command reads up to 1,024 bytes of UTF-8 JSON and checks the current UTC clock.
It rejects duplicate keys, unknown fields, invalid dates and incomplete data.
No time override is available from the input. It returns only a decision and reason.

```sh
python3 -I -B scripts/check_window.py --demo
```

For an already expired synthetic example, pipe this object from a shell. Expect
exit code 1 and `deadline_reached`.

```sh
printf '%s\n' '{"timezone":"UTC","stop_local":"2000-01-01T00:00Z"}' | python3 -I -B scripts/check_window.py
```

## How to act on the result

| Exit | Window | Action |
| --- | --- | --- |
| 0 | `within_window` | The cutoff has not passed. Verify the approved scope, official page, current form dates and all other checks separately. |
| 1 | `stop` | The deadline was reached. End without opening the page or submitting again. |
| 2 | `pause` | Resolve the problem before continuing. Keep the previous official reply unchanged. |

The demonstration uses fixed examples and normally exits 0 after printing all
three. Only standard-input mode checks the live clock. If the helper or its time
zone data is unavailable, use a reliable host clock with the approved zone or
leave the check paused. Never guess an offset.

## Time zone setup

If the host lacks time zone data, activate the intended virtual environment first.
The following setup step can require a package download. The demo itself runs offline.

```sh
python3 -m pip install tzdata
python3 -I -B scripts/check_window.py --demo
```

Use the same interpreter for both commands. Isolated mode (`-I`) ignores the user
site and Python environment overrides. Omit `-S` when relying on the installed
package. If an existing system zone file is damaged, installing a package may not
replace it. Have the system time zone data checked before continuing.

The current source checks all three examples before printing them. Missing or
unreadable data gives `timezone_unavailable`. Unexpected results for these fixed
examples give `demo_rule_mismatch`. Both cases print a single pause record, send
a setup hint to standard error and exit 2. Earlier copies may print only part of
the example or report an error. Standard-input mode keeps the two-field JSON output
without a setup message. Check the spelling of the approved zone as well as the data.
Never replace a local zone with UTC to get a different decision.

## Synthetic boundaries

- During the Paris clock change on 25 October 2026, 02:30 occurs twice. At
  01:00 UTC the earlier 02:30 (+02:00) has passed. The later one (+01:00)
  is still ahead. Without a choice, `ambiguous_local_time` requires clarification.
- On 29 March 2026, 02:30 in Paris is skipped. `nonexistent_local_time` means the
  user needs to select a valid cutoff. A conflicting offset gives `offset_mismatch`.
- If a handoff crosses local midnight, `local_day_changed` calls for a fresh
  check of the calendar date and the intended question. A start time later
  than the current clock gives `clock_order`. A reached deadline takes precedence.
- Even within one local day, check the reference date on the
  [official page](https://travel-europe.europa.eu/ees/check-how-long-you-can-stay).
  The form may use a different calendar date. A user submission during a handoff
  still counts as the one submission. An unresolved challenge always pauses the check.

## 中文速查

离线工具只接收时钟信息。请勿传入证件号、受保护的输入引用、目的地、行程日期或整份任务提示。
用 `timezone` 指定确认过的时区，`stop_local` 填该时区的本地截止时间。重复时刻须选择匹配的偏移量。请写明零点对应的日期并使用 00:00，勿写 24:00。
在提交前或用户交接后复查时，用带偏移量的 `started_at` 传入本次开始时间。跨当地午夜要核实表单日期和原问题。

缺少时区数据时，请在已激活的虚拟环境中使用同一个 Python 安装 `tzdata` 并运行示例。
如系统文件损坏，请先核对系统时区数据。示例校验失败会暂停，不能据此改用 UTC。
标准输入模式下，退出码 0 仅表示还没到截止时间。退出码 1 表示应停止，退出码 2 表示暂停核对。
本工具不会产生官方答复，也不会计算停留天数。EES 信息仅供参考，签证和入境决定由主管部门作出。
