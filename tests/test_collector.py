import pytest
from src.collector.search import _build_url


def test_build_url_default():
    cfg = {
        "filter": {
            "workplace_types": ["remote"],
            "sort_by": "publishedDate",
            "search_term": "",
            "state": "",
            "city": "",
        }
    }
    url = _build_url(cfg)
    assert url == "https://portal.gupy.io/job-search/sortBy=publishedDate&workplaceTypes[]=remote"


def test_build_url_with_search():
    cfg = {
        "filter": {
            "workplace_types": ["remote"],
            "sort_by": "publishedDate",
            "search_term": "python",
            "state": "",
            "city": "",
        }
    }
    url = _build_url(cfg)
    assert "searchTerm=python" in url


def test_build_url_with_state():
    cfg = {
        "filter": {
            "workplace_types": ["remote"],
            "sort_by": "publishedDate",
            "search_term": "",
            "state": "SP",
            "city": "",
        }
    }
    url = _build_url(cfg)
    assert "state=SP" in url


def test_build_url_with_city():
    cfg = {
        "filter": {
            "workplace_types": ["remote"],
            "sort_by": "publishedDate",
            "search_term": "",
            "state": "",
            "city": "Sao Paulo",
        }
    }
    url = _build_url(cfg)
    assert "city=Sao Paulo" in url


def test_build_url_multiple_workplace_types():
    cfg = {
        "filter": {
            "workplace_types": ["remote", "hybrid"],
            "sort_by": "publishedDate",
            "search_term": "",
            "state": "",
            "city": "",
        }
    }
    url = _build_url(cfg)
    assert "workplaceTypes[]=remote&workplaceTypes[]=hybrid" in url
