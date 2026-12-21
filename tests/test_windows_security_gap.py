import unittest
from datetime import datetime, timezone

from examples.python.windows_security_gap import security_status


NOW = datetime(2026, 12, 21, 15, 30, tzinfo=timezone.utc)
SECURITY = {
    "LAB-WIN-01": [NOW.replace(minute=10)],
    "LAB-WIN-02": [NOW.replace(minute=20), NOW.replace(minute=28)],
}
WIN_01_HEARTBEAT = NOW.replace(minute=29)


class WindowsSecurityGapTests(unittest.TestCase):
    def test_win_01_gap_at_exactly_20_minutes(self):
        status = security_status(NOW, SECURITY["LAB-WIN-01"], heartbeat=WIN_01_HEARTBEAT)
        self.assertEqual(status, "пробел в Security")

    def test_win_02_recent_security(self):
        status = security_status(NOW, SECURITY["LAB-WIN-02"])
        self.assertEqual(status, "пробела нет")

    def test_win_01_without_heartbeat(self):
        status = security_status(NOW, SECURITY["LAB-WIN-01"])
        self.assertEqual(status, "недостаточно данных")

    def test_future_security_does_not_hide_gap(self):
        status = security_status(
            NOW,
            [*SECURITY["LAB-WIN-01"], NOW.replace(minute=31)],
            heartbeat=WIN_01_HEARTBEAT,
        )
        self.assertEqual(status, "пробел в Security")
