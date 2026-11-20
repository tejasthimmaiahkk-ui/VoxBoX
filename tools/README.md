# Tools

Scripts that generate the project's figures and documents. None of them is needed to build or run
the app.

| Folder / file | What it builds | Run |
| --- | --- | --- |
| `diagrams/gv_struct.py`, `gv_behav.py` | Print-quality architecture, DFD, ER, UML and algorithm diagrams (Graphviz) | `python gv_struct.py` / `python gv_behav.py` (needs Graphviz `dot`) |
| `diagrams/print_dsl.py` | Sequence diagram, test-strategy figure, timeline (Pillow) | `python print_dsl.py` |
| `diagrams/d*.py`, `dsl.py` | Earlier Pillow diagrams (`docs/diagrams/fig-*.png`) | `python d2_arch.py` etc. |
| `report-college/` | College-format report builder | `python build_report.py` |
| `report-generator/` | Earlier long-form report generator (Node, `docx`) | see its README |
| `deck/` | Review and screening slide decks (Node, `pptxgenjs`) | `node build_deck.js` |
| `create_review_paper.py`, `create_confluence_paper.py` | CONFLUENCE 2026 paper drafts | `python create_review_paper.py` |

Outputs go to `docs/diagrams/print/` (diagrams) and `report/` (documents).
