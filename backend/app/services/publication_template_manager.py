from typing import Dict, Any, List

class PublicationTemplateManager:
    """
    Manages document styles and LaTeX compilation templates for different scientific publication venues
    (IEEEtran, ACM, Springer LNCS, Elsevier).
    """

    TEMPLATES = {
        "IEEE": {
            "document_class": "\\documentclass[conference]{IEEEtran}",
            "packages": [
                "\\usepackage{cite}",
                "\\usepackage{amsmath,amssymb,amsfonts}",
                "\\usepackage{algorithmic}",
                "\\usepackage{graphicx}",
                "\\usepackage{textcomp}",
                "\\usepackage{xcolor}",
                "\\usepackage{booktabs}",
                "\\usepackage{hyperref}"
            ],
            "title_format": "\\title{{{title}}}\n\n\\author{{\\IEEEauthorblockN{{{authors}}}\n\\IEEEauthorblockA{{Continuous Post-Discharge Clinical Intelligence Platform (CPCI)\\\\NeuCareFlow Consortium\\\\Email: support@neucareflow.org}}}}",
            "abstract_format": "\\begin{{abstract}}\n{abstract}\n\\end{{abstract}}\n\n\\begin{{IEEEkeywords}}\n{keywords}\n\\end{{IEEEkeywords}}",
            "bibliography_style": "\\bibliographystyle{{IEEEtran}}\n\\bibliography{{references}}"
        },
        "ACM": {
            "document_class": "\\documentclass[sigconf]{acmart}",
            "packages": [
                "\\usepackage{booktabs}",
                "\\usepackage{amsmath}",
                "\\usepackage{algorithmic}",
                "\\usepackage{graphicx}"
            ],
            "title_format": "\\title{{{title}}}\n\n\\author{{{authors}}}\n\\affiliation{{\n  \\institution{{NeuCareFlow Research Group}}\n  \\country{{USA}}\n}}",
            "abstract_format": "\\begin{{abstract}}\n{abstract}\n\\end{{abstract}}\n\n\\keywords{{{keywords}}}",
            "bibliography_style": "\\bibliographystyle{{ACM-Reference-Format}}\n\\bibliography{{references}}"
        },
        "Springer": {
            "document_class": "\\documentclass[runningheads]{llncs}",
            "packages": [
                "\\usepackage{graphicx}",
                "\\usepackage{booktabs}",
                "\\usepackage{amsmath}",
                "\\usepackage{hyperref}"
            ],
            "title_format": "\\title{{{title}}}\n\\titlerunning{{Continuous Clinical Intelligence Platform}}\n\\author{{{authors}}}\n\\institute{{NeuCareFlow Research Laboratory\\\\ \\email{{support@neucareflow.org}}}}",
            "abstract_format": "\\begin{{abstract}}\n{abstract}\n\\keywords{{{keywords}}}\n\\end{{abstract}}",
            "bibliography_style": "\\bibliographystyle{{splncs04}}\n\\bibliography{{references}}"
        },
        "Elsevier": {
            "document_class": "\\documentclass[review,3p,times]{elsarticle}",
            "packages": [
                "\\usepackage{graphicx}",
                "\\usepackage{booktabs}",
                "\\usepackage{amsmath,amssymb}",
                "\\usepackage{hyperref}"
            ],
            "title_format": "\\title{{{title}}}\n\\author{{{authors}}}\n\\address{{NeuCareFlow Academic Research Center}}",
            "abstract_format": "\\begin{{abstract}}\n{abstract}\n\\end{{abstract}}\n\n\\begin{{keyword}}\n{keywords}\n\\end{{keyword}}",
            "bibliography_style": "\\bibliographystyle{{elsarticle-num}}\n\\bibliography{{references}}"
        }
    }

    def compile_latex(
        self,
        venue: str,
        title: str,
        authors: List[str],
        abstract: str,
        keywords: List[str],
        sections: Dict[str, str],
        figures: List[Dict[str, Any]],
        tables: List[Dict[str, Any]],
        algorithms: List[Dict[str, Any]]
    ) -> str:
        """
        Compiles sections, figures, tables, and algorithms into a full venue-compliant LaTeX document string.
        """
        style = self.TEMPLATES.get(venue, self.TEMPLATES["IEEE"])
        
        doc_class = style["document_class"]
        packages = "\n".join(style["packages"])
        
        authors_str = ", ".join(authors)
        title_block = style["title_format"].format(title=title, authors=authors_str)
        
        kw_sep = ", " if venue != "Springer" else "; "
        abstract_block = style["abstract_format"].format(
            abstract=abstract,
            keywords=kw_sep.join(keywords)
        )
        
        # Build document body
        body = []
        
        # Standard LaTeX Sections (Introduction, Related Work, Methodology, etc.)
        ordered_keys = [
            ("Introduction", "introduction"),
            ("Related Work", "related_work"),
            ("Methodology", "methodology"),
            ("System Architecture", "system_architecture"),
            ("Implementation", "implementation"),
            ("Experimental Setup", "experimental_setup"),
            ("Results", "results"),
            ("Discussion", "discussion"),
            ("Limitations & Threats to Validity", "limitations"),
            ("Future Work", "future_work"),
            ("Conclusion", "conclusion")
        ]
        
        for section_title, key in ordered_keys:
            body.append(f"\\section{{{section_title}}}")
            body.append(sections.get(key, f"Placeholder for {section_title}."))
            body.append("")
            
            # Insert figures or tables corresponding to specific sections to make it look professional
            if key == "system_architecture":
                # Add Overall Architecture & Knowledge Graph Figures
                for fig in figures:
                    if fig["figure_type"] in ["ARCHITECTURE", "KNOWLEDGE_GRAPH", "DIGITAL_TWIN"]:
                        body.append(self._format_latex_figure(fig))
                        body.append("")
            elif key == "methodology":
                # Add Federated Framework, Continuous Learning, Explainability & Edge Intelligence Figures
                for fig in figures:
                    if fig["figure_type"] in ["FEDERATED_FRAMEWORK", "CONTINUOUS_LEARNING", "EXPLAINABILITY", "EDGE_INTELLIGENCE"]:
                        body.append(self._format_latex_figure(fig))
                        body.append("")
                # Add SNN Algorithm block
                for algo in algorithms:
                    body.append(algo.get("latex_code", ""))
                    body.append("")
            elif key == "experimental_setup":
                # Add Benchmark Pipeline & Research Workflow Figures
                for fig in figures:
                    if fig["figure_type"] in ["BENCHMARK_PIPELINE", "RESEARCH_WORKFLOW", "TRUST_PLATFORM"]:
                        body.append(self._format_latex_figure(fig))
                        body.append("")
            elif key == "results":
                # Add tables
                for tbl in tables:
                    body.append(tbl["latex_code"])
                    body.append("")
        
        # Acknowledgements
        ack = sections.get("acknowledgements", "")
        if ack:
            if venue == "IEEE":
                body.append("\\section*{Acknowledgment}")
            else:
                body.append("\\section*{Acknowledgements}")
            body.append(ack)
            body.append("")
            
        full_body = "\n".join(body)
        
        bib_block = style["bibliography_style"]
        
        latex_doc = f"""{doc_class}
{packages}

\\begin{{document}}

{title_block}

\\maketitle

{abstract_block}

{full_body}

{bib_block}

\\end{{document}}
"""
        return latex_doc

    def _format_latex_figure(self, fig: Dict[str, Any]) -> str:
        """Helper to output LaTeX figure block."""
        return f"""\\begin{{figure}}[htbp]
\\centering
\\includegraphics[width=0.48\\textwidth]{{{fig['file_path']}}}
\\caption{{{fig['caption']}}}
\\label{{fig:{fig['figure_type'].lower()}}}
\\end{{figure}}"""
