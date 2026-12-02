from pathlib import Path
from types import SimpleNamespace
import json

from lithiumscope.cli.diagnostics import scientific_lab_command as lab
from lithiumscope.tools.inspection import health


def test_lab_menu_has_exact_dispatch_and_cancel(monkeypatch, capsys):
    calls = []
    choices = iter(["1", "2", "3", "4", "0"])
    monkeypatch.setattr(lab, "choose", lambda *_: next(choices))
    monkeypatch.setattr(lab, "clear_screen", lambda: None)
    monkeypatch.setattr(lab, "pause", lambda: None)
    for name in ("_eda_menu", "_preparation_menu", "_validation_menu", "_health"):
        monkeypatch.setattr(lab, name, lambda n=name: calls.append(n))
    lab.run()
    assert calls == ["_eda_menu", "_preparation_menu", "_validation_menu", "_health"]
    out = capsys.readouterr().out
    assert "1. Análisis exploratorio" in out
    assert "2. Preparación y tratamiento de datos" in out
    assert "3. Ejecución de tests y simulaciones" in out
    assert "4. Salud y diagnóstico del entorno" in out
    assert "4. Evidencias de desarrollo" not in out
    assert "5. Optimización científica" not in out


def test_eda_both_preserves_partial_results(monkeypatch, capsys, tmp_path):
    from lithiumscope.results import eda_verification
    monkeypatch.setattr(eda_verification,"RESULTS_DIR",tmp_path)
    calls = []
    monkeypatch.setattr(lab, "choose", lambda *_: "3")
    def first():
        calls.append("m1")
        raise FileNotFoundError("missing input")
    monkeypatch.setattr(lab, "_run_eda_m1", first)
    monkeypatch.setattr(lab, "_run_eda_m2", lambda: calls.append("m2") or Path("output"))
    lab._eda_menu()
    assert calls == ["m1", "m2"]
    out = capsys.readouterr().out
    assert "BLOQUEADO" in out and "PARCIAL" in out


def test_health_audit_does_not_modify_workspace(tmp_path, monkeypatch):
    source = tmp_path / "workspace"
    (source / "src").mkdir(parents=True)
    (source / "src" / "big.py").write_text("x = 1\n" * 301)
    original = (source / "src" / "big.py").read_bytes()
    monkeypatch.setattr(health, "PROJECT_ROOT", source)
    monkeypatch.setattr(health, "CONFIG_DIR", source / "config")
    monkeypatch.setattr(health, "DATA_DIR", source / "data")
    monkeypatch.setattr(health, "MODELS_DIR", source / "models")
    monkeypatch.setattr(health, "LOGS_DIR", source / "logs")
    monkeypatch.setattr(health, "RESULTS_DIR", source / "results")
    output = tmp_path / "diagnostics"
    report = health.write_health_report(output)
    record = json.loads(report.read_text(encoding="utf-8"))
    assert record["mode"] == "read_only"
    assert record["architecture"]["files_over_300"][0]["path"] == "src/big.py"
    assert (source / "src" / "big.py").read_bytes() == original
    assert sorted(p.name for p in source.iterdir()) == ["src"]


def test_validation_menu_exact_dispatch_and_cancel(monkeypatch, capsys):
    calls = []
    options = iter(["1", "2", "3", "0"])
    def select(prompt, allowed):
        assert allowed == set("0123")
        return next(options)
    monkeypatch.setattr(lab, "choose", select)
    monkeypatch.setattr(lab, "clear_screen", lambda: None)
    for name in ("_run_tests", "_comparison_menu", "_treatment_menu"):
        monkeypatch.setattr(lab, name, lambda n=name: calls.append(n) or True)
    for _ in range(4):
        lab._validation_menu()
    assert calls == ["_run_tests", "_comparison_menu", "_treatment_menu"]
    out = capsys.readouterr().out
    assert "1. Validación del software\n2. Comparaciones de modelos\n3. Evaluación integral de tratamientos\n0. Volver" in out
    assert "Ejecutar todo" not in out and "OASIS" not in out


