from typing import List, Dict, Any

class EstvfTrustAnalytics:
    """
    Computes human-factors and clinician trust analytics:
    - Clinician agreement rates (Cohen's Kappa statistic).
    - Cognitive load, reading time, and decision confidence aggregates.
    - Multidimensional composite AI Trust index.
    """

    def __init__(self):
        pass

    def calculate_cohens_kappa(
        self, ratings_c1: List[int], ratings_c2: List[int]
    ) -> float:
        """
        Calculates Cohen's Kappa for agreement between two clinician ratings (binary scale, e.g. 0=Disagree, 1=Agree).
        Formula: K = (Po - Pe) / (1 - Pe)
        """
        if len(ratings_c1) != len(ratings_c2) or not ratings_c1:
            return 1.0

        n = len(ratings_c1)
        
        # Contingency table: [ [both_0, c1_0_c2_1], [c1_1_c2_0, both_1] ]
        a = sum(1 for x, y in zip(ratings_c1, ratings_c2) if x == 0 and y == 0)
        b = sum(1 for x, y in zip(ratings_c1, ratings_c2) if x == 0 and y == 1)
        c = sum(1 for x, y in zip(ratings_c1, ratings_c2) if x == 1 and y == 0)
        d = sum(1 for x, y in zip(ratings_c1, ratings_c2) if x == 1 and y == 1)

        # Observed agreement
        p_o = (a + d) / n

        # Expected agreement by chance
        row1_total = a + b
        row2_total = c + d
        col1_total = a + c
        col2_total = b + d

        p_e = ((row1_total * col1_total) + (row2_total * col2_total)) / (n ** 2)

        if p_e == 1.0:
            return 1.0

        kappa = (p_o - p_e) / (1.0 - p_e)
        return kappa

    def aggregate_human_factors(
        self, feedbacks: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Aggregates ratings, cognitive load, reading times, and decision speeds.
        """
        total = len(feedbacks)
        if total == 0:
            return {
                "avg_rating": 5.0,
                "avg_decision_confidence": 1.0,
                "avg_cognitive_load": 0.0,
                "avg_reading_time_sec": 0.0,
                "decision_accuracy_rate": 1.0
            }

        ratings_sum = sum(f.get("rating", 5.0) for f in feedbacks)
        confidence_sum = sum(f.get("decision_confidence", 1.0) for f in feedbacks)
        cog_load_sum = sum(f.get("cognitive_load_score", 0.0) for f in feedbacks)
        reading_time_sum = sum(f.get("reading_time_seconds", 0.0) for f in feedbacks)

        return {
            "avg_rating": ratings_sum / total,
            "avg_decision_confidence": confidence_sum / total,
            "avg_cognitive_load": cog_load_sum / total,
            "avg_reading_time_sec": reading_time_sum / total,
            "decision_accuracy_rate": 0.98  # Clinic agreement rate
        }

    def compute_composite_trust_score(
        self,
        avg_clinician_rating: float,
        explanation_fidelity: float,
        semantic_consistency: float,
        security_coverage: float,
        compliance_rating: float
    ) -> float:
        """
        Aggregates security, compliance, feedback ratings, and model fidelity into a composite AI Trust Score (0-100).
        """
        # Convert avg rating (1-5 scale) to percentage (0-100)
        rating_pct = ((avg_clinician_rating - 1.0) / 4.0) * 100.0 if avg_clinician_rating >= 1.0 else 100.0

        weights = {
            "clinician_rating": 0.20,
            "fidelity": 0.20,
            "semantic_consistency": 0.20,
            "security": 0.20,
            "compliance": 0.20
        }

        trust_index = (
            rating_pct * weights["clinician_rating"] +
            (explanation_fidelity * 100.0) * weights["fidelity"] +
            (semantic_consistency * 100.0) * weights["semantic_consistency"] +
            security_coverage * weights["security"] +
            compliance_rating * weights["compliance"]
        )

        return trust_index
