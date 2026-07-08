import json


class TestLoadJson:
    def test_reads_valid_json(self, running_apps, tmp_path):
        path = tmp_path / "data.json"
        path.write_text(json.dumps({"a": 1, "b": "two"}), encoding="utf-8")
        assert running_apps.load_json(str(path)) == {"a": 1, "b": "two"}

    def test_missing_file_returns_empty_dict(self, running_apps, tmp_path):
        path = tmp_path / "nope.json"
        assert running_apps.load_json(str(path)) == {}

    def test_invalid_json_returns_empty_dict(self, running_apps, tmp_path):
        path = tmp_path / "bad.json"
        path.write_text("{not valid json", encoding="utf-8")
        assert running_apps.load_json(str(path)) == {}


class TestSaveJson:
    def test_writes_json_and_is_round_trippable(self, running_apps, tmp_path):
        path = tmp_path / "out.json"
        data = {"x": [1, 2, 3], "y": "z"}
        running_apps.save_json(str(path), data)
        assert json.loads(path.read_text(encoding="utf-8")) == data

    def test_creates_missing_parent_directories(self, running_apps, tmp_path):
        path = tmp_path / "nested" / "deep" / "out.json"
        running_apps.save_json(str(path), {"ok": True})
        assert path.exists()
        assert json.loads(path.read_text(encoding="utf-8")) == {"ok": True}

    def test_swallows_errors_without_raising(self, running_apps, tmp_path):
        # A directory path cannot be opened for writing as a file.
        running_apps.save_json(str(tmp_path), {"a": 1})


class TestParseDesktopFiles:
    def _write_desktop(self, directory, filename, contents):
        directory.mkdir(parents=True, exist_ok=True)
        (directory / filename).write_text(contents, encoding="utf-8")

    def test_parses_fields_and_indexes_by_keys(
        self, running_apps, tmp_path, monkeypatch
    ):
        apps_dir = tmp_path / "apps"
        self._write_desktop(
            apps_dir,
            "firefox.desktop",
            "\n".join(
                [
                    "[Desktop Entry]",
                    "Name=Firefox",
                    "Icon=firefox-icon",
                    "StartupWMClass=Navigator.firefox",
                    "Exec=/usr/lib/firefox/firefox %u",
                ]
            ),
        )
        monkeypatch.setattr(
            running_apps.glob,
            "glob",
            lambda pattern: [str(apps_dir / "firefox.desktop")],
        )

        apps = running_apps.parse_desktop_files()

        expected = {
            "name": "Firefox",
            "icon": "firefox-icon",
            "wm_class": "Navigator.firefox",
            "exec": "firefox",
        }
        assert apps["navigator.firefox"] == expected
        assert apps["firefox"] == expected  # exec_name key
        assert apps["firefox"]["exec"] == "firefox"

    def test_handles_entry_without_wm_class_or_exec(
        self, running_apps, tmp_path, monkeypatch
    ):
        apps_dir = tmp_path / "apps"
        self._write_desktop(
            apps_dir,
            "plainapp.desktop",
            "\n".join(["[Desktop Entry]", "Name=Plain App", "Icon=plain"]),
        )
        monkeypatch.setattr(
            running_apps.glob,
            "glob",
            lambda pattern: [str(apps_dir / "plainapp.desktop")],
        )

        apps = running_apps.parse_desktop_files()

        assert "plainapp" in apps
        assert apps["plainapp"]["name"] == "Plain App"
        assert apps["plainapp"]["wm_class"] == ""

    def test_no_desktop_files_returns_empty(
        self, running_apps, monkeypatch
    ):
        monkeypatch.setattr(running_apps.glob, "glob", lambda pattern: [])
        assert running_apps.parse_desktop_files() == {}

    def test_unreadable_file_is_skipped(self, running_apps, monkeypatch):
        monkeypatch.setattr(
            running_apps.glob, "glob", lambda pattern: ["/does/not/matter.desktop"]
        )

        def _boom(*a, **k):
            raise IOError("cannot read")

        monkeypatch.setattr("builtins.open", _boom)
        assert running_apps.parse_desktop_files() == {}


class TestGetAppsCache:
    def test_returns_existing_cache_without_parsing(
        self, running_apps, monkeypatch
    ):
        monkeypatch.setattr(
            running_apps, "load_json", lambda path: {"kitty": {"name": "Kitty"}}
        )

        def _fail():
            raise AssertionError("parse_desktop_files should not be called")

        monkeypatch.setattr(running_apps, "parse_desktop_files", _fail)
        saved = {}
        monkeypatch.setattr(
            running_apps, "save_json", lambda p, d: saved.update({p: d})
        )

        result = running_apps.get_apps_cache()

        assert result == {"kitty": {"name": "Kitty"}}
        assert saved == {}

    def test_builds_and_saves_cache_when_empty(
        self, running_apps, monkeypatch
    ):
        monkeypatch.setattr(running_apps, "load_json", lambda path: {})
        parsed = {"firefox": {"name": "Firefox"}}
        monkeypatch.setattr(running_apps, "parse_desktop_files", lambda: parsed)
        saved = {}
        monkeypatch.setattr(
            running_apps, "save_json", lambda p, d: saved.update({p: d})
        )

        result = running_apps.get_apps_cache()

        assert result == parsed
        assert saved == {running_apps.CACHE_FILE: parsed}


class TestResolveApp:
    def test_direct_class_match(self, running_apps):
        cache = {"navigator.firefox": {"name": "Firefox", "exec": "firefox"}}
        assert running_apps.resolve_app("Navigator.firefox", cache) == cache[
            "navigator.firefox"
        ]

    def test_matches_on_class_part(self, running_apps):
        cache = {"code": {"name": "VS Code", "exec": "code"}}
        assert running_apps.resolve_app("Code.Code", cache) == cache["code"]

    def test_fallback_multi_part_uses_last_segment(self, running_apps):
        result = running_apps.resolve_app("org.example.MyApp", {})
        assert result == {
            "name": "MyApp",
            "icon": "",
            "wm_class": "org.example.MyApp",
            "exec": "org",
        }

    def test_fallback_single_part_capitalizes(self, running_apps):
        result = running_apps.resolve_app("gimp", {})
        assert result["name"] == "Gimp"
        assert result["exec"] == "gimp"
        assert result["wm_class"] == "gimp"


class TestGetRunningWindows:
    def _fake_output(self, running_apps, monkeypatch, text):
        monkeypatch.setattr(
            running_apps.subprocess,
            "check_output",
            lambda *a, **k: text.encode("utf-8"),
        )

    def test_returns_empty_on_subprocess_error(
        self, running_apps, monkeypatch
    ):
        def _boom(*a, **k):
            raise OSError("wmctrl missing")

        monkeypatch.setattr(running_apps.subprocess, "check_output", _boom)
        assert running_apps.get_running_windows() == []

    def test_parses_and_filters_windows(self, running_apps, monkeypatch):
        lines = "\n".join(
            [
                "0x01 0 gedit.Gedit host Text Editor",
                "0x02 0 kitty.kitty host Terminal",  # pinned -> filtered
                "0x03 0 N/A host No Class",  # N/A -> filtered
                "0x04 0",  # too few parts -> skipped
            ]
        )
        self._fake_output(running_apps, monkeypatch, lines)

        windows = running_apps.get_running_windows()

        assert windows == [{"id": "0x01", "class": "gedit.Gedit"}]

    def test_empty_output_returns_empty_list(
        self, running_apps, monkeypatch
    ):
        self._fake_output(running_apps, monkeypatch, "   \n")
        assert running_apps.get_running_windows() == []
