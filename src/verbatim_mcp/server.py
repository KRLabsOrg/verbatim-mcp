from mcp.server.fastmcp import FastMCP

from .client import VerbatimClient


mcp = FastMCP("verbatim")
client = VerbatimClient.from_env()


# --------------------------------------------------------------------- collections


@mcp.tool()
async def list_collections():
    """List collections available to this API key.

    Returns a list of collection metadata (id, name, description, record_count,
    visibility, status). Use the collection id with the other tools' `collection_ids`
    parameter to scope queries.
    """
    return await client.list_collections()


@mcp.tool()
async def get_collection(collection_id: str):
    """Get metadata for a single collection by id."""
    return await client.get_collection(collection_id)


# --------------------------------------------------------------------- papers


@mcp.tool()
async def search_papers(
    query: str,
    year: int | None = None,
    limit: int = 10,
    collection_ids: list[str] | None = None,
    include_chunks: bool = False,
):
    """Search papers by query (and optional year).

    Args:
        query: Search string.
        year: Optional year filter.
        limit: Maximum results to return.
        collection_ids: Collections to search. Defaults to ['anthology']. Pass multiple
            for cross-collection searches (when other collections are available).
        include_chunks: When True, each result includes the retrieved chunks that
            contributed to its match in `matched_chunks` (list of {text, score}).
            Useful for feeding evidence directly into a local extractor or
            downstream summarizer. Free — no LLM, no quota cost.
    """
    return await client.search_papers(
        query=query,
        year=year,
        limit=limit,
        collection_ids=collection_ids,
        include_chunks=include_chunks,
    )


@mcp.tool()
async def get_paper(paper_id: str, collection_ids: list[str] | None = None):
    """Get paper metadata by id.

    collection_ids defaults to ['anthology'].
    """
    return await client.get_paper(paper_id, collection_ids=collection_ids)


@mcp.tool()
async def get_citation(paper_id: str, collection_ids: list[str] | None = None):
    """Get BibTeX citation for a paper.

    collection_ids defaults to ['anthology'].
    """
    return await client.get_bibtex(paper_id, collection_ids=collection_ids)


@mcp.tool()
async def get_paper_content(paper_id: str, collection_ids: list[str] | None = None):
    """Get full paper content (markdown) by id.

    collection_ids defaults to ['anthology'].
    """
    return await client.get_paper_content(paper_id, collection_ids=collection_ids)


# --------------------------------------------------------------------- RAG / transform


@mcp.tool()
async def query_rag(
    question: str,
    filter: str | None = None,
    collection_ids: list[str] | None = None,
):
    """Run a RAG query against the paper corpus.

    Args:
        question: The research question to answer.
        filter: Optional Milvus filter expression. Examples:
            - 'metadata["year"] == 2023' (papers from 2023)
            - 'metadata["year"] >= 2020 and metadata["year"] <= 2024'
            - 'json_contains(metadata["venue"], "acl")' (venue is stored as array)
            - 'json_contains(metadata["authors"], "John Smith")' (authors is stored as array)
        collection_ids: Collections to query. Defaults to ['anthology']. Pass multiple for
            cross-collection RAG (results will be retrieved from all named collections).
    """
    return await client.query_rag(question, filter=filter, collection_ids=collection_ids)


@mcp.tool()
async def verbatim_transform(
    question: str,
    context: list[dict],
):
    """Turn any question + context documents into a verbatim answer with exact citations.

    Collection-agnostic — works with any text you provide.

    Args:
        question: The question to answer.
        context: List of documents. Each dict should have:
            - content (required): the text to cite from
            - title (optional): document title
            - source (optional): URL or reference
            - metadata (optional): any additional metadata
    """
    return await client.verbatim_transform(question, context)


# --------------------------------------------------------------------- facets / browse


@mcp.tool()
async def list_authors(
    query: str | None = None,
    limit: int = 20,
    collection_ids: list[str] | None = None,
):
    """Search authors by name (fuzzy, typo-tolerant). Per-collection counts.

    collection_ids defaults to ['anthology']. Facets are returned for the first
    collection only (counts are per-collection).
    """
    return await client.get_facets("author", query, limit, collection_ids=collection_ids)


@mcp.tool()
async def list_venues(
    query: str | None = None,
    limit: int = 50,
    collection_ids: list[str] | None = None,
):
    """Search venues/conferences (fuzzy). Per-collection counts.

    collection_ids defaults to ['anthology'].
    """
    return await client.get_facets("venue", query, limit, collection_ids=collection_ids)


@mcp.tool()
async def list_booktitles(
    query: str | None = None,
    limit: int = 50,
    collection_ids: list[str] | None = None,
):
    """Search booktitles (fuzzy). Per-collection counts.

    collection_ids defaults to ['anthology'].
    """
    return await client.get_facets("booktitle", query, limit, collection_ids=collection_ids)


@mcp.tool()
async def list_years(
    limit: int = 100,
    collection_ids: list[str] | None = None,
):
    """List publication years available in the collection with paper counts.

    collection_ids defaults to ['anthology'].
    """
    return await client.get_facets("year", None, limit, collection_ids=collection_ids)
