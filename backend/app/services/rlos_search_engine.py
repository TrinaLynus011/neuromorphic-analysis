from typing import Dict, Any
from app.repositories.rlos_repo import RlosRepository

class RlosSearchEngine:
    """
    Search engine for querying laboratory knowledge entries, notebook logs,
    decisions, datasets, and models.
    """

    def __init__(self, repo: RlosRepository):
        self.repo = repo

    async def search(self, query: str) -> Dict[str, Any]:
        """Performs search across all registered RLOS databases."""
        if not query:
            return {
                "query": "",
                "knowledge_entries": [],
                "notebook_entries": [],
                "decisions": [],
                "datasets": [],
                "models": []
            }
        return await self.repo.search_all(query)
