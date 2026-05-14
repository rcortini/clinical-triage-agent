import json
from unittest.mock import MagicMock, patch

from apis import dispatch_tool


def _mock_response(json_data=None, text=None):
    resp = MagicMock()
    resp.json.return_value = json_data or {}
    resp.text = text or ""
    resp.raise_for_status = MagicMock()
    return resp


CT_RESPONSE = {
    "studies": [
        {
            "protocolSection": {
                "identificationModule": {"nctId": "NCT12345678", "briefTitle": "Test Trial"},
                "statusModule": {"overallStatus": "RECRUITING"},
                "designModule": {"phases": ["PHASE3"]},
                "conditionsModule": {"conditions": ["Diabetes"]},
                "armsInterventionsModule": {"interventions": [{"name": "Drug A"}]},
                "descriptionModule": {"briefSummary": "A test trial."},
            }
        }
    ]
}

PUBMED_ESEARCH_RESPONSE = {"esearchresult": {"idlist": ["12345678"]}}

PUBMED_EFETCH_XML = """<?xml version="1.0"?>
<PubmedArticleSet>
  <PubmedArticle>
    <MedlineCitation>
      <PMID>12345678</PMID>
      <Article>
        <ArticleTitle>Test Paper</ArticleTitle>
        <Journal>
          <Title>Test Journal</Title>
          <JournalIssue><PubDate><Year>2024</Year></PubDate></JournalIssue>
        </Journal>
        <AuthorList>
          <Author><LastName>Smith</LastName><ForeName>John</ForeName></Author>
        </AuthorList>
        <Abstract><AbstractText>Test abstract.</AbstractText></Abstract>
      </Article>
    </MedlineCitation>
  </PubmedArticle>
</PubmedArticleSet>"""


def test_dispatch_clinicaltrials():
    with patch("apis.requests.get", return_value=_mock_response(json_data=CT_RESPONSE)):
        result = json.loads(dispatch_tool("search_clinicaltrials", {"query": "diabetes"}))

    assert len(result) == 1
    trial = result[0]
    assert trial["nct_id"] == "NCT12345678"
    assert trial["title"] == "Test Trial"
    assert trial["status"] == "RECRUITING"
    assert trial["phase"] == ["PHASE3"]
    assert trial["conditions"] == ["Diabetes"]
    assert trial["interventions"] == ["Drug A"]
    assert trial["summary"] == "A test trial."


def test_dispatch_pubmed():
    esearch_mock = _mock_response(json_data=PUBMED_ESEARCH_RESPONSE)
    efetch_mock = _mock_response(text=PUBMED_EFETCH_XML)

    with patch("apis.requests.get", side_effect=[esearch_mock, efetch_mock]):
        result = json.loads(dispatch_tool("search_pubmed", {"query": "diabetes metformin"}))

    assert len(result) == 1
    paper = result[0]
    assert paper["pmid"] == "12345678"
    assert paper["title"] == "Test Paper"
    assert paper["journal"] == "Test Journal"
    assert paper["year"] == "2024"
    assert paper["authors"] == ["Smith John"]
    assert paper["abstract"] == "Test abstract."


def test_dispatch_unknown_tool():
    result = json.loads(dispatch_tool("nonexistent_tool", {}))
    assert "error" in result
