from enum import Enum
from typing import Dict, Set, Tuple

class ClinicalEntityType(str, Enum):
    PATIENT = "PATIENT"
    ADMISSION = "ADMISSION"
    DISCHARGE = "DISCHARGE"
    DISEASE = "DISEASE"
    DIAGNOSIS = "DIAGNOSIS"
    SYMPTOM = "SYMPTOM"
    VITAL = "VITAL"
    LAB_RESULT = "LAB_RESULT"
    MEDICATION = "MEDICATION"
    ALLERGY = "ALLERGY"
    LIFESTYLE = "LIFESTYLE"
    APPOINTMENT = "APPOINTMENT"
    WEARABLE = "WEARABLE"
    CLINICAL_EVENT = "CLINICAL_EVENT"
    RISK_SCORE = "RISK_SCORE"
    PREDICTION = "PREDICTION"
    RECOMMENDATION = "RECOMMENDATION"
    INTERVENTION = "INTERVENTION"
    OUTCOME = "OUTCOME"
    PROVIDER = "PROVIDER"
    HOSPITAL = "HOSPITAL"


class ClinicalRelationshipType(str, Enum):
    HAS_DIAGNOSIS = "HAS_DIAGNOSIS"
    HAS_MEDICATION = "HAS_MEDICATION"
    HAS_LAB_RESULT = "HAS_LAB_RESULT"
    HAS_VITAL = "HAS_VITAL"
    HAS_EVENT = "HAS_EVENT"
    HAS_INTERVENTION = "HAS_INTERVENTION"
    HAS_RECOMMENDATION = "HAS_RECOMMENDATION"
    HAS_OUTCOME = "HAS_OUTCOME"
    RELATED_TO = "RELATED_TO"
    CAUSES = "CAUSES"
    INDICATES = "INDICATES"
    CONTRAINDICATES = "CONTRAINDICATES"
    IMPROVES = "IMPROVES"
    WORSENS = "WORSENS"
    FOLLOWED_BY = "FOLLOWED_BY"
    PRECEDES = "PRECEDES"


