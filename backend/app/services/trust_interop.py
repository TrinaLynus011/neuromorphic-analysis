from datetime import datetime, timezone
from typing import Dict, Any, List
from uuid import UUID

class TrustInteropService:
    """
    Enables clinical semantic interoperability:
    - HL7 v2 Message parsing and output generation.
    - FHIR (R4) Patient and Observation resource mapping.
    - SNOMED CT, LOINC, ICD-10, and OpenEHR terminology translations.
    """

    # Terminology Mappings
    LOINC_CODES = {
        "heart_rate": "8867-4",
        "oxygen_saturation": "2708-6",
        "systolic_bp": "8480-6",
        "diastolic_bp": "8462-4",
        "body_temperature": "8310-5"
    }

    SNOMED_CODES = {
        "heart_rate": "364075005", # Heart rate observable
        "oxygen_saturation": "431314004", # Peripheral oxygen saturation
        "tachycardia": "3424008", # Tachycardia clinical finding
        "hypoxia": "2743003", # Hypoxia clinical finding
        "hypertension": "38341003" # Hypertension clinical finding
    }

    ICD10_CODES = {
        "heart_failure": "I50.9",
        "essential_hypertension": "I10",
        "type_2_diabetes": "E11.9",
        "copd": "J44.9"
    }

    def __init__(self):
        pass

    def export_to_fhir_patient(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """Convert standard NeuCareFlow patient format to FHIR Patient resource."""
        patient_id = str(patient_data.get("id", "unknown"))
        gender = patient_data.get("gender", "unknown").lower()
        if gender not in ("male", "female", "other", "unknown"):
            gender = "unknown"

        dob = patient_data.get("date_of_birth")
        dob_str = dob.isoformat() if hasattr(dob, "isoformat") else str(dob)

        return {
            "resourceType": "Patient",
            "id": patient_id,
            "active": True,
            "name": [
                {
                    "use": "official",
                    "text": patient_data.get("name", "Redacted Patient")
                }
            ],
            "gender": gender,
            "birthDate": dob_str,
            "identifier": [
                {
                    "system": "http://hospital.neucare.org/identifiers",
                    "value": patient_data.get("patient_id", patient_id)
                }
            ]
        }

    def export_to_fhir_observation(
        self, patient_id: UUID, vital_type: str, value: float, unit: str = "count"
    ) -> Dict[str, Any]:
        """Convert clinical vital readings to FHIR Observation resource using LOINC and SNOMED codes."""
        loinc = self.LOINC_CODES.get(vital_type.lower(), "99999-9")
        snomed = self.SNOMED_CODES.get(vital_type.lower(), "9999999")
        
        now_str = datetime.now(timezone.utc).isoformat()

        return {
            "resourceType": "Observation",
            "status": "final",
            "category": [
                {
                    "coding": [
                        {
                            "system": "http://terminology.hl7.org/CodeSystem/observation-category",
                            "code": "vital-signs",
                            "display": "Vital Signs"
                        }
                    ]
                }
            ],
            "code": {
                "coding": [
                    {
                        "system": "http://loinc.org",
                        "code": loinc,
                        "display": vital_type.replace("_", " ").title()
                    },
                    {
                        "system": "http://snomed.info/sct",
                        "code": snomed,
                        "display": vital_type.replace("_", " ").title()
                    }
                ],
                "text": vital_type.replace("_", " ").title()
            },
            "subject": {
                "reference": f"Patient/{str(patient_id)}"
            },
            "effectiveDateTime": now_str,
            "valueQuantity": {
                "value": value,
                "unit": unit,
                "system": "http://unitsofmeasure.org",
                "code": unit
            }
        }

    def export_to_hl7_oru(
        self, patient_mrn: str, patient_name: str, vital_type: str, value: float
    ) -> str:
        """
        Generate standard HL7 v2 ORU (Observational Result Unsolicited) message payload.
        Segments: MSH (Header), PID (Patient Id), OBR (Request), OBX (Observation).
        """
        now_str = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
        loinc = self.LOINC_CODES.get(vital_type.lower(), "99999-9")
        
        # MSH
        msh = f"MSH|^~\\&|NEUCARE_FLOW|HOSP_GATEWAY|||{now_str}||ORU^R01|MSG{now_str}|P|2.3|||AL|AL"
        # PID
        pid = f"PID|1||{patient_mrn}||{patient_name.upper()}|||||||||||||||"
        # OBR
        obr = f"OBR|1|||VITAL_SIGNS^Vitals|||{now_str}||||||||||||||||||F"
        # OBX
        obx = f"OBX|1|NM|{loinc}^{vital_type.upper()}^LN||{value}||||||F|||{now_str}"

        return f"{msh}\n{pid}\n{obr}\n{obx}"

    def get_snomed_finding_code(self, condition: str) -> str:
        """Resolve SNOMED CT finding codes for clinical decisions."""
        return self.SNOMED_CODES.get(condition.lower(), "UNKNOWN_SCT")

    def get_icd10_diagnosis_code(self, diagnosis: str) -> str:
        """Resolve ICD-10 diagnosis codes for billing & clinical audits."""
        return self.ICD10_CODES.get(diagnosis.lower(), "UNKNOWN_ICD10")

    def map_to_openehr(self, patient_id: UUID, composition_name: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Convert clinical observations into OpenEHR Archetype Composition format."""
        return {
            "archetype_details": {
                "archetype_id": f"openEHR-EHR-COMPOSITION.encounter.v1",
                "template_id": "NeuCare Encounter Template"
            },
            "composer": {
                "name": "NeuCareFlow Platform Engine"
            },
            "context": {
                "start_time": datetime.now(timezone.utc).isoformat(),
                "setting": {
                    "value": "supported bedside gateway",
                    "codeing": "238"
                }
            },
            "content": {
                "name": composition_name,
                "data": data,
                "patient_id": str(patient_id)
            }
        }