def test_comparison_menu_selects_only_requested_model(monkeypatch):
    from lithiumscope.cli.diagnostics import model_comparison_command
    monkeypatch.setattr(lab, "choose", lambda *_: "2")
    monkeypatch.setattr(lab, "clear_screen", lambda: None)
    calls = []
    monkeypatch.setattr(model_comparison_command, "run", lambda groups: calls.append(groups) or True)
    assert lab._comparison_menu() is True
    assert calls == [("model_2",)]


def test_treatment_menu_m1_dispatch(monkeypatch):
    choices=iter(["1"])
    monkeypatch.setattr(lab,"choose",lambda *_: next(choices))
    calls=[]
    monkeypatch.setattr(lab,"clear_screen",lambda: calls.append("clear"))
    monkeypatch.setattr(lab,"_treatment_experiments",lambda **kw: calls.append(kw) or True)
    assert lab._treatment_menu() is True
    assert calls==["clear",{"groups":("model_1",)}]


def test_treatment_menu_both_selects_both(monkeypatch):
    monkeypatch.setattr(lab, "choose", lambda *_: "3")
    monkeypatch.setattr(lab, "clear_screen", lambda: None)
    calls = []
    monkeypatch.setattr(lab, "_treatment_experiments", lambda **kw: calls.append(kw) or True)
    assert lab._treatment_menu() is True
    assert calls == [{"groups": ("model_1", "model_2")}]


def test_validation_clears_screen_before_dispatch(monkeypatch):
    calls = []
    monkeypatch.setattr(lab, "choose", lambda *_: "1")
    monkeypatch.setattr(lab, "clear_screen", lambda: calls.append("clear"))
    monkeypatch.setattr(lab, "_run_tests", lambda: calls.append("tests") or True)
    lab._validation_menu()
    assert calls == ["clear", "tests"]


def test_targeted_m1_runs_approved_reference_without_extra_prompts(monkeypatch, tmp_path):
    from contextlib import nullcontext
    from lithiumscope.cli.diagnostics import m1_targeted_command as command
    from lithiumscope.experiments.model_1.protocols import evidence as protocol
    from lithiumscope.experiments.model_1.studies.balanced import runner
    from lithiumscope.core.logging import session

    calls = []
    reference = "training_20261125_115932_m0300_826123c1"
    monkeypatch.setattr(protocol, "available_runs", lambda: ["newer-unrelated", reference, "old"])
    monkeypatch.setattr(session, "run_log", lambda *args: nullcontext())
    def forbidden_input(*args):
        raise AssertionError("No additional input expected")
    monkeypatch.setattr("builtins.input", forbidden_input)
    (tmp_path/"manifest.json").write_text('{"state":"complete"}', encoding="utf-8")
    monkeypatch.setattr(runner, "run_balanced", lambda run_id: calls.append(run_id) or tmp_path)
    assert command.run() is True
    assert calls == [reference]
    monkeypatch.setattr(protocol, "available_runs", lambda: ["old"])
    assert command.run() is False
    assert calls == [reference]


def test_software_menu_executes_full_preflight_runner(monkeypatch, tmp_path):
    (tmp_path / "scripts/validation").mkdir(parents=True)
    (tmp_path / "scripts/validation/run_tests.py").write_text("pass")
    (tmp_path / "tests").mkdir()
    monkeypatch.setattr(lab, "PROJECT_ROOT", tmp_path)
    from lithiumscope.core.logging import session
    monkeypatch.setattr(session, "current_session_directory", lambda: tmp_path / "logs/sessions/test")
    captured = {}
    def run(command, **kwargs):
        captured.update(command=command, **kwargs)
        return SimpleNamespace(returncode=1)
    monkeypatch.setattr(lab.subprocess, "run", run)
    assert lab._run_tests() is False
    assert Path(captured["command"][1]).resolve() == tmp_path / "scripts/validation/run_tests.py"
    assert "--preflight" in captured["command"] and "--coverage" in captured["command"]
    assert "--continue-on-collection-errors" in captured["command"]
    assert captured["cwd"] == tmp_path


