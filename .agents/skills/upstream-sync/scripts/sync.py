"""Archive complete workplace date groups. Python 3.11+, standard library only."""
import argparse
from collections import Counter
from datetime import date, datetime, timedelta, timezone
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[4]
TYPES = ('新功能', '优化', '修复', '安全')
HEADER = '| 编号 | 类型 | 标题 | 完整说明 |\n| --- | --- | --- | --- |\n'
SOURCE = 'https://kuaigeyun.com/system/dashboard/workplace'


def validate_days(days):
    if not days or len(set(days)) != len(days):
        raise ValueError('日期为空或重复')
    for day in days:
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', day):
            raise ValueError('请使用 YYYY-MM-DD')
        date.fromisoformat(day)


def parse(group):
    if not isinstance(group, str) or not group:
        raise ValueError('需要日期组字符串')
    day, *lines = group.splitlines()
    validate_days([day])
    if not lines or len(lines) % 3:
        raise ValueError(f'{day} 条目不完整')
    items = []
    seen = set()
    for i in range(0, len(lines), 3):
        kind, title, detail = lines[i:i+3]
        if (kind not in TYPES or not title.strip() or not detail.strip()
                or title in seen or detail.endswith(('…', '...'))
                or title != title.strip() or detail != detail.strip()):
            raise ValueError(f'{day} 第 {i//3+1} 条分类、标题或说明异常，请核对原文')
        seen.add(title)
        items.append(tuple(x.replace('|', r'\|') for x in (kind, title, detail)))
    return day, items


def render(day, items, previous):
    counts = Counter(row[0] for row in items)
    stats = '、'.join(f'{t} {counts[t]}' for t in TYPES if counts[t])
    summary = f'共 {len(items)} 条（{stats}），按网页原始顺序编号。'
    today = datetime.now(timezone(timedelta(hours=8))).date()
    stamp = f'- **采集日期**：{today}（北京时间）'
    total = f'- **条目统计**：{summary}'
    d = date.fromisoformat(day)
    prefix = f'# {d.month} 月 {d.day} 日上游发布需求'
    head = f"""{prefix}

## 来源与统计

- **来源**：[快格云工作台右下角「更新日志 → 全部」]({SOURCE})
- **发布日期**：{day}
{stamp}
{total}
- **说明**：仅记录上游发布内容，尚未核查本地源码覆盖情况。

## 发布条目清单

"""
    ids = {}
    suffix = ''
    last = 0
    if previous is not None:
        if previous.count(HEADER) != 1 or f'- **发布日期**：{day}\n' not in previous:
            raise ValueError(f'{day} 旧文档格式不同，已保护原文件')
        head, table = previous.split(HEADER)
        for label, replacement in [('采集日期', stamp), ('条目统计', total)]:
            head, n = re.subn(rf'(?m)^- \*\*{label}\*\*：.*$', replacement, head)
            if n != 1:
                raise ValueError(f'{day} 旧文档缺少唯一的{label}')
        rows, sep, rest = table.partition('\n\n')
        suffix = ('\n' + rest) if sep else ''
        if suffix.strip() and not suffix.lstrip().startswith('## '):
            raise ValueError(f'{day} 表格边界不明确')
        for line in rows.splitlines():
            match = re.fullmatch(rf'\| {day[-2:]}-(\d+) \| (.+) \|', line)
            if not match or match[2] in ids or match[1] in ids.values():
                raise ValueError(f'{day} 原编号或表格异常')
            ids[match[2]] = match[1]
            last = max(last, int(match[1]))
    bodies = [' | '.join(row) for row in items]
    if ids.keys() - set(bodies):
        raise ValueError(f'{day} 原条目缺失或正文变化，需核对后再更新')
    rows = []
    for body in bodies:
        if body not in ids:
            last += 1
            ids[body] = f'{last:02}'
        rows.append(f'| {day[-2:]}-{ids[body]} | {body} |\n')
    return head + HEADER + ''.join(rows) + suffix, summary


def archive(folder, days, groups, dry_run=False):
    validate_days(days)
    if not isinstance(groups, list) or len(groups) != len(days):
        raise ValueError('日期组数量与请求不符')
    data = dict(map(parse, groups))
    if set(data) != set(days):
        raise ValueError('日期组重复或缺失')
    number = max((int(m[1]) for p in folder.glob('*.md')
                  if (m := re.match(r'(\d+)\.', p.name))), default=0)
    plans = []
    for day in sorted(days):
        matches = list(folder.glob(f'*.upstream-release-{day}*.md'))
        if matches:
            path = matches[0]
            if (len(matches) != 1 or path.is_symlink()
                    or not re.fullmatch(rf'\d+\.upstream-release-{day}\.md', path.name)):
                raise ValueError(f'{day} 已有对照文档或同日多文件，请人工核对')
            previous = path.read_text(encoding='utf8')
        else:
            number += 1
            path = folder / f'{number:02}.upstream-release-{day}.md'
            previous = None
        content, summary = render(day, data[day], previous)
        plans.append((path, previous, content, summary))

    for path, previous, content, summary in plans:
        if not dry_run and previous != content:
            tmp = ROOT / '.tmp'
            tmp.mkdir(exist_ok=True)
            with tempfile.TemporaryDirectory(dir=tmp) as work:
                staged = Path(work) / path.name
                staged.write_text(content, encoding='utf8', newline='\n')
                if previous is None:
                    path.hardlink_to(staged)
                else:
                    if path.read_text(encoding='utf8') != previous:
                        raise ValueError('文件已被其他任务更改，请重新核对')
                    staged.replace(path)
        print('预检' if dry_run else '归档', path.name, summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('days', nargs='+')
    parser.add_argument('--input', help='UTF-8 日期组 JSON 文件，- 表示标准输入')
    parser.add_argument('--node', default='node', help='独立采集使用的 Node 可执行文件')
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    validate_days(args.days)
    if args.input:
        raw = sys.stdin.buffer.read() if args.input == '-' else Path(args.input).read_bytes()
    else:
        try:
            raw = subprocess.check_output([args.node, str(Path(__file__).with_name('read-log.cjs')), *args.days])
        except FileNotFoundError:
            raise SystemExit('未找到 Node，请用 --node 指定 Node 18+ 或通过 --input 导入浏览器数据')
        except subprocess.CalledProcessError:
            raise SystemExit('采集失败，未写入文档')
    archive(ROOT / 'docs/02.requirements', args.days, json.loads(raw.decode('utf-8-sig')), args.dry_run)


if __name__ == '__main__':
    try:
        main()
    except ValueError as error:
        raise SystemExit(str(error))
    except OSError:
        raise SystemExit('文件读写失败，请检查路径、权限及文件是否被占用')
