from mcp.server.fastmcp import FastMCP

from .client import VerbatimClient


mcp = FastMCP("verbatim")
client = VerbatimClient.from_env()


@mcp.tool()
async def search_papers(query: str, year: int | None = None, limit: int = 10):
    """Search papers by query (and optional year)."""
    return await client.search_papers(query=query, year=year, limit=limit)


@mcp.tool()
async def get_paper(paper_id: str):
    """Get paper metadata by ID."""
    return await client.get_paper(paper_id)


@mcp.tool()
async def get_citation(paper_id: str):
    """Get BibTeX citation for a paper."""
    return await client.get_bibtex(paper_id)


@mcp.tool()
async def get_paper_content(paper_id: str):
    """Get full paper content by ID."""
    return await client.get_paper_content(paper_id)


@mcp.tool()
async def verbatim_transform(
    question: str,
    context: list[dict],
):
    """Turn any question + context documents into a verbatim answer with exact citations.

    Not limited to ACL papers - works with any text you provide.

    Args:
        question: The question to answer.
        context: List of documents. Each dict should have:
            - content (required): the text to cite from
            - title (optional): document title
            - source (optional): URL or reference
            - metadata (optional): any additional metadata
    """
    return await client.verbatim_transform(question, context)


@mcp.tool()
async def query_rag(question: str, filter: str | None = None):
    """Run a RAG query against the paper corpus.

    Args:
        question: The research question to answer.
        filter: Optional Milvus filter expression. Examples:
            - 'metadata["year"] == 2023' (papers from 2023)
            - 'metadata["year"] >= 2020 and metadata["year"] <= 2024'
            - 'json_contains(metadata["venue"], "acl")' (venue is stored as array)
            - 'metadata["booktitle"] == "Proceedings of ACL"'
            - 'json_contains(metadata["authors"], "John Smith")' (authors is stored as array)
    """
    return await client.query_rag(question, filter=filter)


@mcp.tool()
async def list_authors(query: str | None = None, limit: int = 20):
    """Search for authors by name. Supports fuzzy matching (typo tolerant).

    Args:
        query: Optional search string to filter authors (e.g., "vaswani", "smith")
        limit: Maximum number of results (default 20)

    Returns list of authors with paper counts.
    """
    return await client.get_facets("author", query, limit)


@mcp.tool()
async def list_venues(query: str | None = None, limit: int = 50):
    """Search for venues/conferences. Supports fuzzy matching.

    Args:
        query: Optional search string (e.g., "acl" finds "ACL", "NAACL", etc.)
        limit: Maximum number of results (default 50)

    Returns list of venues with paper counts.
    """
    return await client.get_facets("venue", query, limit)


@mcp.tool()
async def list_booktitles(query: str | None = None, limit: int = 50):
    """Search for booktitles. Supports fuzzy matching.

    Args:
        query: Optional search string (e.g., "acl", "emnlp")
        limit: Maximum number of results (default 50)

    Returns list of booktitles with paper counts.
    """
    return await client.get_facets("booktitle", query, limit)


@mcp.tool()
async def list_years(limit: int = 100):
    """List all publication years available in the corpus.

    Returns list of years with paper counts, sorted by count.
    """
    return await client.get_facets("year", None, limit)
