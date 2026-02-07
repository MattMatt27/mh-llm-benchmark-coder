"""Structured web verification protocols for benchmark coding.

These are NOT open-ended web searches. Each tool implements a specific
verification protocol with structured input/output.
"""

import os

import requests

from .providers.base import ToolDefinition

# --- Tool Definitions ---

PEER_REVIEW_TOOL = ToolDefinition(
    name="check_peer_review",
    description=(
        "Check whether a paper has been published in a peer-reviewed venue. "
        "Searches for the paper title and returns publication venue information."
    ),
    parameters={
        "type": "object",
        "properties": {
            "paper_title": {
                "type": "string",
                "description": "The title of the paper to search for.",
            },
        },
        "required": ["paper_title"],
        "additionalProperties": False,
    },
)

REPOSITORY_TOOL = ToolDefinition(
    name="check_repository",
    description=(
        "Check whether a code or data repository URL is accessible. "
        "Returns the HTTP status and basic page info."
    ),
    parameters={
        "type": "object",
        "properties": {
            "url": {
                "type": "string",
                "description": "The repository URL to check.",
            },
        },
        "required": ["url"],
        "additionalProperties": False,
    },
)

AFFILIATION_TOOL = ToolDefinition(
    name="check_affiliation",
    description=(
        "Look up an organization to determine if it is academic, industry, "
        "government, or nonprofit. Searches for the organization name."
    ),
    parameters={
        "type": "object",
        "properties": {
            "organization_name": {
                "type": "string",
                "description": "The name of the organization to classify.",
            },
        },
        "required": ["organization_name"],
        "additionalProperties": False,
    },
)

VERIFICATION_TOOLS = [PEER_REVIEW_TOOL, REPOSITORY_TOOL, AFFILIATION_TOOL]


# --- Tool Execution ---

def execute_verification_tool(name: str, arguments: dict) -> str:
    """Execute a verification tool call and return the result as a string."""
    if name == "check_peer_review":
        return _check_peer_review(arguments["paper_title"])
    elif name == "check_repository":
        return _check_repository(arguments["url"])
    elif name == "check_affiliation":
        return _check_affiliation(arguments["organization_name"])
    else:
        return f"Unknown verification tool: {name}"


def _check_peer_review(paper_title: str) -> str:
    """Search for a paper to determine peer review status.

    Uses Google Custom Search API if available, falls back to a
    Semantic Scholar API lookup.
    """
    # Try Semantic Scholar API (free, no key required)
    try:
        resp = requests.get(
            "https://api.semanticscholar.org/graph/v1/paper/search",
            params={"query": paper_title, "limit": 3, "fields": "title,venue,year,externalIds,publicationVenue"},
            timeout=15,
        )
        if resp.status_code == 200:
            data = resp.json()
            results = data.get("data", [])
            if results:
                entries = []
                for r in results:
                    venue = r.get("venue", "")
                    pub_venue = r.get("publicationVenue") or {}
                    venue_type = pub_venue.get("type", "unknown")
                    entries.append(
                        f"Title: {r.get('title', '')}\n"
                        f"Venue: {venue}\n"
                        f"Venue type: {venue_type}\n"
                        f"Year: {r.get('year', '')}\n"
                        f"DOI: {(r.get('externalIds') or {}).get('DOI', 'N/A')}"
                    )
                return (
                    f"Semantic Scholar results for '{paper_title}':\n\n"
                    + "\n---\n".join(entries)
                )
            return f"No results found on Semantic Scholar for '{paper_title}'."
    except requests.RequestException as e:
        return f"Semantic Scholar lookup failed: {e}"

    return "Could not verify peer review status. No search API available."


def _check_repository(url: str) -> str:
    """Check if a repository URL is accessible."""
    try:
        resp = requests.head(url, timeout=15, allow_redirects=True)
        status = resp.status_code
        final_url = resp.url

        if status == 200:
            return (
                f"Repository accessible.\n"
                f"URL: {url}\n"
                f"Final URL: {final_url}\n"
                f"Status: {status}"
            )
        elif status == 404:
            return (
                f"Repository NOT found (404).\n"
                f"URL: {url}"
            )
        else:
            return (
                f"Repository returned status {status}.\n"
                f"URL: {url}\n"
                f"Final URL: {final_url}"
            )
    except requests.RequestException as e:
        return f"Could not reach repository: {url}\nError: {e}"


def _check_affiliation(organization_name: str) -> str:
    """Look up an organization to classify it.

    Uses Semantic Scholar author search or a simple heuristic.
    """
    name_lower = organization_name.lower()

    # Simple heuristic classification
    academic_keywords = [
        "university", "college", "institute of technology", "école",
        "universität", "universidad", "MIT", "ETH", "school of medicine",
        "medical center", "medical school", "hospital",
    ]
    government_keywords = [
        "national institute", "NIH", "CDC", "FDA", "department of",
        "ministry", "veterans affairs", "VA ", "national laboratory",
        "DARPA", "NIST",
    ]
    nonprofit_keywords = [
        "foundation", "association", "society", "organization",
        "institute",  # standalone institutes are often nonprofits
    ]
    industry_keywords = [
        "inc", "corp", "ltd", "llc", "gmbh", "google", "microsoft",
        "meta", "amazon", "apple", "openai", "anthropic", "deepmind",
        "technologies", "labs",
    ]

    categories = []
    for kw in academic_keywords:
        if kw.lower() in name_lower:
            categories.append("academic")
            break
    for kw in government_keywords:
        if kw.lower() in name_lower:
            categories.append("government")
            break
    for kw in nonprofit_keywords:
        if kw.lower() in name_lower:
            categories.append("nonprofit")
            break
    for kw in industry_keywords:
        if kw.lower() in name_lower:
            categories.append("industry")
            break

    if not categories:
        categories.append("unknown")

    return (
        f"Organization: {organization_name}\n"
        f"Likely classification: {', '.join(categories)}\n"
        f"Note: Based on name heuristics. Verify against paper affiliations."
    )
