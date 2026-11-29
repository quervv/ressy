from __future__ import annotations

from pathlib import Path

from ressy import install


def _setup(tmp_path, monkeypatch, run_values: dict[str, str], with_host: bool = True):
    folder = tmp_path / "Ressy"
    (folder / "app" / "ressy").mkdir(parents=True)
    (folder / "pythonw.exe").write_bytes(b"")
    if with_host:
        (folder / install.APP_EXE).write_bytes(b"")
    menu, desk = tmp_path / "menu", tmp_path / "desk"
    menu.mkdir()
    desk.mkdir()
    for name in ("Ressy.lnk", "Disinstalla Ressy.lnk"):
        (menu / name).write_bytes(b"old")
    (desk / "Ressy.lnk").write_bytes(b"old")
    monkeypatch.setattr(install, "start_menu_dir", lambda: menu)
    monkeypatch.setattr(install, "desktop_dir", lambda: desk)
    runs = dict(run_values)
    monkeypatch.setattr(install, "_reg_get", lambda key, name: runs.get(name, ""))
    monkeypatch.setattr(install, "set_run", lambda name, cmd: runs.__setitem__(name, cmd))
    made: list[tuple[Path, Path, str]] = []
    monkeypatch.setattr(install, "create_shortcut", lambda link, target, args="", desc="": made.append((link, target, args)))
    return folder, menu, desk, runs, made


def test_old_entries_move_to_the_native_host(tmp_path, monkeypatch):
    old = r'C:\x\pythonw.exe -m ressy --background'
    folder, menu, desk, runs, made = _setup(tmp_path, monkeypatch, {install.RUN_APP: old})
    install.use_native_host(folder)
    exe = folder / install.APP_EXE
    assert runs[install.RUN_APP].endswith("--background")
    assert "pythonw" not in runs[install.RUN_APP].lower() and str(exe) in runs[install.RUN_APP]
    assert install.RUN_SERVER not in runs
    assert sorted((link.name, args) for link, _, args in made) == [
        ("Disinstalla Ressy.lnk", "--uninstall"), ("Ressy.lnk", ""), ("Ressy.lnk", ""),
    ]
    assert all(target == exe for _, target, _ in made)


def test_nothing_changes_without_the_host(tmp_path, monkeypatch):
    old = r'C:\x\pythonw.exe -m ressy --background'
    folder, _, _, runs, made = _setup(tmp_path, monkeypatch, {install.RUN_APP: old}, with_host=False)
    install.use_native_host(folder)
    assert runs[install.RUN_APP] == old and made == []


def test_entries_already_on_the_host_stay(tmp_path, monkeypatch):
    current = r'"C:\x\Ressy.exe" --background'
    folder, _, _, runs, _ = _setup(tmp_path, monkeypatch, {install.RUN_APP: current})
    install.use_native_host(folder)
    assert runs[install.RUN_APP] == current
