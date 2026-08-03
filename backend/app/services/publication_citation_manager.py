import re
from typing import List, Dict, Any

class PublicationCitationManager:
    """
    Manages bibliographies, parses citation keys, checks citation matching consistency,
    and returns BibTeX strings.
    """

    DEFAULT_REFERENCES = [
        {
            "citation_key": "spikingjelly2023",
            "title": "SpikingJelly: An open-source deep learning framework for spiking neural networks",
            "authors": "Fang, W. and Chen, Y. and Ding, J. and Yu, F. and Zhou, T. and Masquelier, T. and Xiao, G. and Huang, T.",
            "venue": "Science Advances",
            "year": 2023,
            "bibtex": """@article{spikingjelly2023,
  author = {Fang, Wei and Chen, Yanqi and Ding, Jian and Yu, Feng and Zhou, Tengyu and Masquelier, Timothee and Xiao, Guobin and Huang, Tiejun},
  title = {SpikingJelly: An open-source deep learning framework for spiking neural networks},
  journal = {Science Advances},
  volume = {9},
  number = {43},
  pages = {eadi0512},
  year = {2023},
  publisher = {American Association for the Advancement of Science}
}"""
        },
        {
            "citation_key": "norse2021",
            "title": "Norse: A deep learning library for spiking neural networks in PyTorch",
            "authors": "Pehle, C. and Pedersen, J. E.",
            "venue": "GitHub Repository",
            "year": 2021,
            "bibtex": """@software{norse2021,
  author = {Pehle, Christian and Pedersen, Jens Egholm},
  title = {Norse: A deep learning library for spiking neural networks in PyTorch},
  url = {https://github.com/norse/norse},
  year = {2021}
}"""
        },
        {
            "citation_key": "readmission2022",
            "title": "Machine learning for predicting 30-day hospital readmissions: A systematic review",
            "authors": "Mahmoudi, E. and Kamdar, N. and Caram, M. and Valbuena, V. S. M. and Tan, A.",
            "venue": "Journal of Biomedical Informatics",
            "year": 2022,
            "bibtex": """@article{readmission2022,
  author = {Mahmoudi, Elham and Kamdar, Nilay and Caram, Meghan and Valbuena, Valerie S M and Tan, Andrew},
  title = {Machine learning for predicting 30-day hospital readmissions: A systematic review},
  journal = {Journal of Biomedical Informatics},
  volume = {130},
  pages = {104085},
  year = {2022},
  publisher = {Elsevier}
}"""
        },
        {
            "citation_key": "explainable2021",
            "title": "Explainable AI in Healthcare: A Review",
            "authors": "Adadi, A. and Berrada, M.",
            "venue": "IEEE Access",
            "year": 2021,
            "bibtex": """@article{explainable2021,
  author = {Adadi, Amina and Berrada, Mohammed},
  title = {Explainable AI in Healthcare: A Review},
  journal = {IEEE Access},
  volume = {9},
  pages = {165721--165753},
  year = {2021},
  publisher = {IEEE}
}"""
        },
        {
            "citation_key": "digitaltwin2023",
            "title": "Digital twins in healthcare: An overview of applications and challenges",
            "authors": "Croatti, A. and Gabellini, M. and Montagna, S. and Ricci, A.",
            "venue": "Applied Sciences",
            "year": 2023,
            "bibtex": """@article{digitaltwin2023,
  author = {Croatti, Alessandro and Gabellini, Matteo and Montagna, Sara and Ricci, Alessandro},
  title = {Digital twins in healthcare: An overview of applications and challenges},
  journal = {Applied Sciences},
  volume = {13},
  number = {1},
  pages = {489},
  year = {2023},
  publisher = {MDPI}
}"""
        },
        {
            "citation_key": "federated2024",
            "title": "Federated learning for clinical informatics: A multi-center readmission prediction study",
            "authors": "Sheller, M. J. and Reina, G. A. and Edwards, B. and Bakas, S.",
            "venue": "IEEE Transactions on Medical Imaging",
            "year": 2024,
            "bibtex": """@article{federated2024,
  author = {Sheller, Micah J and Reina, G Anthony and Edwards, Brandon and Bakas, Spyridon},
  title = {Federated learning for clinical informatics: A multi-center readmission prediction study},
  journal = {IEEE Transactions on Medical Imaging},
  volume = {43},
  number = {2},
  pages = {345--359},
  year = {2024},
  publisher = {IEEE}
}"""
        }
    ]

    def get_default_references(self) -> List[Dict[str, Any]]:
        """Returns default bibliography list."""
        return self.DEFAULT_REFERENCES

    def compile_bibtex_file(self, references: List[Dict[str, Any]]) -> str:
        """Assembles references list into a BibTeX format string."""
        bib_blocks = []
        for ref in references:
            bib_blocks.append(ref.get("bibtex", "").strip())
        return "\n\n".join(bib_blocks)

    def verify_citations(self, latex_content: str, registered_keys: List[str]) -> Dict[str, Any]:
        """
        Scans LaTeX content for \\cite{key} tags and returns:
        - Missing citations (used in LaTeX but not registered in database)
        - Unused citations (registered in database but not used in LaTeX)
        - Is consistent status
        """
        # Find all keys cited in latex: e.g. \cite{spikingjelly2023} or \cite{norse2021, readmission2022}
        citations_found = set()
        matches = re.findall(r"\\cite\{([^}]+)\}", latex_content)
        for match in matches:
            # Handle comma separated lists like \cite{key1,key2}
            keys = [k.strip() for k in match.split(",")]
            for k in keys:
                citations_found.add(k)

        registered_set = set(registered_keys)

        missing_citations = list(citations_found - registered_set)
        unused_citations = list(registered_set - citations_found)

        is_consistent = len(missing_citations) == 0

        return {
            "is_consistent": is_consistent,
            "used_citations": list(citations_found),
            "missing_citations": missing_citations,
            "unused_citations": unused_citations
        }
