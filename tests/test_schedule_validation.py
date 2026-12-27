"""Regression tests for scripts/schedule.py time, expiry, frequency, weekday, and consent validation."""

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import schedule  # noqa: E402


class ScheduleTimeValidationTests(unittest.TestCase):
    def test_valid_clock_times_parse_without_wrapping(self):
        cases = (
            ("00:00", (0, 0)),
            ("0:00", (0, 0)),
            ("3:00", (3, 0)),
            ("03:00", (3, 0)),
            ("9:05", (9, 5)),
            ("09:59", (9, 59)),
            ("12:34", (12, 34)),
            ("23:59", (23, 59)),
        )
        for raw, expected in cases:
            with self.subTest(raw=raw):
                self.assertEqual(schedule.parse_time(raw), expected)

    def test_out_of_range_clock_times_rejected(self):
        invalid = (
            "24:00",
            "24:01",
            "25:99",
            "12:60",
            "23:60",
            "00:60",
            "99:99",
            "24:59",
        )
        for raw in invalid:
            with self.subTest(raw=raw):
                with self.assertRaises(SystemExit):
                    schedule.parse_time(raw)

    def test_malformed_newline_signed_non_ascii_and_non_string_times_rejected(self):
        invalid = (
            "-1:00",
            "03:-1",
            "+3:00",
            "03:+00",
            "09:30\n",
            "\n09:30",
            "09:30\r\n",
            " 09:30",
            "09:30 ",
            "٠٩:٣٠",
            "٢٥:٩٩",
            "０９:３０",
            "०९:३०",
            "3:5",
            "003:00",
            "03:000",
            "03:00:00",
            "3pm",
            "3pm; evil",
            ":00",
            "03:",
            "",
            None,
            300,
            ["03:00"],
        )
        for raw in invalid:
            with self.subTest(raw=raw):
                with self.assertRaises(SystemExit):
                    schedule.parse_time(raw)


class ScheduleExpiryValidationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = tmp.name

    def test_valid_gregorian_calendar_dates_accepted(self):
        valid = (
            "2026-01-01",
            "2026-04-30",
            "2026-12-31",
            "2024-02-29",
            "2028-02-29",
            "2000-02-29",
            "2099-12-31",
        )
        for raw in valid:
            with self.subTest(raw=raw):
                self.assertEqual(schedule.parse_expires(raw), raw)
                body = schedule.wrapper_body(self.home, sys.executable, (), expires=raw)
                self.assertIn("--until", body)
                self.assertIn(raw, body)

    def test_none_expiry_omits_until_flag(self):
        body = schedule.wrapper_body(self.home, sys.executable, (), expires=None)
        self.assertNotIn("--until", body)

    def test_impossible_calendar_dates_rejected(self):
        invalid = (
            "2026-02-31",
            "2026-02-29",
            "2100-02-29",
            "2026-04-31",
            "2026-06-31",
            "2026-09-31",
            "2026-11-31",
            "2026-13-45",
            "2026-13-01",
            "2026-00-10",
            "2026-01-00",
            "0000-01-01",
        )
        for raw in invalid:
            with self.subTest(raw=raw):
                with self.assertRaises(SystemExit):
                    schedule.parse_expires(raw)
                with self.assertRaises(SystemExit):
                    schedule.wrapper_body(self.home, sys.executable, (), expires=raw)

    def test_newline_non_ascii_alt_iso_and_non_string_expiry_rejected(self):
        invalid = (
            "2026-12-31\n",
            "\n2026-12-31",
            "2026-12-31\r\n",
            " 2026-12-31",
            "2026-12-31 ",
            "٢٠٢٦-٠٩-٠١",
            "２０２６-０９-０１",
            "20260901",
            "2026-W01-1",
            "2026-2-5",
            "2026/02/05",
            "2026-12-31; id",
            20261231,
        )
        for raw in invalid:
            with self.subTest(raw=raw):
                with self.assertRaises(SystemExit):
                    schedule.parse_expires(raw)
                with self.assertRaises(SystemExit):
                    schedule.wrapper_body(self.home, sys.executable, (), expires=raw)


class ScheduleFieldAndConsentTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = tmp.name

    def test_frequency_validation(self):
        for freq in ("daily", "weekly", "monthly"):
            self.assertEqual(schedule.parse_frequency(freq), freq)
            self.assertEqual(schedule.parse_frequency(freq, allow_none=True), freq)
        self.assertEqual(schedule.parse_frequency("none", allow_none=True), "none")
        with self.assertRaises(SystemExit):
            schedule.parse_frequency("none", allow_none=False)
        for bad in ("hourly", "DAILY", "daily\n", "", None, "weekly; id"):
            with self.subTest(bad=bad):
                with self.assertRaises(SystemExit):
                    schedule.parse_frequency(bad, allow_none=True)

    def test_weekday_validation(self):
        for wd in ("mon", "tue", "wed", "thu", "fri", "sat", "sun"):
            self.assertEqual(schedule.parse_weekday(wd), wd)
        for bad in ("funday", "MON", "monday", "mon\n", "", None, 1):
            with self.subTest(bad=bad):
                with self.assertRaises(SystemExit):
                    schedule.parse_weekday(bad)

    def test_flags_validation_keeps_order_and_drops_duplicates(self):
        self.assertEqual(schedule._normalize_flags(None), [])
        self.assertEqual(schedule._normalize_flags(()), [])
        self.assertEqual(schedule._normalize_flags(["archive", "anonymize"]), ["archive", "anonymize"])
        self.assertEqual(schedule._normalize_flags(["anonymize", "anonymize"]), ["anonymize"])
        for bad in (["bogus"], ["--anonymize"], ["archive\n"], "archive", [None]):
            with self.subTest(bad=bad):
                with self.assertRaises(SystemExit):
                    schedule._normalize_flags(bad)

    def test_material_config_rejects_invalid_fields(self):
        bad_kwargs = (
            dict(frequency="daily", time_="25:99", weekday="mon", flags=(), expires=None),
            dict(frequency="daily", time_="09:30\n", weekday="mon", flags=(), expires=None),
            dict(frequency="daily", time_="٠٩:٣٠", weekday="mon", flags=(), expires=None),
            dict(frequency="daily", time_="03:00", weekday="mon", flags=(), expires="2026-02-29"),
            dict(frequency="hourly", time_="03:00", weekday="mon", flags=(), expires=None),
            dict(frequency="none", time_="03:00", weekday="mon", flags=(), expires=None),
            dict(frequency="weekly", time_="03:00", weekday="funday", flags=(), expires=None),
            dict(frequency="daily", time_="03:00", weekday="mon", flags=("bogus",), expires=None),
        )
        for kwargs in bad_kwargs:
            with self.subTest(**kwargs):
                with self.assertRaises(SystemExit):
                    schedule.material_config(self.home, sys.executable, **kwargs)

    def test_check_consent_handles_non_dict_json_and_non_bool_sensitive_ack(self):
        mat = schedule.material_config(self.home, sys.executable, "daily", "03:00", "mon", ("archive",), None)
        cpath = schedule.consent_path(self.home)
        for payload in (["not", "a", "dict"], "text", None, 42):
            with self.subTest(payload=payload):
                with open(cpath, "w", encoding="utf-8") as fh:
                    json.dump(payload, fh)
                ok, reason = schedule.check_consent(self.home, mat)
                self.assertFalse(ok)
                self.assertIn("unreadable", reason)

        for bad_ack in ("false", "true", 1, ["yes"], False, None):
            with self.subTest(bad_ack=bad_ack):
                with open(cpath, "w", encoding="utf-8") as fh:
                    json.dump(
                        {
                            "approved_at": "2026-01-01T00:00:00+00:00",
                            "approved_by": "test",
                            "config_hash": schedule.config_hash(mat),
                            "sensitive_acknowledged": bad_ack,
                        },
                        fh,
                    )
                ok, reason = schedule.check_consent(self.home, mat)
                self.assertFalse(ok)
                self.assertIn("did not acknowledge", reason)

        with open(cpath, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "approved_at": "2026-01-01T00:00:00+00:00",
                    "approved_by": "test",
                    "config_hash": schedule.config_hash(mat),
                    "sensitive_acknowledged": True,
                },
                fh,
            )
        ok, _ = schedule.check_consent(self.home, mat)
        self.assertTrue(ok)


