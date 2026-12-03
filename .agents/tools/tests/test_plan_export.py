"""Check the new plan contract, saved XLSX values and safe rejection paths."""
import contextlib
import csv
import datetime as dt
import importlib.util
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

AVAILABLE = importlib.util.find_spec("openpyxl") is not None
if AVAILABLE:
    spec = importlib.util.spec_from_file_location(
        "plan_export",
        Path(__file__).resolve().parents[2] / "skills/project-plan-writer/scripts/render_xlsx.py",
    )
    plan = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(plan)


@unittest.skipUnless(AVAILABLE, "Optional openpyxl is not installed")
class PlanExportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)

    def row(self):
        return ["开发阶段", "后台：设备管理 / 增加校验", "0.5", "4", "待定", "待定", "待定", ""]

    def write_csv(self, rows, *, headers=None, name="plan.csv"):
        path = self.folder / name
        with path.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(plan.HEADERS if headers is None else headers)
            writer.writerows(rows)
        return path

    def reload(self, book):
        from openpyxl import load_workbook
        path = self.folder / "saved.xlsx"
        book.save(path)
        book.close()
        loaded = load_workbook(path)
        self.addCleanup(loaded.close)
        return loaded.active

    def test_two_stage_layout_and_blank_change_log_survive_save(self):
        rows = [
            ["立项阶段", "需求文档", "0.5", "4", "待定", "待定", "待定", ""],
            ["立项阶段", "详细设计文档", "1", "8", "待定", "待定", "待定", ""],
            self.row(), self.row(),
            ["开发阶段", "【里程碑】提交测试", "0", "0", "待定", "待定", "待定", ""],
        ]
        ws = self.reload(plan.build_workbook(rows, "演示计划", "计划"))
        self.assertEqual(plan.HEADERS, [ws.cell(6, col).value for col in range(1, 9)])
        self.assertIsNone(ws["I6"].value)
        self.assertIn("A7:A8", ws.merged_cells)
        self.assertIn("A9:A11", ws.merged_cells)
        self.assertEqual("项目开发内容变更记录表", ws["A13"].value)
        self.assertEqual(plan.CHANGE_HEADERS, [ws.cell(14, col).value for col in range(1, 10)])
        self.assertTrue(all(ws.cell(r, c).value is None for r in range(15, 20) for c in range(1, 10)))
        self.assertEqual("00F2DCDB", ws["B11"].fill.fgColor.rgb)
        self.assertEqual(0, ws["C11"].value)
        self.assertEqual(0, ws["D11"].value)
        self.assertEqual("C7", ws.freeze_panes)

    def test_all_supplied_text_stays_text_including_change_log(self):
        row = self.row()
        row[1] = '=HYPERLINK("https://example.invalid")'
        row[4] = "=1+1"
        row[7] = "=2+2"
        change = ["1", "=1+1", "=2+2", "演示原因", "平台", "=3+3", "待定", "待定", "待定"]
        ws = self.reload(plan.build_workbook([row], "=1+1", "计划", changes=[change]))
        for address in ["A1", "B7", "E7", "H7", "B11", "C11", "F11"]:
            with self.subTest(address=address):
                self.assertEqual("s", ws[address].data_type)
        self.assertEqual(row[1], ws["B7"].value)
        self.assertEqual(change[2], ws["C11"].value)
        self.assertEqual(0.5, ws["C7"].value)
        self.assertEqual(4, ws["D7"].value)

    def test_numbers_and_both_dates_use_native_excel_types(self):
        row = self.row()
        row[5:7] = ["2026-12-01", "2026-12-02"]
        rows = plan.read_rows(self.write_csv([row]))
        ws = self.reload(plan.build_workbook(rows, "计划", "计划"))
        self.assertEqual(("n", "n"), (ws["C7"].data_type, ws["D7"].data_type))
        self.assertEqual(dt.datetime(2026, 12, 1), ws["F7"].value)
        self.assertEqual(dt.datetime(2026, 12, 2), ws["G7"].value)
        self.assertEqual("yyyy-mm-dd", ws["F7"].number_format)

    def test_eight_hour_conversion_both_directions_and_zero(self):
        for days, hours, expected in [
            ("0.5", "", (0.5, 4)), ("待估", "2", (0.25, 2)), ("0", "", (0, 0)),
        ]:
            with self.subTest(days=days, hours=hours):
                row = self.row()
                row[2:4] = [days, hours]
                result = plan.read_rows(self.write_csv([row]))[0]
                self.assertEqual(expected, (float(result[2]), float(result[3])))

    def test_conflicting_units_rejected(self):
        row = self.row()
        row[3] = "5"
        with self.assertRaisesRegex(SystemExit, "1 天 = 8 小时"):
            plan.read_rows(self.write_csv([row]))

    def test_nonfinite_or_negative_values_rejected_in_either_unit(self):
        for column in [2, 3]:
            for value in ["NaN", "inf", "-1", "1e309"]:
                with self.subTest(column=column, value=value):
                    row = self.row()
                    row[column] = value
                    with self.assertRaisesRegex(SystemExit, "有限非负数"):
                        plan.read_rows(self.write_csv([row]))
        row = self.row()
        row[2:4] = ["1e308", ""]
        with self.assertRaisesRegex(SystemExit, "超出有限数范围"):
            plan.read_rows(self.write_csv([row]))

    def test_unknown_effort_is_preserved(self):
        row = self.row()
        row[2:4] = ["待估", "待估"]
        result = plan.read_rows(self.write_csv([row]))[0]
        self.assertEqual(["待估", "待估"], result[2:4])

    def test_blank_stage_inherits_only_after_named_stage(self):
        following = self.row()
        following[0] = ""
        rows = plan.read_rows(self.write_csv([self.row(), following]))
        self.assertEqual(["开发阶段", "开发阶段"], [row[0] for row in rows])
        with self.assertRaisesRegex(SystemExit, "首行须明确阶段"):
            plan.read_rows(self.write_csv([following]))

    def test_later_stages_require_explicit_expansion(self):
        for stage in ["测试阶段", "预发布阶段", "部署阶段", "发布阶段"]:
            with self.subTest(stage=stage):
                row = self.row()
                row[0] = stage
                path = self.write_csv([row])
                with self.assertRaisesRegex(SystemExit, "默认只评估立项阶段和开发阶段"):
                    plan.read_rows(path)
                self.assertEqual(stage, plan.read_rows(path, include_later_stages=True)[0][0])
        row[0] = "拼错的阶段"
        with self.assertRaises(SystemExit):
            plan.read_rows(self.write_csv([row]), include_later_stages=True)

    def test_empty_task_and_empty_plan_rejected(self):
        row = self.row()
        row[1] = ""
        with self.assertRaisesRegex(SystemExit, "任务名称不能为空"):
            plan.read_rows(self.write_csv([row]))
        with self.assertRaisesRegex(SystemExit, "没有任务行"):
            plan.read_rows(self.write_csv([]))

    def test_both_dates_and_date_order_checked(self):
        for column in [5, 6]:
            for value in ["2026-02-30", "20261201", "2026.12.01"]:
                with self.subTest(column=column, value=value):
                    row = self.row()
                    row[column] = value
                    with self.assertRaisesRegex(SystemExit, "YYYY-MM-DD"):
                        plan.read_rows(self.write_csv([row]))
        row = self.row()
        row[5:7] = ["2026-12-02", "2026-12-01"]
        with self.assertRaisesRegex(SystemExit, "开始时间晚于完成时间"):
            plan.read_rows(self.write_csv([row]))

    def test_bom_spaces_and_parenthesis_variants_accepted(self):
        headers = [" 阶段 ", "任务名称", "工时 (天)", "工时 (小时)", "负责人", "开始时间", "完成时间", "备注"]
        self.assertEqual(1, len(plan.read_rows(self.write_csv([self.row()], headers=headers))))

    def test_old_wbs_headers_and_wrong_column_count_rejected_without_editing_source(self):
        old = ["项目阶段", "用户端", "一级功能", "二级功能", "三级功能", "工作量(天/人)", "责任人", "截止时间"]
        path = self.write_csv([self.row()], headers=old)
        before = path.read_bytes()
        with self.assertRaisesRegex(SystemExit, "旧版 WBS CSV"):
            plan.read_rows(path)
        self.assertEqual(before, path.read_bytes())
        with self.assertRaisesRegex(SystemExit, "列数"):
            plan.read_rows(self.write_csv([self.row()[:-1]]))

    def test_change_csv_validates_status_risk_and_date(self):
        row = ["1", "需求", "演示变更", "演示原因", "平台", "待定", "待定", "中", "2026-12-01"]
        path = self.write_csv([row], headers=plan.CHANGE_HEADERS, name="changes.csv")
        changes = plan.read_changes(path)
        ws = self.reload(plan.build_workbook([self.row()], "计划", "计划", changes=changes))
        self.assertEqual("演示变更", ws["C11"].value)
        self.assertEqual(dt.datetime(2026, 12, 1), ws["I11"].value)
        for column, value in [(6, "已通过"), (7, "极高"), (8, "昨天")]:
            with self.subTest(column=column):
                invalid = row.copy()
                invalid[column] = value
                with self.assertRaises(SystemExit):
                    plan.read_changes(self.write_csv([invalid], headers=plan.CHANGE_HEADERS, name="changes.csv"))
        self.assertEqual([], plan.read_changes(self.write_csv([], headers=plan.CHANGE_HEADERS, name="changes.csv")))

    def test_cli_exports_new_contract_and_protects_existing_output(self):
        path = self.write_csv([self.row()])
        output = self.folder / "export.xlsx"
        args = ["render_xlsx.py", "--input", str(path), "--output", str(output)]
        with patch.object(sys, "argv", args), contextlib.redirect_stdout(io.StringIO()):
            plan.main()
        self.assertTrue(output.is_file())
        before = output.read_bytes()
        with patch.object(sys, "argv", args), self.assertRaisesRegex(SystemExit, "已存在"):
            plan.main()
        self.assertEqual(before, output.read_bytes())

    def test_cli_rejects_later_stage_before_creating_file(self):
        row = self.row()
        row[0] = "测试阶段"
        path = self.write_csv([row])
        output = self.folder / "rejected.xlsx"
        args = ["render_xlsx.py", "--input", str(path), "--output", str(output)]
        with patch.object(sys, "argv", args), self.assertRaises(SystemExit):
            plan.main()
        self.assertFalse(output.exists())
