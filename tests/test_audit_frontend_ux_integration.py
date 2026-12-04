"""Test de integración que ejecuta la suite determinista completa de FrontendUXAuditor en theia-landing."""
import sys
from pathlib import Path


def test_frontend_ux_auditor_zero_errors():
    skill_script_dir = Path(__file__).resolve().parent.parent / ".agents" / "skills" / "frontend-ux-review" / "scripts"
    sys.path.insert(0, str(skill_script_dir))
    from audit_frontend_ux import FrontendUXAuditor

    repo_dir = Path(__file__).resolve().parent.parent
    auditor = FrontendUXAuditor(repo_dir)
    auditor.run()

    import importlib.util
    spec = importlib.util.spec_from_file_location("audit_unificacion", repo_dir / "tools/audit-unificacion.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    stub_files = tuple(mod.STUB_DESTINATIONS.keys())
    active_errors = [e for e in auditor.errors if not any(f" {sf}:" in e or e.startswith(sf) for sf in stub_files)]
    assert len(active_errors) == 0, f"FrontendUXAuditor encontró {len(active_errors)} errores en páginas activas: {active_errors}"
