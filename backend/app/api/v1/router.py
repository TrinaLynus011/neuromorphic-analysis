from fastapi import APIRouter

# Import v1 routers
from app.api.v1.auth import router as auth_router
from app.api.v1.patients import router as patients_router
from app.api.v1.admissions import router as admissions_router
from app.api.v1.discharges import router as discharges_router
from app.api.v1.vitals import router as vitals_router
from app.api.v1.laboratory import router as laboratory_router
from app.api.v1.medication import router as medication_router
from app.api.v1.appointments import router as appointments_router
from app.api.v1.lifestyle import router as lifestyle_router
from app.api.v1.wearables import router as wearables_router
from app.api.v1.events import router as events_router
from app.api.v1.timeline import router as timeline_router
from app.api.v1.research import router as research_router
from app.api.v1.admin import router as admin_router
from app.api.v1.clinical_intelligence import router as clinical_intelligence_router
from app.api.v1.recommendation import router as recommendation_router
from app.api.v1.notifications import router as notifications_router
from app.api.v1.research_evaluation import router as research_evaluation_router
from app.api.v1.graph import router as graph_router
from app.api.v1.digital_twin import router as digital_twin_router
from app.api.v1.federation import router as federation_router
from app.api.v1.eaci import router as eaci_router
from app.api.v1.claco import router as claco_router
from app.api.v1.edge import router as edge_router
from app.api.v1.trust import router as trust_router
from app.api.v1.cros import router as cros_router
from app.api.v1.caebf import router as caebf_router
from app.api.v1.estvf import router as estvf_router
from app.api.v1.csdtvl import router as csdtvl_router
from app.api.v1.dshprf import router as dshprf_router
from app.api.v1.sevf import router as sevf_router
from app.api.v1.publication import router as publication_router
from app.api.v1.journal import router as journal_router
from app.api.v1.patent import router as patent_router
from app.api.v1.rlos import router as rlos_router
from app.api.v1.crttf import router as crttf_router
from app.api.v1.mriipe import router as mriipe_router







api_router = APIRouter()

# Register routes (prefixes are already declared within each router file)
api_router.include_router(auth_router)
api_router.include_router(patients_router)
api_router.include_router(admissions_router)
api_router.include_router(discharges_router)
api_router.include_router(vitals_router)
api_router.include_router(laboratory_router)
api_router.include_router(medication_router)
api_router.include_router(appointments_router)
api_router.include_router(lifestyle_router)
api_router.include_router(wearables_router)
api_router.include_router(events_router)
api_router.include_router(timeline_router)
api_router.include_router(research_router)
api_router.include_router(admin_router)
api_router.include_router(clinical_intelligence_router)
api_router.include_router(recommendation_router)
api_router.include_router(notifications_router)
api_router.include_router(cros_router)
api_router.include_router(research_evaluation_router)
api_router.include_router(graph_router)
api_router.include_router(digital_twin_router)
api_router.include_router(federation_router)
api_router.include_router(eaci_router)
api_router.include_router(claco_router)
api_router.include_router(edge_router)
api_router.include_router(trust_router)
api_router.include_router(caebf_router)
api_router.include_router(estvf_router)
api_router.include_router(csdtvl_router)
api_router.include_router(dshprf_router)
api_router.include_router(sevf_router)
api_router.include_router(publication_router)
api_router.include_router(journal_router)
api_router.include_router(patent_router)
api_router.include_router(rlos_router)
api_router.include_router(crttf_router)
api_router.include_router(mriipe_router)






