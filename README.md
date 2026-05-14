# Clinical triage agent

This project spawns an agent that uses data from ClinicalTrials.gov and PubMed to answer user questions on clinical trials.

## Basic idea
The user question is transformed by an LLM to queries to the public APIs of ClinicalTrials.gov and PubMed. The agent stops when it is satisfied that the top results are relevant for the user.