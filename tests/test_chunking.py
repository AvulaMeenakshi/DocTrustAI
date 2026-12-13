from rag_pipeline import chunk_fixed, chunk_structure, rrf

DOC = """# Travel Policy

## Meals

Employees can claim up to $75 per day for meals.

| Region | Limit |
|---|---|
| Domestic | $75 |
| International | $95 |
| High-cost | $110 |

## Lodging

Hotels are capped at $220 per night.
"""


def test_heading_path_is_attached_to_every_chunk():
    chunks = chunk_structure(DOC)
    assert [h for h, _ in chunks] == ["Travel Policy > Meals", "Travel Policy > Lodging"]


def test_tables_are_never_split_even_when_the_section_is_oversized():
    chunks = chunk_structure(DOC, max_chars=40)
    table_chunks = [b for _, b in chunks if "| Region |" in b]
    assert len(table_chunks) == 1
    assert all(row in table_chunks[0] for row in ("| Domestic |", "| International |", "| High-cost |"))


def test_oversized_sections_repeat_their_heading_path():
    chunks = chunk_structure(DOC, max_chars=40)
    assert [h for h, _ in chunks].count("Travel Policy > Meals") >= 2


def test_fixed_chunking_ignores_structure():
    chunks = chunk_fixed(DOC, size=60, overlap=10)
    assert {h for h, _ in chunks} == {"Fixed"}
    assert not any("| Region |" in b and "| High-cost |" in b for _, b in chunks)   # the table gets cut


def test_rrf_rewards_agreement_between_rankers():
    fused = rrf([["a", "b", "c"], ["b", "d", "a"]])
    assert fused["b"] > fused["a"] > fused["c"]
    assert fused["b"] > fused["d"]
