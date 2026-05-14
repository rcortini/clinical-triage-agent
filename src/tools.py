TOOLS = [
    {
        "name": "search_clinicaltrials",
        "description": (
            "Search ClinicalTrials.gov for trials matching a query. "
            "Use specific medical terms and drug names. Returns up to 10 trial records "
            "with NCT ID, title, phase, status, conditions, interventions, and brief summary. "
            "Use the optional filters to narrow by phase or status when relevant."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query, e.g. 'dapagliflozin chronic kidney disease'",
                },
                "phase": {
                    "type": "string",
                    "enum": ["PHASE1", "PHASE2", "PHASE3", "PHASE4", "ANY"],
                    "description": "Filter by trial phase. Use ANY if not relevant.",
                },
                "status": {
                    "type": "string",
                    "enum": ["RECRUITING", "ACTIVE_NOT_RECRUITING", "COMPLETED", "ANY"],
                    "description": "Filter by trial status. Use ANY if not relevant.",
                },
            },
            "required": ["query"],
        },
    },
    {
        "name": "search_pubmed",
        "description": (
            "Search PubMed for biomedical literature matching a query. "
            "Use for methodology questions, published trial results, or review articles. "
            "Returns up to 10 paper records with PMID, title, authors, journal, year, and abstract."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query in PubMed syntax or natural language.",
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum results to return, default 10, max 20.",
                },
            },
            "required": ["query"],
        },
    },
    {
        "name": "finalize_answer",
        "description": (
            "Call this when you have enough evidence to answer the user's question. "
            "Provide a concise summary, the list of trials and papers you used as evidence, "
            "and a confidence assessment. Do not call this until you have actually retrieved evidence."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "summary": {
                    "type": "string",
                    "description": "2-4 sentence answer to the user's question, grounded in retrieved evidence.",
                },
                "trials": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "nct_id": {"type": "string"},
                            "title": {"type": "string"},
                            "relevance": {"type": "string", "description": "Why this trial is relevant."},
                        },
                        "required": ["nct_id", "title", "relevance"],
                    },
                    "description": "List of trials cited as evidence. Use only NCT IDs from search_clinicaltrials results.",
                },
                "papers": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "pmid": {"type": "string"},
                            "title": {"type": "string"},
                            "relevance": {"type": "string"},
                        },
                        "required": ["pmid", "title", "relevance"],
                    },
                    "description": "List of papers cited as evidence. Use only PMIDs from search_pubmed results.",
                },
                "confidence": {
                    "type": "string",
                    "enum": ["high", "medium", "low"],
                    "description": "Confidence in the answer based on evidence quality and coverage.",
                },
                "caveats": {
                    "type": "string",
                    "description": "Any limitations: missing data, unclear evidence, conflicting results.",
                },
            },
            "required": ["summary", "trials", "papers", "confidence", "caveats"],
        },
    },
]