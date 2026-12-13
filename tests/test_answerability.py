import pytest
from qa_engine import validate_question_identifiers, evidence_catalog, resolve_selections, LIVE_INSTRUCTION

@pytest.mark.parametrize('question,heading,body,accepted', [
    ('What was 2031 enrollment?', '2030 enrollment', 'Enrollment was 400 students.', False),
    ('What is the R7 maintenance interval?', 'R8 maintenance', 'Inspect every month.', False),
    ('What was 2031 enrollment?', '2031 enrollment', 'Enrollment was 400 students.', True),
    ('How often is inspection required?', 'Maintenance', 'Inspect every month.', True),
])
def test_explicit_qualifiers(question, heading, body, accepted):
    chunks = [dict(chunk_id='x:0', heading_path=heading, content=body)]
    claims = resolve_selections([{'evidence_id':'e0'}], evidence_catalog(chunks))
    assert bool(validate_question_identifiers(question, claims, chunks)) == accepted

def test_prompt_requires_scope_and_refusal():
    for term in ('population', 'time period', 'process', 'unstated applicability', '{"claims": []}'):
        assert term in LIVE_INSTRUCTION

from qa_engine import subject_conflict, compact_catalog, extractive_claims

@pytest.mark.parametrize('question,heading,body,conflict', [
    ('How often are safety inspections conducted?', 'Equipment', 'Routine inspections are conducted weekly.', True),
    ('How often are safety inspections conducted?', 'Safety inspections', 'Inspections are conducted weekly.', False),
    ('How long are customer records retained?', 'Archive', 'Supplier records are retained for six years.', True),
    ('How long are customer records retained?', 'Customer records', 'Records are retained for six years.', False),
])
def test_partial_subject_conflict(question, heading, body, conflict):
    chunks = [dict(chunk_id='x:0', heading_path=heading, content=body)]
    claims = resolve_selections([{'evidence_id':'e0'}], evidence_catalog(chunks))
    assert subject_conflict(question, claims, chunks) == conflict


def test_compact_catalog_preserves_units():
    chunks = [dict(chunk_id='x:0', heading_path='Archive', content='First sentence. Second sentence.')]
    catalog = evidence_catalog(chunks)
    assert compact_catalog(catalog) == {'Archive': {'e0': 'First sentence.', 'e1': 'Second sentence.'}}


def test_offline_interrogative_not_required_in_evidence():
    chunks = [dict(chunk_id='x:0', heading_path='Archive', content='Customer records are retained for six years.')]
    assert extractive_claims('How long are customer records retained?', chunks)

from qa_engine import needs_semantic_check, verify_selected_evidence

@pytest.mark.parametrize('question,body,needs_check', [
    ('What is the equipment inspection deadline?', 'Expense submission deadline is Friday.', True),
    ('What is the equipment inspection deadline?', 'Equipment inspection deadline is Friday.', False),
    ('How much does admission cost?', 'Entry fee is $20.', True),
])
def test_semantic_check_routing(question, body, needs_check):
    chunks = [dict(chunk_id='x:0', heading_path='Policy', content=body)]
    claims = resolve_selections([{'evidence_id':'e0'}], evidence_catalog(chunks))
    assert needs_semantic_check(question, claims, chunks) == needs_check

@pytest.mark.parametrize('raw,expected', [('{"supported":true}', True), ('{"supported":false}', False), ('{"supported":"true"}', False), ('invalid', False)])
def test_semantic_verifier_fails_closed(raw, expected):
    chunks = [dict(chunk_id='x:0', heading_path='Policy', content='Entry fee is $20.')]
    claims = resolve_selections([{'evidence_id':'e0'}], evidence_catalog(chunks))
    assert verify_selected_evidence(lambda s,p: raw, 'How much does admission cost?', claims, chunks)[0] == expected


def test_offline_single_subject_length():
    chunks = [dict(chunk_id='x:0', heading_path='Access', content='Passcodes must be at least 12 characters long.')]
    assert extractive_claims('How long must passcodes be?', chunks)
