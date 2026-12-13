from fs_tools import read_file, list_files, write_file, search_in_file
from docx import Document

def test_original_read_write_search(tmp_path):
    p = tmp_path / 'nested' / 'sample.txt'
    assert write_file(str(p), 'Python and PYTHON')['bytes_written'] == 17
    r = read_file(str(p))
    assert r['metadata']['character_count'] == 17 and r['filename'] == p.name
    assert search_in_file(str(p), 'python')['match_count'] == 2
    assert list_files(str(p.parent), 'TXT')[0]['size_bytes'] == 17

def test_errors_and_bom(tmp_path):
    p = tmp_path / 'x.md'; p.write_bytes(b'\xef\xbb\xbf# Heading')
    assert read_file(str(p))['content'] == '# Heading'
    assert not read_file(str(tmp_path / 'missing'))['success']
    assert not write_file(str(tmp_path / 'x.pdf'), 'bad')['success']
    assert not search_in_file(str(p), '')['success']
    big = tmp_path / 'big.txt'
    with big.open('wb') as f: f.truncate(10*1024*1024+1)
    assert not read_file(str(big))['success']

def test_docx_plain_and_structured(tmp_path):
    p = tmp_path / 'x.docx'; d = Document(); d.add_heading('Policy', 1)
    d.add_paragraph('Rules'); t = d.add_table(rows=1, cols=2)
    t.cell(0,0).text='Meal'; t.cell(0,1).text='$75'; d.save(p)
    assert read_file(str(p))['content'] == 'Policy\nRules\nMeal | $75'
    s = read_file(str(p), structured=True)['content']
    assert '## Policy' in s and '| Meal | $75 |' in s

def test_pdf_plain_and_structured(tmp_path):
    import fitz
    p = tmp_path / 'x.pdf'; d=fitz.open(); page=d.new_page()
    page.insert_text((50,50),'Policy',fontsize=18); page.insert_text((50,80),'Rules',fontsize=11)
    d.save(p); d.close()
    assert 'Policy' in read_file(str(p))['content']
    assert '# Policy' in read_file(str(p), structured=True)['content']
