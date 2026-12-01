from pathlib import Path
from types import SimpleNamespace

from lithiumscope.experiments.generalization.targeted_m2 import console,runner
from lithiumscope.experiments.generalization.targeted_m2.fit import Arm
from lithiumscope.core.hashing import file_sha256


def test_console_aggregates_three_folds_without_repeated_context(capsys):
    display=console.TreatmentConsole(3)
    for i,auc in enumerate((.6,.7,.8),1):
        display.fit(Arm(),SimpleNamespace(inner=i),
                    {"inner_fold":i,"state":"ok","roc_auc":auc,"ap":.4,
                     "auc_gap":.2,"elapsed_seconds":1.})
    text=capsys.readouterr().out
    assert text.count("reference__v4")==1
    assert "0.7000" in text and "0.4000" in text and "+0.2000" in text
    assert "3/3" in text
    assert "00:00:03" in text


def test_console_displays_failures_without_fabricated_averages(capsys):
    display=console.TreatmentConsole(3)
    for i in range(1,4):
        display.fit(Arm(),SimpleNamespace(inner=i),
                    {"inner_fold":i,"state":"failed","reason":"backend error"})
    text=capsys.readouterr().out
    assert "0/3" in text and "N/D" in text
    assert text.count("backend error")==3


def test_presentation_only_change_preserves_exact_previous_runner_identity(tmp_path):
    path=Path(runner.__file__)
    assert console.scientific_runner_hash(path) in {"4639aa2dcf09ca91245507d800daaadc4d4aca07136d16c6a034da43536d89c9","4f28b3dec2a54c922b97916861f1138eddabb19f426c1526cf14447ff2674f88"}
    changed=tmp_path/"runner.py"
    changed.write_bytes(path.read_bytes()+b"\n# changed\n")
    assert console.scientific_runner_hash(changed)==file_sha256(changed)
