from uuid import UUID
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.db_session import get_db_session
from app.repositories.cros_repo import CrosRepository
from app.services.cros_service import CrosService

router = APIRouter(prefix="/research", tags=["CROS Clinical Research Operating System"])

# =========================================================================
# PYDANTIC SCHEMAS
# =========================================================================

class ProjectInitRequest(BaseModel):
    title: str
    pi: str
    description: str
    research_question: str
    hypothesis_statement: str
    protocol_name: str
    study_design: str
    inclusion_criteria: List[str]
    exclusion_criteria: List[str]

class ExperimentLogRequest(BaseModel):
    experiment_id: Optional[UUID] = None
    run_id: Optional[UUID] = None
    random_seed: int = 42
    config_snapshot: Optional[dict] = None

# =========================================================================
# ENDPOINTS
# =========================================================================

@router.post("/project", status_code=status.HTTP_201_CREATED)
async def init_research_project(
    data: ProjectInitRequest,
    session: AsyncSession = Depends(get_db_session)
):
    """
    POST /research/project
    Initializes a new clinical study project, registers hypotheses, and assigns protocol design parameters.
    """
    try:
        repo = CrosRepository(session)
        service = CrosService(repo)
        res = await service.initialize_research_project(
            title=data.title,
            pi=data.pi,
            description=data.description,
            research_question=data.research_question,
            hypothesis_statement=data.hypothesis_statement,
            protocol_name=data.protocol_name,
            study_design=data.study_design,
            inclusion_criteria=data.inclusion_criteria,
            exclusion_criteria=data.exclusion_criteria
        )
        await session.commit()
        return res
    except Exception as e:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Study initialization failed: {str(e)}"
        )


@router.post("/experiment", status_code=status.HTTP_201_CREATED)
async def log_experiment_reproducibility(
    data: ExperimentLogRequest,
    session: AsyncSession = Depends(get_db_session)
):
    """
    POST /research/experiment
    Records an environment snapshot (docker, git commit, runtime version) to ensure study replication boundaries.
    """
    try:
        repo = CrosRepository(session)
        service = CrosService(repo)
        log = await service.reproducibility.log_reproducible_experiment(
            experiment_id=data.experiment_id,
            run_id=data.run_id,
            random_seed=data.random_seed,
            config_snapshot=data.config_snapshot
        )
        await session.commit()
        return {
            "status": "success",
            "log_id": str(log.id),
            "git_commit": log.git_commit,
            "docker_image": log.docker_image,
            "random_seed": log.random_seed,
            "recorded_at": log.timestamp.isoformat()
        }
    except Exception as e:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Reproducibility logging failed: {str(e)}"
        )


