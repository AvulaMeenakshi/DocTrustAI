from qa_engine import evidence_catalog, resolve_selections, validate_claims, normalized_terms


def test_model_selected_evidence_preserves_original_text():
    chunks = [dict(chunk_id='a:0', heading_path='Office', content='The office closes at 6 p.m.')]
    catalog = evidence_catalog(chunks)
    claims = resolve_selections([{'evidence_id': 'e0'}], catalog)
    assert validate_claims(claims, chunks)[0][0]['quote'] == 'The office closes at 6 p.m.'
    assert not validate_claims(resolve_selections([{'evidence_id': 'unknown'}], catalog), chunks)[0]
    assert normalized_terms('ＦＵＬＬ') == normalized_terms('full')
