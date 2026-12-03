#!/usr/bin/env python3
"""Render a stage/task plan and its change log in the team's Excel layout."""

import argparse
import csv
import datetime as dt
import math
import sys
import unicodedata
from pathlib import Path

try:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.page import PageMargins
except ImportError:
    raise SystemExit(
        "需要 openpyxl 才能生成 xlsx。使用已有含 openpyxl 的运行环境；"
        "当前客户端不能运行 Python 时，直接输出 Markdown 或 CSV 计划表。"
    )

HEADERS = ["阶段", "任务名称", "工时（天）", "工时（小时）", "负责人", "开始时间", "完成时间", "备注"]
CHANGE_HEADERS = [
    "序号", "类型（需求、算法...）", "变更内容", "变更原因", "涉及端（平台/PC/APP）",
    "变更记录人/决策人", "是否变更", "风险评估（高、中、低）", "日期",
]
STAGES = {"立项阶段", "开发阶段"}
LATER_STAGES = {"测试阶段", "预发布阶段", "部署阶段", "发布阶段"}
HOURS_PER_DAY = 8
WIDTHS = [15, 58, 14, 14, 24, 16, 16, 28, 14]
PLACEHOLDERS = {"待定", "待估", ""}
PLAN_HEADER_ROW = 6
PLAN_DATA_ROW = PLAN_HEADER_ROW + 1


def norm_header(value):
    return (
        str(value or "").replace("\ufeff", "").replace("（", "(")
        .replace("）", ")").replace(" ", "").strip()
    )


def parse_args():
    parser = argparse.ArgumentParser(description="按阶段任务模板导出项目计划及变更记录（1 天 = 8 小时）")
    parser.add_argument("--input", required=True, help="新 8 列计划 CSV 路径")
    parser.add_argument("--changes", help="可选的 9 列项目开发内容变更记录 CSV")
    parser.add_argument("--output", required=True, help="输出 xlsx 路径")
    parser.add_argument("--title", default="项目计划", help="标题文字")
    parser.add_argument("--sheet", default="项目计划", help="工作表名称")
    parser.add_argument("--include-later-stages", action="store_true", help="仅用户明确扩大范围时允许后续阶段")
    parser.add_argument("--force", action="store_true", help="允许覆盖已存在的输出文件")
    return parser.parse_args()


def read_csv(path, headers):
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream)
            records = []
            for row in reader:
                if any(cell.strip() for cell in row):
                    records.append((reader.line_num, [cell.strip() for cell in row]))
    except (OSError, UnicodeError, csv.Error) as exc:
        raise SystemExit(f"读不到有效 CSV：{path}（{exc}）")
    if not records:
        raise SystemExit(f"输入 CSV 为空：{path}")
    if [norm_header(cell) for cell in records[0][1]] != [norm_header(cell) for cell in headers]:
        raise SystemExit(
            "表头不匹配；旧版 WBS CSV 请按新模板迁移。\n期望：" + " | ".join(headers)
            + "\n实际：" + " | ".join(records[0][1])
        )
    for lineno, row in records[1:]:
        if len(row) != len(headers):
            raise SystemExit(f"第 {lineno} 行列数为 {len(row)}，应为 {len(headers)}")
    return records[1:]


def parse_effort(value, lineno, label):
    if value in PLACEHOLDERS:
        return None
    try:
        number = float(value)
    except ValueError:
        raise SystemExit(f"第 {lineno} 行{label} '{value}' 不是数值或待估/待定")
    if not math.isfinite(number) or number < 0:
        raise SystemExit(f"第 {lineno} 行{label}须为有限非负数")
    return number


def parse_date(value, lineno, label):
    if value in PLACEHOLDERS:
        return None
    try:
        date = dt.date.fromisoformat(value)
        if date.isoformat() != value:
            raise ValueError
        return date
    except ValueError:
        raise SystemExit(f"第 {lineno} 行{label} '{value}' 不是 YYYY-MM-DD 或待定")


def read_rows(path, include_later_stages=False):
    rows = []
    current_stage = ""
    allowed = STAGES | LATER_STAGES if include_later_stages else STAGES
    for lineno, row in read_csv(path, HEADERS):
        current_stage = row[0] or current_stage
        if current_stage not in allowed:
            raise SystemExit(
                f"第 {lineno} 行阶段 '{current_stage}' 不在当前范围中；"
                "默认只评估立项阶段和开发阶段，首行须明确阶段"
            )
        row[0] = current_stage
        if not row[1]:
            raise SystemExit(f"第 {lineno} 行任务名称不能为空")
        days = parse_effort(row[2], lineno, HEADERS[2])
        hours = parse_effort(row[3], lineno, HEADERS[3])
        if days is not None:
            converted = days * HOURS_PER_DAY
            if not math.isfinite(converted):
                raise SystemExit(f"第 {lineno} 行工时换算超出有限数范围")
            if hours is not None and not math.isclose(hours, converted, rel_tol=1e-9, abs_tol=1e-9):
                raise SystemExit(f"第 {lineno} 行天/小时工时不一致，须按 1 天 = 8 小时填写")
            if hours is None:
                row[3] = format(converted, ".15g")
        elif hours is not None:
            row[2] = format(hours / HOURS_PER_DAY, ".15g")
        start = parse_date(row[5], lineno, HEADERS[5])
        finish = parse_date(row[6], lineno, HEADERS[6])
        if start and finish and start > finish:
            raise SystemExit(f"第 {lineno} 行开始时间晚于完成时间")
        rows.append(row)
    if not rows:
        raise SystemExit("计划 CSV 没有任务行")
    return rows


