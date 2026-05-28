import os
from typing import Optional, Any

import httpx


DEFAULT_TIMEOUT = 30.0
RAG_TIMEOUT = 120.0
DEFAULT_COLLECTION_ID = "anthology"


class VerbatimClient:
    """HTTP client for the Verbatim API.

    Routes are versioned under /api/v1. Every action endpoint accepts an
    optional `collection_ids` list — omit it to default to the ACL Anthology.
    Repeat the param on GETs (httpx serializes a list value as repeated
    query params) or pass a JSON list on POSTs.
    """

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
                "Get your API key at https://verbatim.krlabs.eu/api-keys"
            )
        return cls(base_url, api_key)

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.api_key}"}

    @staticmethod
    def _with_collection_ids(
        params: dict, collection_ids: Optional[list[str]]
    ) -> dict:
        """Attach collection_ids to a GET param dict (httpx accepts list values).

        Omits the key entirely when collection_ids is None so the server's
        default ([anthology]) kicks in.
        """
        if collection_ids is None:
            return params
        cleaned = [cid for cid in collection_ids if cid]
        if not cleaned:
            return params
        params = dict(params)
        params["collection_ids"] = cleaned
        return params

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

    # ---------------------------------------------------------------- collection metadata

    async def list_collections(self) -> Any:
        """List collections the API key can access."""
        return await self._get("/api/v1/collections")

    async def get_collection(self, collection_id: str) -> Any:
        """Get metadata for a single collection."""
        return await self._get(f"/api/v1/collections/{collection_id}")

    # ---------------------------------------------------------------- papers

    async def search_papers(
        self,
        query: str,
        year: Optional[int] = None,
        limit: int = 10,
        collection_ids: Optional[list[str]] = None,
        include_chunks: bool = False,
    ) -> Any:
        params: dict[str, Any] = {"query": query, "limit": limit}
        if year is not None:
            params["year"] = year
        if include_chunks:
            params["include_chunks"] = "true"
        params = self._with_collection_ids(params, collection_ids)
        return await self._get("/api/v1/papers/search", params=params)

    async def get_paper(
        self,
        paper_id: str,
        collection_ids: Optional[list[str]] = None,
    ) -> Any:
        params = self._with_collection_ids({}, collection_ids)
        return await self._get(f"/api/v1/papers/{paper_id}", params=params or None)

    async def get_bibtex(
        self,
        paper_id: str,
        collection_ids: Optional[list[str]] = None,
    ) -> Any:
        params = self._with_collection_ids({}, collection_ids)
        return await self._get(
            f"/api/v1/papers/{paper_id}/bibtex", params=params or None
        )

    async def get_paper_content(
        self,
        paper_id: str,
        collection_ids: Optional[list[str]] = None,
    ) -> Any:
        params = self._with_collection_ids({}, collection_ids)
        return await self._get(
            f"/api/v1/papers/{paper_id}/content", params=params or None
        )

    # ---------------------------------------------------------------- facets

    async def get_facets(
        self,
        field: str,
        query: Optional[str] = None,
        limit: int = 20,
        collection_ids: Optional[list[str]] = None,
    ) -> Any:
        params: dict[str, Any] = {"field": field, "limit": limit}
        if query:
            params["q"] = query
        params = self._with_collection_ids(params, collection_ids)
        return await self._get("/api/v1/facets", params=params)

    # ---------------------------------------------------------------- RAG / transform

    async def query_rag(
        self,
        question: str,
        filter: Optional[str] = None,
        hybrid_weights: Optional[dict[str, float]] = None,
        collection_ids: Optional[list[str]] = None,
    ) -> Any:
        payload: dict[str, Any] = {"question": question}
        if filter:
            payload["filter"] = filter
        payload["hybrid_weights"] = hybrid_weights or {"full_text": 0.5, "dense": 0.5}
        if collection_ids:
            payload["collection_ids"] = [cid for cid in collection_ids if cid]
        return await self._post("/api/v1/query", payload, timeout=RAG_TIMEOUT)

    async def verbatim_transform(
        self,
        question: str,
        context: list[dict],
    ) -> Any:
        """Collection-agnostic: turn supplied context into a verbatim cited answer."""
        payload: dict[str, Any] = {"question": question, "context": context}
        return await self._post(
            "/api/v1/transform/verbatim", payload, timeout=RAG_TIMEOUT
        )
