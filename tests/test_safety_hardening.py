"""Regression tests for scripts/safety.py XSS, containment, credential, and regex hardening."""

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import build_report  # noqa: E402
import ledger_archive  # noqa: E402
import render_ledger_doc  # noqa: E402
import safety  # noqa: E402
import scoped_report  # noqa: E402


class SanitizeBrandingLogoTests(unittest.TestCase):
    def _sanitize(self, branding, base_dir=None, logo_to_data_uri=None):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            result = safety.sanitize_branding(branding, base_dir=base_dir, logo_to_data_uri=logo_to_data_uri)
        return result, stderr.getvalue()

    def test_rejects_data_uri_stored_xss_payloads(self):
        payloads = [
            'data:image/png"><script>alert(1)</script><img src="',
            'data:image/png;base64,AAAA" onerror="alert(1)',
            "data:image/png;base64,AAAA'><script>alert(1)</script>",
            "data:image/svg+xml,<svg onload=alert(1)>",
            "data:image/svg+xml;utf8,<svg onload=alert(1)>",
            "data:image/png;base64,",
            'data:text/html"><script>alert(1)</script>',
            "data:text/html;base64,PHNjcmlwdD5hbGVydCgxKTwvc2NyaXB0Pg==",
            'DATA:image/png"><script>alert(1)</script>',
        ]
        for payload in payloads:
            with self.subTest(payload=payload):
                out, _ = self._sanitize({"logo": payload}, logo_to_data_uri=build_report._logo_data_uri)
                self.assertNotIn("logo", out)
                self.assertTrue(out["_warnings"])

    def _pages(self, logo):
        """The same branding on the report, the dashboard and a ledger document: {page: (html, warnings)}."""
        brand = {"name": "Demo", "logo": logo}
        pages = {}
        for name, build in (
            ("report", lambda: "".join(build_report.brand_blocks({"branding": brand}))),
            ("document", lambda: render_ledger_doc.build_html("# Title\n", brand, "Title", "memo")),
        ):
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                pages[name] = (build(), stderr.getvalue())
        # build_dashboard.py is a script without functions to call, so run it
        lists = ("by_tool", "by_tool_host", "by_model", "by_month_tool", "by_day_tool", "by_kind", "by_entrypoint", "by_project", "top_sessions", "inventory")
        summary = dict({key: [] for key in lists}, generated="2026-01-01", events=0, sessions=0, prompts=0, total={})
        with tempfile.TemporaryDirectory() as tmp:
            source, out, config = (os.path.join(tmp, name) for name in ("summary.json", "dashboard.html", "config.json"))
            Path(source).write_text(json.dumps(summary), encoding="utf-8")
            Path(config).write_text(json.dumps({"branding": brand}), encoding="utf-8")
            os.chmod(config, 0o600)
            run = subprocess.run([sys.executable, str(SCRIPTS / "build_dashboard.py"), source, out, config], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            pages["dashboard"] = (Path(out).read_text(encoding="utf-8"), run.stderr)
        return pages

    def test_no_page_shows_a_logo_that_breaks_out_of_its_tag(self):
        for payload in ('data:image/png"><script>alert(1)</script><img src="', 'data:image/png;base64,AAAA" onerror="alert(1)'):
            for name, (page, warnings) in self._pages(payload).items():
                with self.subTest(page=name, payload=payload):
                    self.assertIn("Demo", page)
                    self.assertNotIn("alert(1)", page)
                    self.assertNotIn("<img", page)
                    self.assertIn("branding.logo", warnings)
            with self.assertRaisesRegex(ValueError, "branding.logo"):
                scoped_report._presentation({"branding": {"logo": payload}})

    def test_every_page_shows_a_base64_logo(self):
        for scheme in ("data", "DATA"):
            logo = scheme + ":image/png;base64,iVBORw0K\nGgo=\n"
            for name, (page, warnings) in self._pages(logo).items():
                with self.subTest(page=name, scheme=scheme):
                    self.assertIn('<img src="%s:image/png;base64,iVBORw0KGgo="' % scheme, page)
                    self.assertNotIn("branding.logo", warnings)
            self.assertEqual(scoped_report._presentation({"branding": {"logo": logo}})[0]["logo"], logo)

    def test_rejects_non_image_local_file_returned_by_logo_loader(self):
        with tempfile.TemporaryDirectory() as tmp:
            evil_html = Path(tmp) / "evil.html"
            evil_html.write_text("<script>alert(1)</script>", encoding="utf-8")
            out, _ = self._sanitize({"logo": str(evil_html)}, logo_to_data_uri=build_report._logo_data_uri)
            self.assertNotIn("logo", out)
            self.assertTrue(out["_warnings"])

    def test_rejects_https_logo_with_control_chars_even_when_external_allowed(self):
        out, _ = self._sanitize({"logo": "https://example.com/logo.png\n", "allow_external_resources": True})
        self.assertNotIn("logo", out)
        self.assertTrue(out["_warnings"])

    def test_accepts_valid_base64_image_data_uris_and_local_png(self):
        valid_uris = [
            "data:image/png;base64,iVBORw0KGgo=",
            "data:image/jpeg;base64,/9j/4AAQSkZJRg==",
            "data:image/jpg;base64,AAAA",
            "data:image/gif;base64,R0lGODlhAQABAAAAACw=",
            "data:image/webp;base64,UklGRh4AAABXRUJQ",
            "data:image/avif;base64,AAAA",
            "data:image/svg+xml;base64,PHN2Zy8+",
            "data:image/x-icon;base64,AAAA",
        ]
        for uri in valid_uris:
            with self.subTest(uri=uri):
                out, _ = self._sanitize({"logo": uri})
                self.assertEqual(out.get("logo"), uri)
                self.assertEqual(out["_warnings"], [])

        out, _ = self._sanitize(
            {"logo": "assets/logo.png"},
            base_dir=str(ROOT),
            logo_to_data_uri=build_report._logo_data_uri,
        )
        self.assertTrue(out.get("logo", "").startswith("data:image/png;base64,"))
        self.assertEqual(out["_warnings"], [])
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "logo.bmp").write_bytes(b"BM")
            out, _ = self._sanitize({"logo": "logo.bmp"}, base_dir=tmp, logo_to_data_uri=build_report._logo_data_uri)
            self.assertRegex(out.get("logo", ""), r"^data:image/[a-z-]*bmp;base64,Qk0=$")


