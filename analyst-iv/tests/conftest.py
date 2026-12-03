from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]  # the repository root


@pytest.fixture
def fixture_dir() -> Path:
    return ROOT / "referee" / "tests" / "data" / "hybrid_offer_page_5000"


@pytest.fixture
def spec_path() -> Path:
    return ROOT / "referee" / "examples" / "offer-page-results.yaml"
