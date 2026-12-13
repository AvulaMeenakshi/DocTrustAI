from qa_engine import validate_claims

def test_contradiction_rejected():
    quote = 'Employees are permitted to work remotely.'
    chunks = [dict(chunk_id='x:0', content=quote, heading_path='Remote work')]
    claim = dict(chunk_id='x:0', quote=quote, text='Employees are prohibited from working remotely.')
    assert not validate_claims([claim], chunks)[0]
    assert validate_claims([dict(claim, text=quote)], chunks)[0]
