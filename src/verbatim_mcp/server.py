from mcp.server.fastmcp import FastMCP

from .client import VerbatimClient


mcp = FastMCP("verbatim")
client = VerbatimClient.from_env()


# --------------------------------------------------------------------- catalogs


@mcp.tool()
async def list_catalogs():
    """List catalogs available to this API key.

    Returns a list of catalog metadata (id, name, description, record_count,
    visibility, status). Use the catalog id with the other tools' `catalog_ids`
    parameter to scope queries.
    """
    return await client.list_catalogs()


@mcp.tool()
async def get_catalog(catalog_id: str):
    """Get metadata for a single catalog by id."""
    return await client.get_catalog(catalog_id)


# --------------------------------------------------------------------- papers


@mcp.tool()
async def search_papers(
    query: str,
    year: int | None = None,
    limit: int = 10,
    catalog_ids: list[str] | None = None,
):
    """Search papers by query (and optional year).

    Args:
        query: Search string.
        year: Optional year filter.
        limit: Maximum results to return.
        catalog_ids: Catalogs to search. Defaults to ['anthology']. Pass multiple
            for cross-catalog searches (when other catalogs are available).
    """
    return await client.search_papers(
        query=query, year=year, limit=limit, catalog_ids=catalog_ids
    )


@mcp.tool()
async def get_paper(paper_id: str, catalog_ids: list[str] | None = None):
    """Get paper metadata by id.

    catalog_ids defaults to ['anthology'].
    """
    return await client.get_paper(paper_id, catalog_ids=catalog_ids)


@mcp.tool()
async def get_citation(paper_id: str, catalog_ids: list[str] | None = None):
    """Get BibTeX citation for a paper.

    catalog_ids defaults to ['anthology'].
    """
    return await client.get_bibtex(paper_id, catalog_ids=catalog_ids)


@mcp.tool()
async def get_paper_content(paper_id: str, catalog_ids: list[str] | None = None):
    """Get full paper content (markdown) by id.

    catalog_ids defaults to ['anthology'].
    """
    return await client.get_paper_content(paper_id, catalog_ids=catalog_ids)


# --------------------------------------------------------------------- RAG / transform


@mcp.tool()
async def query_rag(
    question: str,
    filter: str | None = None,
    catalog_ids: list[str] | None = None,
):
    """Run a RAG query against the paper corpus.

    Args:
        question: The research question to answer.
        filter: Optional Milvus filter expression. Examples:
            - 'metadata["year"] == 2023' (papers from 2023)
            - 'metadata["year"] >= 2020 and metadata["year"] <= 2024'
            - 'json_contains(metadata["venue"], "acl")' (venue is stored as array)
            - 'json_contains(metadata["authors"], "John Smith")' (authors is stored as array)
        catalog_ids: Catalogs to query. Defaults to ['anthology']. Pass multiple for
            cross-catalog RAG (results will be retrieved from all named catalogs).
    """
    return await client.query_rag(question, filter=filter, catalog_ids=catalog_ids)


@mcp.tool()
async def verbatim_transform(
    question: str,
    context: list[dict],
):
    """Turn any question + context documents into a verbatim answer with exact citations.

    Catalog-agnostic — works with any text you provide.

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
    catalog_ids: list[str] | None = None,
):
    """Search authors by name (fuzzy, typo-tolerant). Per-catalog counts.

    catalog_ids defaults to ['anthology']. Facets are returned for the first
    catalog only (counts are per-catalog).
    """
    return await client.get_facets("author", query, limit, catalog_ids=catalog_ids)


@mcp.tool()
async def list_venues(
    query: str | None = None,
    limit: int = 50,
    catalog_ids: list[str] | None = None,
):
    """Search venues/conferences (fuzzy). Per-catalog counts.

    catalog_ids defaults to ['anthology'].
    """
    return await client.get_facets("venue", query, limit, catalog_ids=catalog_ids)


@mcp.tool()
async def list_booktitles(
    query: str | None = None,
    limit: int = 50,
    catalog_ids: list[str] | None = None,
):
    """Search booktitles (fuzzy). Per-catalog counts.

    catalog_ids defaults to ['anthology'].
    """
    return await client.get_facets("booktitle", query, limit, catalog_ids=catalog_ids)


@mcp.tool()
async def list_years(
    limit: int = 100,
    catalog_ids: list[str] | None = None,
):
    """List publication years available in the catalog with paper counts.

    catalog_ids defaults to ['anthology'].
    """
    return await client.get_facets("year", None, limit, catalog_ids=catalog_ids)
