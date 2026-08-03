from app.database.models.base import Base
from app.database.models.auth import Permission, Role, User, Session, RefreshToken, AuditLog
from app.database.models.clinical import Hospital, Department, PrimaryPhysician, CareTeam, Patient, EmergencyContact, Admission, Discharge
from app.database.models.history import Diagnosis, Condition, Allergy, Procedure, PreviousAdmission
from app.database.models.vitals import HeartRate, BloodPressure, Respiration, Temperature, Weight, Height, BMI, OxygenSaturation, Glucose
from app.database.models.laboratory import LabTest, ReferenceRange, LabResult
from app.database.models.medication import Medication, MedicationOrder, MedicationAdministration, MedicationAdherence
from app.database.models.appointments import Appointment, FollowUp, TelemedicineSession
from app.database.models.lifestyle import ActivityLog, SleepLog, NutritionLog
from app.database.models.wearables import WearableDevice, DeviceReading
from app.database.models.events import EventType, EventSeverity, EventSource, PatientEvent
from app.database.models.prediction import PredictionModel, RiskPrediction, PredictionHistory, PredictionSnapshot
from app.database.models.explainability import ShapExplanation, FeatureImportance, ExplanationHistory
from app.database.models.recommendation import Recommendation, RecommendationAction, RecommendationExecution, ClinicalRule, RecommendationHistory
from app.database.models.notifications import Notification, NotificationHistory
from app.database.models.research import Experiment, DatasetVersion, ModelVersion, ExperimentRun, ExperimentMetric, TrainingRun, EvaluationRun, ModelBenchmark, StatisticalValidation, ExplainabilityEvaluation, InterventionEvaluation
from app.database.models.synthetic import SyntheticPatient, SyntheticEvent, SimulationRun
from app.database.models.future_modules import NeuromorphicState, KnowledgeGraphNode, KnowledgeGraphEdge
from app.database.models.federated import (
    FederationSession,
    HospitalNodeRegistry,
    FederatedModel,
    AggregationHistory,
    PrivacyBudget,
    CommunicationLog
)
from app.database.models.eaci import (
    EaciInferenceSession,
    EaciExecutionHistory,
    EaciBackendRegistry,
    EaciEnergyMetric,
    EaciLatencyMetric,
    EaciEventPriorityLog
)
from app.database.models.claco import (
    ClacoLearningPolicy,
    ClacoPolicyHistory,
    ClacoRewardHistory,
    ClacoFeedbackLog,
    ClacoOutcomeHistory,
    ClacoLearningMetric,
    ClacoOptimizationHistory
)
from app.database.models.digital_twin import (
    DigitalTwin,
    TwinState,
    TwinSnapshot,
    TwinHistory,
    TwinForecast,
    TwinSimulation,
    TwinSynchronizationLog,
    TwinEvaluationMetric
)
from app.database.models.edge import (
    EdgeDevice,
    EdgeSession,
    OfflineEvent,
    SynchronizationLog,
    DeviceHealth,
    BatteryMetric
)
from app.database.models.trust import (
    TrustPolicy,
    ConsentRecord,
    ComplianceMapping,
    GovernanceHistory,
    TrustMetric
)
from app.database.models.cros import (
    ResearchProject,
    Hypothesis,
    StudyProtocol,
    DatasetRegistry,
    PublicationAsset,
    ExperimentLog
)
from app.database.models.caebf import (
    BenchmarkRun,
    EvaluationMetric,
    ComparisonResult,
    StatisticalTest
)
from app.database.models.estvf import (
    ExplanationRegistry,
    TrustScore,
    ClinicianFeedback,
    ValidationMetric
)
from app.database.models.csdtvl import (
    SimulationSession,
    SimulatedTwinState,
    ScenarioLibrary,
    VirtualTrial,
    SimulationMetric,
    EvidenceReport
)
from app.database.models.dshprf import (
    ClusterNode,
    NodeMetric,
    ScalingPolicy,
    DeploymentHistory,
    PerformanceLog,
    BackupRegistry,
    RecoveryHistory
)
from app.database.models.sevf import (
    ValidationRun,
    StatisticalResult,
    AblationResult,
    EvidenceRegistry,
    ReproducibilityLog,
    ValidationPublicationAsset
)
from app.database.models.publication import (
    PublicationProject,
    Manuscript,
    PublicationFigure,
    PublicationTable,
    PublicationReference,
    SubmissionHistory,
    ArtifactRegistry
)
from app.database.models.journal import (
    JournalProject,
    JournalManuscript,
    ExtendedExperiment,
    LiteraturePaper,
    SupplementaryAsset,
    JournalRevisionHistory,
    ReviewerResponse
)
from app.database.models.patent import (
    PatentPortfolio,
    InnovationRegistry,
    ClaimRepository,
    PriorArtRepository,
    PatentEvidenceRegistry,
    CommercializationAsset
)
from app.database.models.rlos import (
    KnowledgeEntry,
    ResearchArchive,
    NotebookEntry,
    DatasetRecord,
    ModelRecord,
    PublicationRecord,
    PatentRecord,
    DecisionRecord
)
from app.database.models.crttf import (
    CommercializationRegistry,
    TRLAssessment,
    LicensingAsset,
    PartnerRecord,
    DeploymentPlan,
    BusinessModel
)
from app.database.models.mriipe import (
    MasterRegistry,
    MriipeNode,
    MriipeEdge,
    MasterEvidenceRegistry,
    MasterPublicationPortfolio,
    MasterPatentPortfolio,
    MasterCommercializationPortfolio,
    MasterInnovationRoadmap
)