class ScheduleInstallAndCLITests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = tmp.name

    def test_install_rejects_invalid_inputs_before_side_effects(self):
        cases = (
            dict(frequency="daily", time_="25:99", weekday="mon", flags=(), expires=None),
            dict(frequency="daily", time_="24:00", weekday="mon", flags=(), expires=None),
            dict(frequency="daily", time_="12:60", weekday="mon", flags=(), expires=None),
            dict(frequency="daily", time_="09:30\n", weekday="mon", flags=(), expires=None),
            dict(frequency="daily", time_="٠٩:٣٠", weekday="mon", flags=(), expires=None),
            dict(frequency="daily", time_="03:00", weekday="mon", flags=(), expires="2026-02-31"),
            dict(frequency="daily", time_="03:00", weekday="mon", flags=(), expires="2026-02-29"),
            dict(frequency="daily", time_="03:00", weekday="mon", flags=(), expires="2026-13-45"),
            dict(frequency="daily", time_="03:00", weekday="mon", flags=(), expires="2026-12-31\n"),
            dict(frequency="weekly", time_="03:00", weekday="funday", flags=(), expires=None),
            dict(frequency="hourly", time_="03:00", weekday="mon", flags=(), expires=None),
            dict(frequency="daily", time_="03:00", weekday="mon", flags=("bogus",), expires=None),
            dict(frequency="none", time_="25:99", weekday="mon", flags=(), expires=None),
            dict(frequency="none", time_="03:00", weekday="mon", flags=(), expires="2026-02-31"),
        )
        with mock.patch.object(schedule, "remove", side_effect=AssertionError("remove must not run")):
            for kwargs in cases:
                with self.subTest(**kwargs):
                    with self.assertRaises(SystemExit):
                        schedule.install(self.home, sys.executable, dry_run=False, **kwargs)
                    self.assertFalse(os.path.exists(schedule.wrapper_path(self.home)))
                    self.assertFalse(os.path.exists(schedule.consent_path(self.home)))

    def test_install_with_frequency_none_removes_only_the_ledger_entry(self):
        with (
            mock.patch.object(schedule, "IS_WIN", False),
            mock.patch.object(schedule.shutil, "which", return_value=None),
            mock.patch.object(
                schedule, "crontab_lines", return_value=["5 4 * * * backup", "0 3 * * * run-ledger.sh " + schedule.MARK]
            ),
            mock.patch.object(schedule, "_run", return_value=(7, "")) as run,
        ):
            rc = schedule.install(self.home, sys.executable, "none", "03:00", dry_run=False)
        self.assertEqual(rc, 7)
        run.assert_called_once_with(["crontab", "-"], False, input_text="5 4 * * * backup\n")
        self.assertEqual(os.listdir(self.home), [])

    @unittest.skipIf(os.name == "nt", "the recorded hashes are over POSIX paths")
    def test_consents_recorded_before_validation_still_match(self):
        # Schedules as given, with the config_hash that the release before validation stored for them. `init --set` saves
        # any text: "" for a cleared expiry, "Monday" for a weekday that a daily or monthly schedule never uses.
        recorded = (
            ("daily", "03:00", "mon", (), None, "c894bdf7b2d1c975"),
            ("daily", "3:00", "mon", (), None, "fec315ed82857811"),
            ("daily", "9:05", "mon", ("anonymize", "archive"), "2028-02-29", "02e9e8f61d20dffe"),
            ("daily", "03:00", "mon", ("archive", "anonymize"), None, "03a01793b1a9860d"),
            ("daily", "03:00", "mon", (), "", "db93d5c2f5f062cc"),
            ("daily", "03:00", "Monday", (), None, "11bd77387c335af0"),
            ("monthly", "03:00", "Monday", (), None, "6e98039c81a77208"),
        )
        home, python = "/srv/ledger-home", "/usr/bin/python3"
        consent_file = os.path.join(self.home, schedule.CONSENT_FILE)
        for frequency, time_, weekday, flags, expires, config_hash in recorded:
            with (
                self.subTest(frequency=frequency, time_=time_, weekday=weekday, flags=flags, expires=expires),
                mock.patch.object(schedule, "HERE", "/srv/skill/scripts"),
                mock.patch.object(schedule, "consent_path", return_value=consent_file),
                mock.patch.object(schedule.shutil, "which", return_value="/usr/bin/crontab"),
                mock.patch.object(schedule, "existing_entry", return_value=None),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                with open(consent_file, "w", encoding="utf-8") as fh:
                    json.dump({"config_hash": config_hash, "sensitive_acknowledged": True}, fh)
                # the nightly `ledger.py run --scheduled` checks the consent itself; a reinstall goes through install()
                mat = schedule.material_config(home, python, frequency, time_, weekday, flags, expires)
                ok, why = schedule.check_consent(home, mat)
                self.assertTrue(ok, why)
                for at, expected in ((time_, 0), ("4:00", 3)):
                    rc = schedule.install(home, python, frequency, at, weekday, flags, dry_run=True, expires=expires)
                    self.assertEqual(rc, expected)

    def test_install_posix_and_windows_formatting_matches_consented_schedule(self):
        # POSIX dry-run with a single-digit hour
        buf = io.StringIO()
        with (
            mock.patch.object(schedule, "IS_WIN", False),
            mock.patch.object(schedule.shutil, "which", return_value="/usr/bin/crontab"),
            mock.patch.object(schedule, "existing_entry", return_value=None),
            contextlib.redirect_stdout(buf),
        ):
            mat = schedule.material_config(self.home, sys.executable, "weekly", "3:05", "fri", (), "2028-02-29")
            schedule.write_consent(self.home, mat, "test", False)
            rc = schedule.install(
                self.home, sys.executable, "weekly", "3:05", "fri", (), dry_run=True, expires="2028-02-29"
            )
        self.assertEqual(rc, 0)
        self.assertIn("crontab line: 5 3 * * 5 ", buf.getvalue())

        # Windows dry-run with matching consent hash for Windows wrapper; schtasks only accepts a zero-padded hour
        with mock.patch.object(schedule, "IS_WIN", True):
            win_mat = schedule.material_config(self.home, sys.executable, "weekly", "3:05", "sun", (), "2028-02-29")
            schedule.write_consent(self.home, win_mat, "test", False)
            recorded = []

            def fake_run(cmd, dry_run=False, input_text=None):
                recorded.append((cmd, dry_run))
                return 0, ""

            buf = io.StringIO()
            with (
                mock.patch.object(schedule.shutil, "which", return_value="schtasks.exe"),
                mock.patch.object(schedule, "existing_entry", return_value=None),
                mock.patch.object(schedule, "_run", side_effect=fake_run),
                contextlib.redirect_stdout(buf),
            ):
                rc = schedule.install(
                    self.home, sys.executable, "weekly", "3:05", "sun", (), dry_run=True, expires="2028-02-29"
                )
        self.assertEqual(rc, 0)
        self.assertEqual(len(recorded), 1)
        cmd, dry = recorded[0]
        self.assertTrue(dry)
        self.assertIn("/ST", cmd)
        self.assertEqual(cmd[cmd.index("/ST") + 1], "03:05")
        self.assertIn("/D", cmd)
        self.assertEqual(cmd[cmd.index("/D") + 1], "SUN")

    def test_cli_rejects_invalid_time_and_expiry_and_accepts_valid_boundaries(self):
        script = str(SCRIPTS / "schedule.py")

        def run_cli(*args):
            return subprocess.run(
                [sys.executable, script, "--home", self.home, *args],
                cwd=str(ROOT),
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )

        bad_invocations = (
            ("consent", "--time", "25:99"),
            ("consent", "--expires", ""),
            ("install", "--time", "25:99", "--dry-run"),
            ("install", "--expires", "", "--dry-run"),
        )
        for cli_args in bad_invocations:
            with self.subTest(args=cli_args):
                res = run_cli(*cli_args)
                self.assertEqual(res.returncode, 1, msg=f"stdout={res.stdout!r} stderr={res.stderr!r}")

        ok_res = run_cli("consent", "--frequency", "daily", "--time", "23:59", "--expires", "2028-02-29")
        self.assertEqual(ok_res.returncode, 0, msg=ok_res.stderr)
        payload = json.loads(ok_res.stdout[ok_res.stdout.rfind("{") : ok_res.stdout.rfind("}") + 1])
        self.assertIn("config_hash", payload)
        self.assertEqual(len(payload["config_hash"]), 16)


if __name__ == "__main__":
    unittest.main()