class OntologyRegistry:
    """
    Enforces semantic semantic structure and taxonomies rules for the Clinical Knowledge Graph.
    Ensures that nodes and relationship links correspond to medically sound ontologies.
    """
    
    # Valid source -> target mappings for each relationship type
    VALID_TRIPLES: Dict[ClinicalRelationshipType, Set[Tuple[ClinicalEntityType, ClinicalEntityType]]] = {
        ClinicalRelationshipType.HAS_DIAGNOSIS: {
            (ClinicalEntityType.PATIENT, ClinicalEntityType.DIAGNOSIS),
            (ClinicalEntityType.ADMISSION, ClinicalEntityType.DIAGNOSIS),
        },
        ClinicalRelationshipType.HAS_MEDICATION: {
            (ClinicalEntityType.PATIENT, ClinicalEntityType.MEDICATION),
            (ClinicalEntityType.ADMISSION, ClinicalEntityType.MEDICATION),
            (ClinicalEntityType.INTERVENTION, ClinicalEntityType.MEDICATION),
        },
        ClinicalRelationshipType.HAS_LAB_RESULT: {
            (ClinicalEntityType.PATIENT, ClinicalEntityType.LAB_RESULT),
            (ClinicalEntityType.ADMISSION, ClinicalEntityType.LAB_RESULT),
        },
        ClinicalRelationshipType.HAS_VITAL: {
            (ClinicalEntityType.PATIENT, ClinicalEntityType.VITAL),
            (ClinicalEntityType.WEARABLE, ClinicalEntityType.VITAL),
        },
        ClinicalRelationshipType.HAS_EVENT: {
            (ClinicalEntityType.PATIENT, ClinicalEntityType.CLINICAL_EVENT),
            (ClinicalEntityType.ADMISSION, ClinicalEntityType.CLINICAL_EVENT),
        },
        ClinicalRelationshipType.HAS_INTERVENTION: {
            (ClinicalEntityType.PATIENT, ClinicalEntityType.INTERVENTION),
            (ClinicalEntityType.RECOMMENDATION, ClinicalEntityType.INTERVENTION),
        },
        ClinicalRelationshipType.HAS_RECOMMENDATION: {
            (ClinicalEntityType.PATIENT, ClinicalEntityType.RECOMMENDATION),
            (ClinicalEntityType.PREDICTION, ClinicalEntityType.RECOMMENDATION),
            (ClinicalEntityType.RISK_SCORE, ClinicalEntityType.RECOMMENDATION),
        },
        ClinicalRelationshipType.HAS_OUTCOME: {
            (ClinicalEntityType.PATIENT, ClinicalEntityType.OUTCOME),
            (ClinicalEntityType.INTERVENTION, ClinicalEntityType.OUTCOME),
            (ClinicalEntityType.ADMISSION, ClinicalEntityType.OUTCOME),
        },
        ClinicalRelationshipType.RELATED_TO: {
            (ClinicalEntityType.DISEASE, ClinicalEntityType.DISEASE),
            (ClinicalEntityType.DIAGNOSIS, ClinicalEntityType.DIAGNOSIS),
            (ClinicalEntityType.SYMPTOM, ClinicalEntityType.DIAGNOSIS),
            (ClinicalEntityType.MEDICATION, ClinicalEntityType.MEDICATION),
        },
        ClinicalRelationshipType.CAUSES: {
            (ClinicalEntityType.DISEASE, ClinicalEntityType.SYMPTOM),
            (ClinicalEntityType.MEDICATION, ClinicalEntityType.SYMPTOM),
            (ClinicalEntityType.DISEASE, ClinicalEntityType.DISEASE),
            (ClinicalEntityType.LIFESTYLE, ClinicalEntityType.DISEASE),
        },
        ClinicalRelationshipType.INDICATES: {
            (ClinicalEntityType.SYMPTOM, ClinicalEntityType.DISEASE),
            (ClinicalEntityType.LAB_RESULT, ClinicalEntityType.DISEASE),
            (ClinicalEntityType.VITAL, ClinicalEntityType.DISEASE),
        },
        ClinicalRelationshipType.CONTRAINDICATES: {
            (ClinicalEntityType.DIAGNOSIS, ClinicalEntityType.MEDICATION),
            (ClinicalEntityType.ALLERGY, ClinicalEntityType.MEDICATION),
            (ClinicalEntityType.MEDICATION, ClinicalEntityType.MEDICATION),
            (ClinicalEntityType.PATIENT, ClinicalEntityType.MEDICATION),
        },
        ClinicalRelationshipType.IMPROVES: {
            (ClinicalEntityType.MEDICATION, ClinicalEntityType.DIAGNOSIS),
            (ClinicalEntityType.INTERVENTION, ClinicalEntityType.VITAL),
            (ClinicalEntityType.INTERVENTION, ClinicalEntityType.LAB_RESULT),
            (ClinicalEntityType.LIFESTYLE, ClinicalEntityType.DIAGNOSIS),
            (ClinicalEntityType.LIFESTYLE, ClinicalEntityType.VITAL),
        },
        ClinicalRelationshipType.WORSENS: {
            (ClinicalEntityType.MEDICATION, ClinicalEntityType.DIAGNOSIS),
            (ClinicalEntityType.LIFESTYLE, ClinicalEntityType.VITAL),
            (ClinicalEntityType.SYMPTOM, ClinicalEntityType.VITAL),
        },
        ClinicalRelationshipType.FOLLOWED_BY: {
            (ClinicalEntityType.CLINICAL_EVENT, ClinicalEntityType.CLINICAL_EVENT),
            (ClinicalEntityType.ADMISSION, ClinicalEntityType.DISCHARGE),
            (ClinicalEntityType.DISCHARGE, ClinicalEntityType.APPOINTMENT),
            (ClinicalEntityType.APPOINTMENT, ClinicalEntityType.APPOINTMENT),
        },
        ClinicalRelationshipType.PRECEDES: {
            (ClinicalEntityType.CLINICAL_EVENT, ClinicalEntityType.CLINICAL_EVENT),
            (ClinicalEntityType.ADMISSION, ClinicalEntityType.DISCHARGE),
            (ClinicalEntityType.DISCHARGE, ClinicalEntityType.APPOINTMENT),
            (ClinicalEntityType.APPOINTMENT, ClinicalEntityType.APPOINTMENT),
        },
    }

    @classmethod
    def validate_node(cls, node_type: str) -> bool:
        """Checks if a node type is supported by the ontology."""
        try:
            ClinicalEntityType(node_type.upper())
            return True
        except ValueError:
            return False

    @classmethod
    def validate_relationship(cls, rel_type: str) -> bool:
        """Checks if a relationship type is supported by the ontology."""
        try:
            ClinicalRelationshipType(rel_type.upper())
            return True
        except ValueError:
            return False

    @classmethod
    def validate_triple(cls, source_type: str, rel_type: str, target_type: str) -> bool:
        """
        Validates if a semantic connection is medically logical.
        e.g. (PATIENT) -[HAS_DIAGNOSIS]-> (DIAGNOSIS) is valid.
        (DIAGNOSIS) -[HAS_VITAL]-> (VITAL) is invalid.
        """
        try:
            src = ClinicalEntityType(source_type.upper())
            rel = ClinicalRelationshipType(rel_type.upper())
            tgt = ClinicalEntityType(target_type.upper())
            
            valid_pairs = cls.VALID_TRIPLES.get(rel, set())
            return (src, tgt) in valid_pairs
        except ValueError:
            return False
