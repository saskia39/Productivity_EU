"""Tasks for compiling the paper."""

import shutil
import subprocess
from pathlib import Path

import pytask

from saskia_epp_project.config import DOCUMENTS, ROOT

for fmt, produces in {
    "pdf": ROOT / "paper.pdf",
    "html": ROOT / "_build" / "html" / "index.html",
}.items():

    @pytask.task(id=f"paper-{fmt}")
    def task_compile_paper(
        paper_md: Path = DOCUMENTS / "paper.md",
        myst_yml: Path = ROOT / "myst.yml",
        refs: Path = DOCUMENTS / "refs.bib",
        fig_snapshot: Path = DOCUMENTS / "public" / "snapshot_de_2024_work_time.png",
        figure_snapshot_2: Path = DOCUMENTS
        / "public"
        / "snapshot_de_2024_labor_status.png",
        fig_hours: Path = DOCUMENTS / "public" / "eu_pt_vs_usual_hours_2024.png",
        fig_changes: Path = DOCUMENTS / "public" / "eu_dpt_vs_dprod_2009_2024.png",
        fig_panel: Path = DOCUMENTS / "public" / "eu_2024_panel.png",
        table: Path = DOCUMENTS / "tables" / "pt_estimation_results.md",
        produces: Path = produces,
    ) -> None:
        """Compile the paper from MyST Markdown using Jupyter Book 2.0."""
        fmt = produces.suffix.lstrip(".")
        subprocess.run(
            ("jupyter", "book", "build", f"--{fmt}"),
            check=True,
            cwd=ROOT.absolute(),
        )
        if fmt == "pdf":
            build_pdf = ROOT / "_build" / "exports" / "paper.pdf"
            shutil.copy(build_pdf, produces)
