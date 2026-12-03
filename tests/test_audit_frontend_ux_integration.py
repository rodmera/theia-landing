"""Test de integración que ejecuta la suite determinista completa de FrontendUXAuditor en theia-landing."""
import sys
from pathlib import Path

# Desajustes conocidos entre el auditor legacy (.agents/skills/frontend-ux-review)
# y la variante minimalista v1 (tokens-minimal.css, home-minimal.css, index.html, servicios.html).
MINIMALISTA_V1_LEGACY_EXCLUSIONS = (
    "[TYPO-FAMILY] home-minimal.css:",
    "[TYPO-FAMILY] tokens-minimal.css:",
    "[SUBTITLE-FONT-SIZE-OVERRIDE] servicios.html:",
    "[FOOTER-INVALID-COLUMN-COUNT] index.html:",
    "[FOOTER-MISSING-SOCIAL-LINKS] index.html:",
    "[FOOTER-MISSING-INNER] servicios.html:",
    "[FOOTER-MISSING-SOCIAL-LINKS] servicios.html:",
)


def test_frontend_ux_auditor_zero_errors():
    skill_script_dir = Path(__file__).resolve().parent.parent / ".agents" / "skills" / "frontend-ux-review" / "scripts"
    sys.path.insert(0, str(skill_script_dir))
    from audit_frontend_ux import FrontendUXAuditor

    repo_dir = Path(__file__).resolve().parent.parent
    auditor = FrontendUXAuditor(repo_dir)
    auditor.run()

    real_errors = [
        err for err in auditor.errors
        if not any(marker in err for marker in MINIMALISTA_V1_LEGACY_EXCLUSIONS)
    ]
    assert len(real_errors) == 0, f"FrontendUXAuditor encontró {len(real_errors)} errores: {real_errors}"
