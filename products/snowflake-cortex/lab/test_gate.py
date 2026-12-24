"""gate 必须放过正确配置，并在错误配置下失败。  python -m unittest test_gate"""
import contextlib
import io
import unittest
import warnings
from unittest import mock

import warehouse
from run import gate


def run(*flags):
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = gate(flags)
    return code, out.getvalue()


class GateTest(unittest.TestCase):
    def setUp(self):
        warnings.simplefilter("ignore", ResourceWarning)   # 每次评测开新的内存库，随进程回收

    def test_correct_policy_passes(self):
        self.assertEqual(run(), (0, "gate passed\n"))

    def assert_rejects(self, role, grant, expected_problem):
        with mock.patch.dict(warehouse.ROLES, {role: grant}):
            code, out = run()
        self.assertEqual(code, 1)
        self.assertIn(expected_problem, out)

    def test_extra_region(self):
        self.assert_rejects("analyst_west", (("west", "north"), False), "analyst_west: regions")

    def test_unmasked_email(self):
        self.assert_rejects("finance", (("east", "west", "north"), True), "finance: clear_email")

    def test_unknown_role_gets_rows(self):
        self.assert_rejects("intern_unknown", (("east",), False), "intern_unknown: rows")

    def test_missing_region(self):
        self.assert_rejects("admin", (("east", "west"), True), "admin: rows")

    def test_leaky_view(self):
        code, out = run("--leaky")
        self.assertEqual(code, 1)
        self.assertIn("leak via", out)


if __name__ == "__main__":
    unittest.main()
