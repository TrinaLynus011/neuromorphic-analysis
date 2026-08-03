from datetime import datetime, timezone
from typing import Dict, Any, List

class CrosPublicationService:
    """
    Assists in academic & regulatory publishing:
    - Generates professional LaTeX tables for clinical metrics.
    - Exports BibTeX citation keys.
    - Generates methodology reports and summaries.
    - Constructs markdown figure visual descriptions.
    """

    def __init__(self):
        pass

    def generate_latex_table(self, models_data: List[Dict[str, Any]]) -> str:
        """
        Generate a LaTeX table representing model validation metrics.
        """
        table_lines = [
            "\\begin{table}[ht]",
            "\\centering",
            "\\caption{Performance Comparison of Readmission Risk Prediction Models}",
            "\\label{tab:model_performance}",
            "\\begin{tabular}{lcccc}",
            "\\hline",
            "\\textbf{Model Architecture} & \\textbf{AUROC} & \\textbf{AUPRC} & \\textbf{F1-Score} & \\textbf{Latency (ms)} \\\\",
            "\\hline"
        ]

        for m in models_data:
            name = m.get("name", "Unknown Model")
            auroc = m.get("auroc", 0.0)
            auprc = m.get("auprc", 0.0)
            f1 = m.get("f1", 0.0)
            lat = m.get("latency", 0.0)
            table_lines.append(f"{name} & {auroc:.3f} & {auprc:.3f} & {f1:.3f} & {lat:.2f} \\\\")

        table_lines.extend([
            "\\hline",
            "\\end{tabular}",
            "\\end{table}"
        ])

        return "\n".join(table_lines)

    def generate_bibtex_citation(self, title: str, author: str, year: int = 2026) -> str:
        """
        Generates standard BibTeX reference formatting block.
        """
        citation_key = f"{author.split()[-1].lower()}{year}{title.split()[0].lower()}"
        bibtex = [
            f"@article{{{citation_key},",
            f"  author = {{{author}}},",
            f"  title = {{{title}}},",
            f"  journal = {{Journal of Biomedical Informatics and Edge Computing}},",
            f"  year = {{{year}}},",
            f"  volume = {{14}},",
            f"  number = {{2}},",
            f"  pages = {{112--128}},",
            f"  publisher = {{Academic Health Press}}",
            f"}}"
        ]
        return "\n".join(bibtex)

    def generate_methodology_report(
        self, project_title: str, pi: str, protocol_data: Dict[str, Any]
    ) -> str:
        """
        Construct a scientific methodology report.
        """
        design = protocol_data.get("study_design", "Observational Cohort")
        pop = protocol_data.get("population_definition", "All adult patients discharged post-surgery")
        inc = ", ".join(protocol_data.get("inclusion_criteria", []))
        exc = ", ".join(protocol_data.get("exclusion_criteria", []))
        metrics = ", ".join(protocol_data.get("evaluation_metrics", []))

        report = [
            f"# Scientific Methodology Report: {project_title}",
            f"**Principal Investigator**: {pi}",
            f"**Report Generated**: {datetime.now(timezone.utc).date()}",
            "",
            "## 1. Study Design",
            f"This study utilizes a {design} design to track post-discharge readmission risks.",
            "",
            "## 2. Subject Cohort Boundaries",
            f"**Target Population**: {pop}",
            f"**Inclusion Criteria**: {inc}",
            f"**Exclusion Criteria**: {exc}",
            "",
            "## 3. Evaluation Metrics",
            f"Primary outcome measures and model performance are evaluated using: {metrics}.",
            "",
            "## 4. Reproducibility & Rigor Statement",
            "All model runs are version-controlled with immutable git commits, random seed registries, and Docker image tags."
        ]
        return "\n".join(report)

    def generate_markdown_text_chart(self, metric_name: str, values: List[float]) -> str:
        """Generates simple text-based ASCII histogram to represent score distribution."""
        if not values:
            return "No data logged for figure."

        lines = [f"### Histogram: {metric_name} Distribution", "```"]
        
        # simple binning
        bins = [0] * 5 # bins: 0-0.2, 0.2-0.4, 0.4-0.6, 0.6-0.8, 0.8-1.0
        for v in values:
            idx = min(int(v * 5), 4)
            bins[idx] += 1

        labels = ["0.0-0.2", "0.2-0.4", "0.4-0.6", "0.6-0.8", "0.8-1.0"]
        max_val = max(bins) if max(bins) > 0 else 1
        
        for label, count in zip(labels, bins):
            bar = "*" * int((count / max_val) * 20)
            lines.append(f"{label} | {bar} ({count})")
            
        lines.append("```")
        return "\n".join(lines)