def read_changes(path):
    rows = []
    for lineno, row in read_csv(path, CHANGE_HEADERS):
        parse_date(row[8], lineno, "日期")
        if row[6] not in {"是", "否", "待定", ""}:
            raise SystemExit(f"第 {lineno} 行是否变更须为是/否/待定")
        if row[7] not in {"高", "中", "低", "待定", ""}:
            raise SystemExit(f"第 {lineno} 行风险评估须为高/中/低/待定")
        rows.append(row)
    return rows


def text_lines(value, width):
    return sum(
        max(1, math.ceil(sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in line) / width))
        for line in str(value).split("\n")
    )


def build_workbook(rows, title, sheet_name, changes=None):
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name
    ws.sheet_view.showGridLines = False
    thin = Side(style="thin", color="000000")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for col, width in enumerate(WIDTHS, start=1):
        ws.column_dimensions[get_column_letter(col)].width = width

    def write_row(index, values, *, text_cols=(), numeric_cols=(), date_cols=(), fill=None, red=False, bold=False):
        lines = 1
        for col, value in enumerate(values, start=1):
            cell_value = value
            if col in numeric_cols and value not in PLACEHOLDERS:
                cell_value = float(value)
            elif col in date_cols and value not in PLACEHOLDERS:
                cell_value = dt.date.fromisoformat(value)
            cell = ws.cell(index, col, cell_value)
            if isinstance(cell_value, str):
                cell.data_type = "s"  # Supplied text is data, never an Excel formula.
            cell.font = Font(name="宋体", size=11, bold=bold, color="FF0000" if red else "000000")
            cell.border = border
            cell.alignment = Alignment(
                horizontal="left" if col in text_cols else "center", vertical="center", wrap_text=True
            )
            if fill:
                cell.fill = PatternFill("solid", fgColor=fill)
            if col in numeric_cols:
                cell.number_format = "0.##"
            elif col in date_cols:
                cell.number_format = "yyyy-mm-dd"
            lines = max(lines, text_lines(value, WIDTHS[col - 1] - 2))
        ws.row_dimensions[index].height = max(28, lines * 17 + 8)

    def band(index, label, columns, fill):
        write_row(index, [label] + [""] * (columns - 1), text_cols=(1,), fill=fill, bold=True)
        ws.merge_cells(start_row=index, start_column=1, end_row=index, end_column=columns)
        ws.row_dimensions[index].height = 28

    notes = (
        f"{title}\n项目计划模板说明：\n"
        "1、MR审核：研发期间提交合并申请，由其他研发工程师进行代码评审。\n"
        "2、外发接口自测：覆盖本项目涉及的外发数据接口，并输出checklist。\n"
        "3、工时按1天=8小时计算；评估范围以表中阶段为准。"
    )
    write_row(1, [notes] + [""] * 7, text_cols=(1,), fill="DEEBF7")
    ws.merge_cells("A1:H4")
    for index in range(1, 5):
        ws.row_dimensions[index].height = 26
    band(5, "【验收标准和要求】", 8, "BFBFBF")
    write_row(PLAN_HEADER_ROW, HEADERS)

    group_start = PLAN_DATA_ROW
    current_stage = ""
    for index, source in enumerate(rows, start=PLAN_DATA_ROW):
        row = list(source)
        row[0] = row[0] or current_stage
        if current_stage and row[0] != current_stage:
            if index - group_start > 1:
                ws.merge_cells(start_row=group_start, start_column=1, end_row=index - 1, end_column=1)
            group_start = index
        current_stage = row[0]
        milestone = row[1].startswith("【里程碑】")
        write_row(index, row, text_cols=(2, 8), numeric_cols=(3, 4), date_cols=(6, 7),
                  fill="F2DCDB" if milestone else None, red=milestone)
    last_plan = PLAN_DATA_ROW + len(rows) - 1
    if rows and last_plan > group_start:
        ws.merge_cells(start_row=group_start, start_column=1, end_row=last_plan, end_column=1)

    change_title = last_plan + 2
    band(change_title, "项目开发内容变更记录表", 9, "FFF2CC")
    change_header = change_title + 1
    write_row(change_header, CHANGE_HEADERS, bold=True)
    change_rows = changes if changes else [[""] * len(CHANGE_HEADERS) for _ in range(5)]
    for index, row in enumerate(change_rows, start=change_header + 1):
        write_row(index, row, text_cols=(2, 3, 4, 5, 6), date_cols=(9,))

    ws.freeze_panes = f"C{PLAN_DATA_ROW}"
    if rows:
        ws.auto_filter.ref = f"A{PLAN_HEADER_ROW}:H{last_plan}"
    ws.print_area = f"A1:I{change_header + len(change_rows)}"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_margins = PageMargins(left=0.25, right=0.25, top=0.25, bottom=0.25)
    return wb


def main():
    args = parse_args()
    src, dst = Path(args.input), Path(args.output)
    if dst.exists() and not args.force:
        raise SystemExit(f"输出文件已存在：{dst}；确认覆盖时加 --force")
    rows = read_rows(src, include_later_stages=args.include_later_stages)
    changes = read_changes(Path(args.changes)) if args.changes else None
    wb = build_workbook(rows, args.title, args.sheet, changes=changes)
    try:
        dst.parent.mkdir(parents=True, exist_ok=True)
        wb.save(dst)
    except OSError as exc:
        raise SystemExit(f"写不到输出文件：{dst}（{exc}）")
    print(f"wrote {len(rows)} plan rows -> {dst}")


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        sys.exit(0)
