#!/usr/bin/env python3
"""Render a team project plan CSV into an xlsx with the fixed 8-column template."""

import argparse
import csv
import math
import datetime as dt
import sys
from pathlib import Path

try:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
except ImportError:
    raise SystemExit(
        "需要 openpyxl 才能生成 xlsx。使用已有含 openpyxl 的运行环境；"
        "当前客户端不能运行 Python 时，直接输出 Markdown 或 CSV 计划表。"
    )

HEADERS = ["项目阶段", "用户端", "一级功能", "二级功能", "三级功能", "工作量(天/人)", "责任人", "截止时间"]
STAGES = {"立项阶段", "开发阶段", "测试阶段", "预发布阶段", "部署阶段", "发布阶段"}
WIDTHS = [14, 10, 22, 24, 42, 13, 12, 14]
PLACEHOLDERS = {"待定", "待估", ""}


def norm_header(value):
    return (
        str(value or "")
        .replace("\ufeff", "")
        .replace(" ", "")
        .replace("（", "(")
        .replace("）", ")")
        .strip()
    )


def parse_args():
    p = argparse.ArgumentParser(description="把项目计划 CSV 渲染为 xlsx（固定 8 列模板）")
    p.add_argument("--input", required=True, help="输入 CSV 路径")
    p.add_argument("--output", required=True, help="输出 xlsx 路径")
    p.add_argument("--title", default="项目计划", help="标题行文字")
    p.add_argument("--sheet", default="项目计划", help="工作表名称")
    p.add_argument("--force", action="store_true", help="允许覆盖已存在的输出文件")
    return p.parse_args()


def read_rows(path):
    try:
        f = path.open("r", encoding="utf-8-sig", newline="")
    except OSError as exc:
        raise SystemExit(f"读不到输入文件：{path}（{exc}）")
    with f:
        reader = csv.reader(f)
        records = [row for row in reader if any(str(cell).strip() for cell in row)]
    if not records:
        raise SystemExit("输入 CSV 为空")
    header = [norm_header(cell) for cell in records[0]]
    if header != HEADERS:
        raise SystemExit(
            "表头不匹配。\n期望：" + " | ".join(HEADERS) + "\n实际：" + " | ".join(header)
        )
    rows = []
    for lineno, raw in enumerate(records[1:], start=2):
        if len(raw) != len(HEADERS):
            raise SystemExit(f"第 {lineno} 行列数为 {len(raw)}，应为 {len(HEADERS)}")
        row = [str(cell).strip() for cell in raw]
        stage = row[0]
        if stage and stage not in STAGES:
            raise SystemExit(f"第 {lineno} 行阶段 '{stage}' 不在模板阶段中")
        effort = row[5]
        if effort not in PLACEHOLDERS:
            try:
                value = float(effort)
            except ValueError:
                raise SystemExit(f"第 {lineno} 行工作量 '{effort}' 不是数值，也不是待估/待定")
            if not math.isfinite(value) or value < 0:
                raise SystemExit(f"第 {lineno} 行工作量须为有限非负数")
        due = row[7]
        if due not in PLACEHOLDERS:
            try:
                dt.datetime.strptime(due, "%Y-%m-%d")
            except ValueError:
                raise SystemExit(f"第 {lineno} 行截止时间 '{due}' 不是 YYYY-MM-DD 或待定")
        rows.append(row)
    return rows


def build_workbook(rows, title, sheet_name):
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_name
    last_col = len(HEADERS)

    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=last_col)
    title_cell = ws.cell(1, 1, title)
    title_cell.data_type = "s"
    title_cell.font = Font(name="微软雅黑", size=14, bold=True, color="FFFFFF")
    title_cell.fill = PatternFill("solid", fgColor="2F5597")
    title_cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 30

    header_fill = PatternFill("solid", fgColor="D9E2F3")
    thin = Side(style="thin", color="A6A6A6")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for col, name in enumerate(HEADERS, start=1):
        cell = ws.cell(2, col, name)
        cell.font = Font(name="微软雅黑", size=10, bold=True)
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
        ws.column_dimensions[get_column_letter(col)].width = WIDTHS[col - 1]
    ws.row_dimensions[2].height = 32

    for r, row in enumerate(rows, start=3):
        for c, value in enumerate(row, start=1):
            cell_value = value
            if c == 6 and value not in PLACEHOLDERS:
                try:
                    cell_value = float(value)
                except ValueError:
                    pass
            cell = ws.cell(r, c, cell_value)
            if isinstance(cell_value, str):
                cell.data_type = "s"  # Task text is data, never an Excel formula.
            cell.font = Font(name="微软雅黑", size=10)
            cell.alignment = Alignment(
                horizontal="center" if c in (1, 2, 6, 7, 8) else "left",
                vertical="top",
                wrap_text=True,
            )
            cell.border = border
            if c == 6 and value not in PLACEHOLDERS:
                cell.number_format = "0.##"
        ws.row_dimensions[r].height = 30

    ws.freeze_panes = "A3"
    if rows:
        ws.auto_filter.ref = f"A2:{get_column_letter(last_col)}{len(rows) + 2}"
    return wb


def main():
    args = parse_args()
    src = Path(args.input)
    dst = Path(args.output)
    if not src.is_file():
        raise SystemExit(f"输入文件不存在：{src}")
    if dst.exists() and not args.force:
        raise SystemExit(f"输出文件已存在：{dst}；确认覆盖时加 --force")
    rows = read_rows(src)
    wb = build_workbook(rows, args.title, args.sheet)
    try:
        dst.parent.mkdir(parents=True, exist_ok=True)
        wb.save(dst)
    except OSError as exc:
        raise SystemExit(f"写不到输出文件：{dst}（{exc}）")
    print(f"wrote {len(rows)} rows -> {dst}")


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        sys.exit(0)