__all__ = [
    "Base",
    "Permission",
    "Role",
    "User",
    "Session",
    "RefreshToken",
    "AuditLog",
    "Hospital",
    "Department",
    "PrimaryPhysician",
    "CareTeam",
    "Patient",
    "EmergencyContact",
    "Admission",
    "Discharge",
    "Diagnosis",
    "Condition",
    "Allergy",
    "Procedure",
    "PreviousAdmission",
    "HeartRate",
    "BloodPressure",
    "Respiration",
    "Temperature",
    "Weight",
    "Height",
    "BMI",
    "OxygenSaturation",
    "Glucose",
    "LabTest",
    "ReferenceRange",
    "LabResult",
    "Medication",
    "MedicationOrder",
    "MedicationAdministration",
    "MedicationAdherence",
    "Appointment",
    "FollowUp",
    "TelemedicineSession",
    "ActivityLog",
    "SleepLog",
    "NutritionLog",
    "WearableDevice",
    "DeviceReading",
    "EventType",
    "EventSeverity",
    "EventSource",
    "PatientEvent",
    "PredictionModel",
    "RiskPrediction",
    "PredictionHistory",
    "PredictionSnapshot",
    "ShapExplanation",
    "FeatureImportance",
    "ExplanationHistory",
    "Recommendation",
    "RecommendationAction",
    "RecommendationExecution",
    "ClinicalRule",
    "RecommendationHistory",
    "Notification",
    "NotificationHistory",
    "Experiment",
    "DatasetVersion",
    "ModelVersion",
    "ExperimentRun",
    "ExperimentMetric",
    "TrainingRun",
    "EvaluationRun",
    "ModelBenchmark",
    "StatisticalValidation",
    "ExplainabilityEvaluation",
    "InterventionEvaluation",
    "SyntheticPatient",
    "SyntheticEvent",
    "SimulationRun",
    "NeuromorphicState",
    "KnowledgeGraphNode",
    "KnowledgeGraphEdge",
    "FederationSession",
    "HospitalNodeRegistry",
    "FederatedModel",
    "AggregationHistory",
    "PrivacyBudget",
    "CommunicationLog",
    "EaciInferenceSession",
    "EaciExecutionHistory",
    "EaciBackendRegistry",
    "EaciEnergyMetric",
    "EaciLatencyMetric",
    "EaciEventPriorityLog",
    "ClacoLearningPolicy",
    "ClacoPolicyHistory",
    "ClacoRewardHistory",
    "ClacoFeedbackLog",
    "ClacoOutcomeHistory",
    "ClacoLearningMetric",
    "ClacoOptimizationHistory",
    "DigitalTwin",
    "TwinState",
    "TwinSnapshot",
    "TwinHistory",
    "TwinForecast",
    "TwinSimulation",
    "TwinSynchronizationLog",
    "TwinEvaluationMetric",
    "EdgeDevice",
    "EdgeSession",
    "OfflineEvent",
    "SynchronizationLog",
    "DeviceHealth",
    "BatteryMetric",
    "TrustPolicy",
    "ConsentRecord",
    "ComplianceMapping",
    "GovernanceHistory",
    "TrustMetric",
    "ResearchProject",
    "Hypothesis",
    "StudyProtocol",
    "DatasetRegistry",
    "PublicationAsset",
    "ExperimentLog",
    "BenchmarkRun",
    "EvaluationMetric",
    "ComparisonResult",
    "StatisticalTest",
    "ExplanationRegistry",
    "TrustScore",
    "ClinicianFeedback",
    "ValidationMetric",
    "SimulationSession",
    "SimulatedTwinState",
    "ScenarioLibrary",
    "VirtualTrial",
    "SimulationMetric",
    "EvidenceReport",
    "ClusterNode",
    "NodeMetric",
    "ScalingPolicy",
    "DeploymentHistory",
    "PerformanceLog",
    "BackupRegistry",
    "RecoveryHistory",
    "ValidationRun",
    "StatisticalResult",
    "AblationResult",
    "EvidenceRegistry",
    "ReproducibilityLog",
    "ValidationPublicationAsset",
    "PublicationProject",
    "Manuscript",
    "PublicationFigure",
    "PublicationTable",
    "PublicationReference",
    "SubmissionHistory",
    "ArtifactRegistry",
    "JournalProject",
    "JournalManuscript",
    "ExtendedExperiment",
    "LiteraturePaper",
    "SupplementaryAsset",
    "JournalRevisionHistory",
    "ReviewerResponse",
    "PatentPortfolio",
    "InnovationRegistry",
    "ClaimRepository",
    "PriorArtRepository",
    "PatentEvidenceRegistry",
    "CommercializationAsset",
    "KnowledgeEntry",
    "ResearchArchive",
    "NotebookEntry",
    "DatasetRecord",
    "ModelRecord",
    "PublicationRecord",
    "PatentRecord",
    "DecisionRecord",
    "CommercializationRegistry",
    "TRLAssessment",
    "LicensingAsset",
    "PartnerRecord",
    "DeploymentPlan",
    "BusinessModel",
    "MasterRegistry",
    "MriipeNode",
    "MriipeEdge",
    "MasterEvidenceRegistry",
    "MasterPublicationPortfolio",
    "MasterPatentPortfolio",
    "MasterCommercializationPortfolio",
    "MasterInnovationRoadmap",
]
