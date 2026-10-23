"""Validate actual XLSX cells and rejection of nonfinite effort; optional dependency."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

AVAILABLE = importlib.util.find_spec('openpyxl') is not None
if AVAILABLE:
    spec = importlib.util.spec_from_file_location('plan_export', Path(__file__).resolve().parents[2] / 'skills/project-plan-writer/scripts/render_xlsx.py')
    plan = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(plan)


@unittest.skipUnless(AVAILABLE, 'Optional openpyxl is not installed')
class PlanExportTests(unittest.TestCase):
    def test_task_text_and_title_remain_text_not_formula(self):
        from openpyxl import load_workbook
        row = ['开发阶段', 'APP', '=1+1', 'BLE', '=HYPERLINK("https://example.invalid")', '0.5', '待定', '待定']
        book = plan.build_workbook([row], '=1+1', '计划')
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'plan.xlsx'
            book.save(path)
            loaded = load_workbook(path)
            for cell in ['A1', 'C3', 'E3']:
                self.assertEqual('s', loaded.active[cell].data_type)
            self.assertEqual(0.5, loaded.active['F3'].value)

    def test_nonfinite_effort_rejected_before_export(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'plan.csv'
            for value in ['NaN', 'inf', '-1']:
                path.write_text(','.join(plan.HEADERS) + '\n开发阶段,APP,BLE,重连,修复,' + value + ',待定,待定\n', encoding='utf-8')
                with self.assertRaises(SystemExit):
                    plan.read_rows(path)
