"""Prepare and compare refinement evidence without changing the production config."""
from pathlib import Path
from contextlib import contextmanager
import pandas as pd
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.results.atomic_exports import write_json
from .policy import effective_optimization
from .reference import seal_reference,verify_reference_data


def bind_refinement(refinement,prepared,cfg,closure):
    reference=seal_reference(refinement["reference_run"],prepared,cfg,closure)
    code={p.name:file_sha256(p) for p in sorted(Path(__file__).parent.glob("*.py"))}
    return {"reference":reference,"policy":refinement["policy"],"code_sha256":canonical_json_hash(code)}


def prepare_refinement(context,refinement,data,manifest_path,optimization):
    verify_reference_data(refinement["reference"],pd.read_csv(manifest_path),data)
    write_json(context.manifests/"refinement_reference.json",refinement)
    write_json(context.manifests/"refinement_effective_optimization.json",optimization)
    context.tracker.attach_summary(run_kind="fine_tuning",reference_run=refinement["reference"]["run_id"])
    print(f"  Referencia fija  : {refinement['reference']['run_id']}")
    print("  Objetivo interno : AUC + AP lift - penalización GAP - variabilidad; sin pruning")
    print("  Calibración      : raw vs sigmoid espacial, únicamente dentro de TRAIN")
    print("  Comparación      : mismos casos, folds y umbrales de la ejecución anterior",flush=True)


def refine_options(optimization,refinement):
    return effective_optimization(optimization,refinement["policy"])


def compare(context,refinement,data,manifest_path,candidates,cfg):
    from .comparison import compare_refinement
    report=compare_refinement(context,refinement["reference"],pd.read_csv(manifest_path),data,candidates,
        refinement["policy"],int(cfg["training"]["frozen_expected_rows"]))
    winner=next(d for d in report["decisions"] if d["algorithm"]==report["winner"])
    context.tracker.attach_summary(refinement_decision=winner["recommendation"],refinement_checks=winner["checks"])
    print("\nCIERRE PAREADO | FINE-TUNING M2")
    for d in report["decisions"]:
        print(f"  {d['algorithm']}: {d['recommendation']} | metas {sum(v for k,v in d['checks'].items() if k.endswith('_goal'))}/3")
    return report

@contextmanager
def refinement_state_guard(context):
    from lithiumscope.core.states import RunState
    try:
        yield
    except KeyboardInterrupt:
        context.tracker.set_state(RunState.CANCELLED,reason="Refinement interrupted")
        raise
    except Exception as exc:
        context.tracker.set_state(RunState.PARTIAL,reason=f"{type(exc).__name__}: {exc}")
        raise
