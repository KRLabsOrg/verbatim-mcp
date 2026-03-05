import os
from typing import Optional, Any

import httpx


DEFAULT_TIMEOUT = 30.0
RAG_TIMEOUT = 120.0


class VerbatimClient:
    """HTTP client for the Verbatim API."""

    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key

    @classmethod
    def from_env(cls) -> "VerbatimClient":
        """Create client from environment variables.

        Environment variables:
            VERBATIM_API_URL: API base URL (default: https://verbatim.krlabs.eu)
            VERBATIM_API_KEY: Your API key (required)
        """
        base_url = os.environ.get("VERBATIM_API_URL", "https://verbatim.krlabs.eu")
        api_key = os.environ.get("VERBATIM_API_KEY", "")
        if not api_key:
            raise RuntimeError(
                "VERBATIM_API_KEY environment variable is required. "
                "Get your API key at https://verbatim.krlabs.eu/usage"
            )
        return cls(base_url, api_key)

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.api_key}"}

    async def _get(self, path: str, params: Optional[dict] = None) -> Any:
        async with httpx.AsyncClient(timeout=DEFAULT_TIMEOUT) as client:
            res = await client.get(
                f"{self.base_url}{path}", headers=self._headers(), params=params
            )
            if res.status_code >= 400:
                detail = (
                    res.json().get("detail", res.text)
                    if res.text
                    else res.reason_phrase
                )
                raise RuntimeError(f"API error ({res.status_code}): {detail}")
            return res.json()

    async def _post(
        self, path: str, payload: dict, timeout: float = DEFAULT_TIMEOUT
    ) -> Any:
        async with httpx.AsyncClient(timeout=timeout) as client:
            res = await client.post(
                f"{self.base_url}{path}", headers=self._headers(), json=payload
            )
            if res.status_code >= 400:
                detail = (
                    res.json().get("detail", res.text)
                    if res.text
                    else res.reason_phrase
                )
                raise RuntimeError(f"API error ({res.status_code}): {detail}")
            return res.json()

    async def search_papers(
        self, query: str, year: Optional[int] = None, limit: int = 10
    ) -> Any:
        params = {"query": query, "limit": limit}
        if year is not None:
            params["year"] = year
        return await self._get("/api/papers/search", params=params)

    async def get_paper(self, paper_id: str) -> Any:
        return await self._get(f"/api/papers/{paper_id}")

    async def get_bibtex(self, paper_id: str) -> Any:
        return await self._get(f"/api/papers/{paper_id}/bibtex")

    async def get_paper_content(self, paper_id: str) -> Any:
        return await self._get(f"/api/papers/{paper_id}/content")

    async def verbatim_transform(
        self,
        question: str,
        context: list[dict],
    ) -> Any:
        payload: dict[str, Any] = {"question": question, "context": context}
        return await self._post("/api/transform/verbatim", payload, timeout=RAG_TIMEOUT)

    async def query_rag(
        self,
        question: str,
        filter: Optional[str] = None,
        hybrid_weights: Optional[dict[str, float]] = None,
    ) -> Any:
        payload: dict[str, Any] = {"question": question}
        if filter:
            payload["filter"] = filter
        payload["hybrid_weights"] = hybrid_weights or {"full_text": 0.5, "dense": 0.5}
        return await self._post("/api/query", payload, timeout=RAG_TIMEOUT)

    async def get_facets(
        self, field: str, query: Optional[str] = None, limit: int = 20
    ) -> Any:
        params: dict[str, Any] = {"field": field, "limit": limit}
        if query:
            params["q"] = query
        return await self._get("/api/facets", params=params)