class ContainedPathTests(unittest.TestCase):
    def test_rejects_parent_traversal_root_itself_and_sibling_prefix(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = os.path.join(tmp, "archive")
            os.makedirs(root)
            sibling = os.path.join(tmp, "archive-evil")
            os.makedirs(sibling)

            self.assertFalse(safety.contained(root, os.path.join(root, "..")))
            self.assertFalse(safety.contained(root, os.path.join(root, "sub", "..", "..")))
            self.assertFalse(safety.contained(root, root))
            self.assertFalse(safety.contained(root, os.path.join(root, ".")))
            self.assertFalse(safety.contained(root, os.path.join(sibling, "file.txt")))
            self.assertFalse(safety.contained(root, ""))
            self.assertFalse(safety.contained("", os.path.join(root, "file.txt")))

            self.assertTrue(safety.contained(root, os.path.join(root, "host", "nested", "file.jsonl")))

    def test_rejects_escaping_symlinks_and_accepts_internal_symlinks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = os.path.join(tmp, "archive")
            os.makedirs(root)
            outside_file = os.path.join(tmp, "outside.txt")
            Path(outside_file).write_text("secret", encoding="utf-8")
            outside_dir = os.path.join(tmp, "outside_dir")
            os.makedirs(outside_dir)
            inside_file = os.path.join(root, "inside.txt")
            Path(inside_file).write_text("ok", encoding="utf-8")

            leaf_escape = os.path.join(root, "leaf_escape.txt")
            dangling_escape = os.path.join(root, "dangling_escape.txt")
            dir_escape = os.path.join(root, "dir_escape")
            hop_escape = os.path.join(root, "hop_escape.txt")
            inside_link = os.path.join(root, "inside_link.txt")
            try:
                os.symlink(outside_file, leaf_escape)
                os.symlink(os.path.join(tmp, "nonexistent_outside.txt"), dangling_escape)
                os.symlink(outside_dir, dir_escape)
                os.symlink(leaf_escape, hop_escape)
                os.symlink(inside_file, inside_link)
            except OSError as exc:
                self.skipTest(str(exc))

            self.assertFalse(safety.contained(root, leaf_escape))
            self.assertFalse(safety.contained(root, dangling_escape))
            self.assertFalse(safety.contained(root, dir_escape))
            self.assertFalse(safety.contained(root, os.path.join(dir_escape, "child.txt")))
            self.assertFalse(safety.contained(root, hop_escape))
            self.assertTrue(safety.contained(root, inside_file))
            self.assertTrue(safety.contained(root, inside_link))

    def test_restore_and_archive_change_nothing_behind_a_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = os.path.join(tmp, "logs", "a.jsonl")
            outside = os.path.join(tmp, "outside")
            kept = os.path.join(outside, "kept.txt")
            for path, text in ((source, "archived"), (kept, "keep")):
                os.makedirs(os.path.dirname(path))
                Path(path).write_text(text, encoding="utf-8")
            os.chmod(outside, 0o755)

            def state():
                return os.listdir(outside), os.stat(outside).st_mode, Path(kept).read_text(encoding="utf-8")

            def link(target, path):
                os.makedirs(os.path.dirname(path), exist_ok=True)
                try:
                    os.symlink(target, path)
                except OSError as exc:
                    self.skipTest(str(exc))

            before = state()
            rel = ledger_archive.rel_path(source)
            with contextlib.closing(ledger_archive.Archive(os.path.join(tmp, "archive"))) as archive:
                archive.archive_local("host", [source], log=lambda *_: None)
                self.assertEqual(archive.restore("host", os.path.join(tmp, "restored")), 1)
                for name, target, place in (("file", kept, "host/" + rel),
                                            ("its folder", outside, "host/" + os.path.dirname(rel)),
                                            ("host folder", outside, "host")):
                    with self.subTest(restore_through=name):
                        to = os.path.join(tmp, "restored through " + name)
                        link(target, os.path.join(to, place))
                        with contextlib.redirect_stderr(io.StringIO()) as err:
                            self.assertEqual(archive.restore("host", to), 0)
                        self.assertIn("refused destination outside", err.getvalue())
                        self.assertEqual(state(), before)
            with contextlib.closing(ledger_archive.Archive(os.path.join(tmp, "linked"))) as archive:
                link(outside, os.path.join(tmp, "linked", "host"))
                with self.assertRaises(safety.UnsafeValue):
                    archive.archive_local("host", [source], log=lambda *_: None)
                self.assertEqual(state(), before)


class CredentialDirectoryCaseTests(unittest.TestCase):
    def test_matches_credential_directories_case_insensitively(self):
        credential_paths = [
            "/Users/a/.SSH/config",
            "/Users/a/.Ssh/known_hosts",
            "/Users/a/.AWS/config",
            "C:\\Users\\a\\.AWS\\credentials",
            "/Users/a/.GNUPG/secring.gpg",
            "C:\\Users\\a\\.GnuPG\\trustdb.gpg",
            "/Users/a/.Azure/clouds.config",
            "/Users/a/.Kube/config",
            "/Users/a/.Docker/config.json",
            "/Users/a/.SSH",
            "/Users/a/.SSH/",
        ]
        for path in credential_paths:
            with self.subTest(path=path):
                self.assertTrue(safety.is_credential_file(path))

    def test_does_not_flag_regular_log_paths(self):
        normal_paths = [
            "/Users/a/.codex/sessions/2026/09/01/rollout.jsonl",
            "/Users/a/.claude/projects/demo/session.jsonl",
            "/Users/a/notes/ssh_guide.md",
            "/Users/a/docs/aws_summary.json",
        ]
        for path in normal_paths:
            with self.subTest(path=path):
                self.assertFalse(safety.is_credential_file(path))


class RegexNewlineAndSafeRelativeTests(unittest.TestCase):
    def test_ssh_wsl_and_host_validators_reject_newlines(self):
        for bad_ssh in (
            {"ssh": "u@h\n"},
            {"ssh": "u@\nh"},
            {"ssh": "u@h", "remote_tmp": "/tmp/a\n"},
            {"ssh": "u@h", "remote_tmp": "/tmp/a\nb"},
            {"ssh": "u@h", "python": "python3\n"},
            {"ssh": "u@h", "python": "/usr/bin/python3\n"},
            {"ssh": "u@h", "python": "/usr\nbin/python3"},
        ):
            with self.subTest(bad_ssh=bad_ssh):
                with self.assertRaises(safety.UnsafeValue):
                    safety.validate_ssh_host(bad_ssh)

        self.assertEqual(
            safety.validate_ssh_host({"ssh": "u@h", "remote_tmp": "/tmp/a", "python": "python3"}),
            ("u@h", "/tmp/a", "python3"),
        )

        for bad_wsl in (
            {"distro": "Ubuntu\n"},
            {"distro": "Ubu\ntu"},
            {"distro": "Ubuntu", "python": "python3\n"},
        ):
            with self.subTest(bad_wsl=bad_wsl):
                with self.assertRaises(safety.UnsafeValue):
                    safety.validate_wsl_host(bad_wsl)

        self.assertEqual(
            safety.validate_wsl_host({"distro": "Ubuntu", "python": "python3"}),
            ("Ubuntu", "python3"),
        )

        for bad_name in ("myhost\n", "my\nhost"):
            with self.subTest(bad_name=bad_name):
                with self.assertRaises(safety.UnsafeValue):
                    safety.check_host_name(bad_name)
        self.assertEqual(safety.check_host_name("myhost-1.local"), "myhost-1.local")

        self.assertIsNone(safety.PYTHON_BASENAME_RE.match("python3\n"))
        self.assertIsNotNone(safety.PYTHON_BASENAME_RE.match("python3.12"))

    def test_css_and_font_regexes_reject_newlines(self):
        self.assertIsNone(safety.COLOR_RE.match("#fff\n"))
        self.assertIsNone(safety.COLOR_RE.match("rgb(1, 2,\n3)"))
        self.assertIsNotNone(safety.COLOR_RE.match("rgb(1, 2, 3)"))

        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            out = safety.sanitize_branding(
                {
                    "font_display": "Inter\n",
                    "font_body": "Arial\n",
                    "font_mono": "Menlo\n",
                    "light": {"bg\n": "#fff", "ink": "#111\n", "line": "1px\nsolid"},
                    "dark": {"surface": "#222"},
                }
            )
        self.assertNotIn("font_display", out)
        self.assertNotIn("font_body", out)
        self.assertNotIn("font_mono", out)
        self.assertNotIn("light", out)
        self.assertEqual(out.get("dark"), {"surface": "#222"})
        self.assertEqual(len(out["_warnings"]), 6)

    def test_safe_relative_rejects_drive_prefixes_and_control_chars(self):
        for bad in ("C:/foo", "C:\\foo", "C:", "d:bar/baz", "../escape", "a/b\nc", "a/b\x00c", "", "///", "."):
            with self.subTest(bad=bad):
                with self.assertRaises(safety.UnsafeValue):
                    safety.safe_relative(bad)

        self.assertEqual(safety.safe_relative("/home/u/.codex/s.jsonl"), "home/u/.codex/s.jsonl")
        self.assertEqual(safety.safe_relative("C/Users/x/.codex/s.jsonl"), "C/Users/x/.codex/s.jsonl")
        self.assertEqual(safety.safe_relative("a/2026:01/log.jsonl"), "a/2026:01/log.jsonl")


if __name__ == "__main__":
    unittest.main()
