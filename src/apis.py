"""API wrappers for ClinicalTrials.gov and PubMed"""

import json
import xml.etree.ElementTree as ET

import requests

CLINICALTRIALS_URL = "https://clinicaltrials.gov/api/v2/studies"
PUBMED_ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
PUBMED_EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"


def _search_clinicaltrials(query: str, phase: str = None, status: str = None) -> list[dict]:
    params = {
        "query.term": query,
        "pageSize": 10,
        "format": "json",
    }
    if phase and phase != "ANY":
        # v2 API uses aggFilters for phase, not filter.phase
        params["aggFilters"] = f"phase:{phase.lower().replace('_', '')}"
    if status and status != "ANY":
        params["filter.overallStatus"] = status

    resp = requests.get(CLINICALTRIALS_URL, params=params, timeout=15)
    resp.raise_for_status()

    results = []
    for study in resp.json().get("studies", []):
        proto = study.get("protocolSection", {})
        ident = proto.get("identificationModule", {})
        status_mod = proto.get("statusModule", {})
        design = proto.get("designModule", {})
        conditions_mod = proto.get("conditionsModule", {})
        interventions_mod = proto.get("armsInterventionsModule", {})
        desc = proto.get("descriptionModule", {})

        results.append({
            "nct_id": ident.get("nctId", ""),
            "title": ident.get("briefTitle", ""),
            "status": status_mod.get("overallStatus", ""),
            "phase": design.get("phases", []),
            "conditions": conditions_mod.get("conditions", []),
            "interventions": [i.get("name") for i in interventions_mod.get("interventions", [])],
            "summary": desc.get("briefSummary", ""),
        })
    return results


def _search_pubmed(query: str, max_results: int = 10) -> list[dict]:
    max_results = min(max_results, 20)

    search_resp = requests.get(PUBMED_ESEARCH_URL, params={
        "db": "pubmed",
        "term": query,
        "retmax": max_results,
        "retmode": "json",
    }, timeout=15)
    search_resp.raise_for_status()
    ids = search_resp.json().get("esearchresult", {}).get("idlist", [])

    if not ids:
        return []

    fetch_resp = requests.get(PUBMED_EFETCH_URL, params={
        "db": "pubmed",
        "id": ",".join(ids),
        "retmode": "xml",
        "rettype": "abstract",
    }, timeout=15)
    fetch_resp.raise_for_status()

    results = []
    for article in ET.fromstring(fetch_resp.text).findall(".//PubmedArticle"):
        citation = article.find("MedlineCitation")
        art = citation.find("Article")

        pmid = citation.findtext("PMID", "")
        title = art.findtext("ArticleTitle", "")
        journal = art.findtext("Journal/Title", "")
        year = (
            art.findtext("Journal/JournalIssue/PubDate/Year")
            or art.findtext("Journal/JournalIssue/PubDate/MedlineDate", "")[:4]
        )

        authors = []
        for author in art.findall("AuthorList/Author"):
            last = author.findtext("LastName", "")
            fore = author.findtext("ForeName", "")
            if last:
                authors.append(f"{last} {fore}".strip())

        # Structured abstracts have multiple AbstractText elements with Label attributes
        abstract = " ".join(
            ((p.get("Label", "") + ": ") if p.get("Label") else "") + (p.text or "")
            for p in art.findall("Abstract/AbstractText")
        ).strip()

        results.append({
            "pmid": pmid,
            "title": title,
            "authors": authors,
            "journal": journal,
            "year": year,
            "abstract": abstract,
        })
    return results


def dispatch_tool(name: str, input: dict) -> str:
    if name == "search_clinicaltrials":
        results = _search_clinicaltrials(
            query=input["query"],
            phase=input.get("phase"),
            status=input.get("status"),
        )
    elif name == "search_pubmed":
        results = _search_pubmed(
            query=input["query"],
            max_results=input.get("max_results", 10),
        )
    else:
        return json.dumps({"error": f"Unknown tool: {name}"})
    return json.dumps(results)
