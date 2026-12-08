"""Build REPORT.docx from REPORT.md (figures included).  Run:  python report/build.py

Uses pandoc through the pypandoc-binary package (pip install pypandoc_binary), so nothing else
needs installing. Edit REPORT.md, then run this again.
"""

from pathlib import Path

import pypandoc

HERE = Path(__file__).resolve().parent
FIGURES = HERE.parent / "ml-ids" / "figures"

pypandoc.convert_file(
    str(HERE / "REPORT.md"), "docx", outputfile=str(HERE / "REPORT.docx"),
    extra_args=["--toc", f"--resource-path={HERE}:{FIGURES}", "--number-sections"],
)
print("wrote", HERE / "REPORT.docx")