def test_integral_treatment_dispatch_uses_final_m1_and_bounded_m2(monkeypatch,tmp_path):
    from contextlib import nullcontext
    from lithiumscope.experiments.data_lab.closure import runner
    from lithiumscope.experiments.generalization import screen
    from lithiumscope.core.logging import session
    from lithiumscope.core import paths
    calls=[]
    monkeypatch.setattr(paths,"RESULTS_DIR",tmp_path)
    monkeypatch.setattr(session,"run_log",lambda *_:nullcontext())
    monkeypatch.setattr(lab,"_eda_source",lambda group:group)
    from lithiumscope.core.reproducibility.hashing import file_sha256

    runs = {
        "model_1": tmp_path / "model_1/data_preparation/closure/run_m1",
        "model_2": tmp_path / "model_2/experiments/generalization/screening/run_m2",
    }
    scopes = {"model_1": "M1_final_data_closure_development_only", "model_2": "development_only"}
    for group, directory in runs.items():
        directory.mkdir(parents=True)
        (directory / "manifest.json").write_text(
            json.dumps({"state": "complete", "scope": scopes[group]}), encoding="utf-8")
    monkeypatch.setattr(runner,"run",lambda source:calls.append(("new_m1",source)) or runs["model_1"])
    monkeypatch.setattr(screen,"run_screen",lambda group,source,**kw:calls.append((group,source,kw)) or runs[group])
    monkeypatch.setattr(lab,"choose",lambda *_: (_ for _ in ()).throw(AssertionError("extra prompt")))
    assert lab._treatment_experiments(groups=("model_1","model_2"))
    assert calls==[("new_m1","model_1"),("model_2","model_2",{})]
    for group, area in (("model_1", "closure"), ("model_2", "screening")):
        report = tmp_path / group / "data_preparation/verification/treatments" / area / "latest_complete.json"
        record = json.loads(report.read_text(encoding="utf-8"))
        assert record["model_group"] == group
        assert record["run"] == runs[group].relative_to(tmp_path).as_posix()
        assert record["files"]["manifest.json"] == file_sha256(runs[group] / "manifest.json")
        assert record["promotion"] is False
    assert not (tmp_path / "scientific_simulations").exists()



def test_verification_is_model_owned_and_preserves_latest_complete(tmp_path):
    from lithiumscope.results.eda_verification import write_verification

    records = {"M1": {"state": "COMPLETADO"}, "M2": {"state": "PARCIAL"}}
    paths = write_verification("PARCIAL", records, root=tmp_path, scope="descriptive_eda_only")
    assert paths["model_1"] == tmp_path / "model_1/eda/verification/latest_complete.json"
    assert paths["model_2"] == tmp_path / "model_2/eda/verification/latest_incomplete.json"
    assert set(json.loads(paths["model_1"].read_text())["models"]) == {"model_1"}
    original = paths["model_1"].read_bytes()
    failed = write_verification("ERROR", {"M1": {"state": "ERROR"}}, root=tmp_path,
                                scope="descriptive_eda_only")
    assert failed["model_1"].is_file() and paths["model_1"].read_bytes() == original
    write_verification("COMPLETADO", {"M1": {"state": "COMPLETADO"}}, root=tmp_path,
                       scope="descriptive_eda_only")
    assert not failed["model_1"].exists()
    assert not (tmp_path / "eda_verification").exists()
    prep = write_verification("COMPLETADO", {"model_2": {"state": "complete"}}, root=tmp_path,
                              scope="train_only_data_preparation")
    assert prep["model_2"] == tmp_path / "model_2/data_preparation/verification/latest_complete.json"
