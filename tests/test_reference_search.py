"""Source relevance and excerpt bounds for the public search fallback."""

import json

import pytest

from intentaware.delegation import DelegationConfig, PublicWebRetriever


@pytest.mark.parametrize("query,module", [
    ("Python csv reader quoted fields", "csv"),
    ("In Python, how does pathlib.Path resolve relative paths?", "pathlib"),
    ("Explain Python 3.11 argparse flags", "argparse"),
])
def test_named_module_uses_verified_document_body_when_search_is_empty(query, module):
    page = f"https://docs.python.org/3/library/{module}.html"
    body = "Navigation links. " * 200 + query + " and examples. Additional examples."
    requests = []

    def serve(url, headers, timeout):
        requests.append(url)
        if "duckduckgo.com" in url:
            assert headers["Accept-Language"].startswith("en")
            return b"<html></html>", "text/html"
        assert url == page
        return f"<html><title>Module</title><body>{body}</body></html>".encode(), "text/html"

    documents = PublicWebRetriever(DelegationConfig(max_excerpt_chars=250), http_get=serve).retrieve(query)
    assert len(requests) == 2 and len(documents) == 1
    doc = documents[0]
    assert doc.url == page and query in doc.excerpt
    assert doc.excerpt in body and len(doc.excerpt) <= 250


def test_irrelevant_encyclopedia_matches_do_not_get_fetched():
    def serve(url, headers, timeout):
        if "duckduckgo.com" in url:
            return b"<html></html>", "text/html"
        assert "en.wikipedia.org/w/api.php" in url
        matches = [{"title": "Serialization"}, {"title": "URI fragment"}]
        return json.dumps({"query": {"search": matches}}).encode(), "application/json"

    assert PublicWebRetriever(http_get=serve).retrieve("Compare quoted spreadsheet fields") == []


def test_no_source_if_official_page_cannot_be_retrieved():
    def serve(url, headers, timeout):
        if "duckduckgo.com" in url:
            return b"", "text/html"
        assert url == "https://docs.python.org/3/library/json.html"
        raise TimeoutError

    assert PublicWebRetriever(http_get=serve).retrieve("Python json parsing") == []


def test_chinese_search_keeps_the_query_language():
    def serve(url, headers, timeout):
        if "duckduckgo.com" in url:
            assert headers["Accept-Language"].startswith("zh")
            return b"", "text/html"
        assert "zh.wikipedia.org/w/api.php" in url
        return b'{"query": {"search": []}}', "application/json"

    assert PublicWebRetriever(http_get=serve).retrieve("什么是文件格式") == []
