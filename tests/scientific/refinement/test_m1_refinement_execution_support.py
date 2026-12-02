from contextlib import contextmanager
from types import SimpleNamespace

import pandas as pd
import pytest

from lithiumscope.model_1.fine_tuning.execution import execution_support as support


def test_fit_demand_counts_only_declared_fits():
    x = pd.DataFrame({"x": [1., 2., 3.]})
    schema = SimpleNamespace(categorical=[])
    demand = support.refinement_demand(x, schema, "random_forest", inner_fits=400, outer_fits=5)
    assert demand.planned_inner_fits_upper_bound == 400
    assert demand.planned_outer_fits == 5
    assert demand.workload().tasks == 1


def test_stage_closes_resource_scope_on_cancellation(monkeypatch, capsys):
    from lithiumscope.resources.allocation.policy import ResourcePlan
    calls = []

    @contextmanager
    def scope(demand):
        calls.append("enter")
        try:
            yield ResourcePlan(2, 1, 2, None, None, None)
        finally:
            calls.append("exit")

    monkeypatch.setattr(support, "fit_workload_scope", scope)
    with pytest.raises(KeyboardInterrupt):
        with support.refinement_stage(pd.DataFrame({"x": [1., 2.]}),
                                      SimpleNamespace(categorical=[]), "random_forest",
                                      stage="test", inner_fits=0, outer_fits=1):
            raise KeyboardInterrupt
    assert calls == ["enter", "exit"]
    assert "[INTERRUMPIDO]" in capsys.readouterr().out


def test_progress_distinguishes_terminal_trials(capsys):
    support.trial_progress("random_forest", 1, 3, 16, protocol="ESPACIAL")
    assert "trials terminados 3/16" in capsys.readouterr().out
    with pytest.raises(ValueError):
        support.trial_progress("random_forest", 1, 17, 16, protocol="ESPACIAL")