@router.get("/dashboard", status_code=status.HTTP_200_OK)
async def get_research_dashboard(
    project_id: UUID,
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /research/dashboard
    Returns aggregated study status metrics, reproducibility indices, and dataset counts.
    """
    repo = CrosRepository(session)
    service = CrosService(repo)
    try:
        return await service.get_research_dashboard(project_id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get("/metrics", status_code=status.HTTP_200_OK)
async def compute_statistical_metrics(
    experiment_id: Optional[UUID] = None,
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /research/metrics
    Executes and returns clinical t-tests, confidence intervals, Cohen's d, and sample size power analysis.
    If experiment_id is provided, returns legacy replication evaluation metrics for backward compatibility.
    """
    if experiment_id is not None:
        from app.repositories.research_repo import ResearchRepository
        repo = ResearchRepository(session)
        stats = await repo.get_statistical_validations(experiment_id)
        exps = await repo.get_explainability_evaluations(experiment_id)
        ints = await repo.get_intervention_evaluations(experiment_id)

        return {
            "statistical_validation": [
                {
                    "bootstrap_results": s.bootstrap_results,
                    "paired_comparisons": s.paired_comparisons,
                    "cv_variance": s.cv_variance_summary
                } for s in stats
            ],
            "explainability_evaluation": [
                {
                    "shap_stability": e.shap_stability_score,
                    "temporal_consistency": e.temporal_consistency,
                    "fidelity": e.clinical_fidelity_score,
                    "latency_ms": e.explanation_latency_ms
                } for e in exps
            ],
            "intervention_evaluation": [
                {
                    "success_rate": i.intervention_success_rate,
                    "time_to_stabilization": i.time_to_stabilization_hours,
                    "recommendation_acceptance_rate": i.recommendation_acceptance_rate,
                    "precision_at_k": i.precision_at_k
                } for i in ints
            ]
        }

    repo = CrosRepository(session)
    service = CrosService(repo)

    # Dummy clinical baseline evaluation samples
    s1 = [0.82, 0.85, 0.88, 0.84, 0.89, 0.87, 0.86, 0.90] # Model v2
    s2 = [0.75, 0.78, 0.81, 0.79, 0.83, 0.80, 0.82, 0.77] # Model v1

    t_res = service.stats.run_t_test(s1, s2)
    effect_size = service.stats.calculate_cohens_d(s1, s2)
    ci_lower, ci_upper = service.stats.calculate_confidence_interval(s1)
    boot_lower, boot_upper = service.stats.bootstrap_confidence_interval(s1, resamples=500)
    req_n = service.stats.estimate_required_sample_size(effect_size=effect_size)
    achieved_power = service.stats.calculate_achieved_power(sample_size=len(s1), effect_size=effect_size)

    return {
        "t_test": t_res,
        "effect_size_cohens_d": effect_size,
        "confidence_interval_95": {
            "lower": ci_lower,
            "upper": ci_upper
        },
        "bootstrap_ci_95": {
            "lower": boot_lower,
            "upper": boot_upper
        },
        "sample_size_estimation": {
            "required_sample_size_per_group": req_n,
            "assumed_power": 0.80,
            "assumed_alpha": 0.05
        },
        "power_analysis": {
            "achieved_power": achieved_power,
            "sample_size_evaluated": len(s1)
        }
    }


@router.get("/protocol", status_code=status.HTTP_200_OK)
async def get_active_protocol(
    project_id: UUID,
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /research/protocol
    Retrieves the currently active protocol parameters and population definitions.
    """
    repo = CrosRepository(session)
    protocol = await repo.get_active_protocol(project_id)
    if not protocol:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active protocol found for this study."
        )

    return {
        "protocol_id": str(protocol.id),
        "protocol_name": protocol.protocol_name,
        "study_design": protocol.study_design,
        "population_definition": protocol.population_definition,
        "inclusion_criteria": protocol.inclusion_criteria,
        "exclusion_criteria": protocol.exclusion_criteria,
        "evaluation_metrics": protocol.evaluation_metrics,
        "outcome_measures": protocol.outcome_measures,
        "version": protocol.version
    }


@router.get("/reproducibility", status_code=status.HTTP_200_OK)
async def get_reproducibility_logs(
    limit: int = 50,
    offset: int = 0,
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /research/reproducibility
    Retrieves recent environment snapshots logged during experimental study runs.
    """
    repo = CrosRepository(session)
    logs = await repo.get_reproducibility_logs(limit=limit, offset=offset)
    return [
        {
            "log_id": str(log.id),
            "code_version": log.code_version,
            "git_commit": log.git_commit,
            "docker_image": log.docker_image,
            "random_seed": log.random_seed,
            "config_snapshot": log.configuration_snapshot,
            "execution_environment": log.execution_environment,
            "timestamp": log.timestamp.isoformat()
        }
        for log in logs
    ]


@router.get("/publication", status_code=status.HTTP_200_OK)
async def generate_publication_assets(
    project_id: UUID,
    session: AsyncSession = Depends(get_db_session)
):
    """
    GET /research/publication
    Generates LaTeX tables, BibTeX references, and Methodology reports.
    """
    repo = CrosRepository(session)
    project = await repo.get_by_id(project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")

    protocol = await repo.get_active_protocol(project_id)
    service = CrosService(repo)

    # Mock model validation list
    models_data = [
        {"name": "Norse Spiking Neural Network (SNN)", "auroc": 0.882, "auprc": 0.865, "f1": 0.841, "latency": 1.15},
        {"name": "XGBoost Readmission Predictor", "auroc": 0.845, "auprc": 0.812, "f1": 0.795, "latency": 0.82},
        {"name": "Random Forest Baseline", "auroc": 0.792, "auprc": 0.741, "f1": 0.720, "latency": 0.65}
    ]

    latex_table = service.publication.generate_latex_table(models_data)
    bibtex = service.publication.generate_bibtex_citation(project.title, project.principal_investigator)
    
    protocol_dict = {
        "study_design": protocol.study_design if protocol else "Observational Cohort",
        "population_definition": protocol.population_definition if protocol else "N/A",
        "inclusion_criteria": protocol.inclusion_criteria if protocol else [],
        "exclusion_criteria": protocol.exclusion_criteria if protocol else [],
        "evaluation_metrics": protocol.evaluation_metrics if protocol else []
    }
    
    methodology = service.publication.generate_methodology_report(
        project.title, project.principal_investigator, protocol_dict
    )

    chart = service.publication.generate_markdown_text_chart("Model AUROC Scores", [0.882, 0.845, 0.792, 0.81, 0.75, 0.89])

    return {
        "latex_table": latex_table,
        "bibtex_citation": bibtex,
        "methodology_report": methodology,
        "data_distribution_chart": chart
    }
