class ClinicalException(Exception):
    """Base exception for all NeuCareFlow domain errors."""
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class PatientNotFoundError(ClinicalException):
    """Raised when a patient record is missing from PostgreSQL or Neo4j."""
    def __init__(self, patient_id: str):
        super().__init__(
            message=f"Patient record with identifier '{patient_id}' was not found in the EHR repository.",
            status_code=404
        )


class PredictionInferenceError(ClinicalException):
    """Raised when the AI model execution fails (e.g. SNN simulation step timeout)."""
    def __init__(self, details: str):
        super().__init__(
            message=f"Risk prediction inference failed during model propagation. Details: {details}",
            status_code=500
        )


class RecommendationGenerationError(ClinicalException):
    """Raised when the clinical guideline match or RL evaluation policy fails."""
    def __init__(self, details: str):
        super().__init__(
            message=f"Could not generate clinical recommendations. Details: {details}",
            status_code=500
        )
