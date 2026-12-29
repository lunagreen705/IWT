"""Real browser local DOCX import; roundtrip original words and explicit V6 notes."""
import hashlib,json,os,tempfile,zipfile
from pathlib import Path
from xml.sax.saxutils import escape
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
NS='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
def paragraph(s):return '<w:p><w:r><w:t xml:space="preserve">'+escape(s)+'</w:t></w:r></w:p>'
def make(path,xml,method=zipfile.ZIP_DEFLATED,macro=False):
    with zipfile.ZipFile(path,'w',compression=method) as z:
        z.writestr('word/document.xml',xml)
        z.writestr('word/header1.xml','NOT BODY')
        if macro:z.writestr('word/vbaProject.bin',b'never execute')
def main():
    with tempfile.TemporaryDirectory(prefix='iwt-docx-') as temp:
        root=Path(temp);src=root/'sample.docx';bad=root/'corrupt.docx';macro=root/'macro.docx';dtd=root/'dtd.docx';stored=root/'stored.docx'
        ps=['CH01_SC01｜技術樣本','埃斯特：原話［顯色：暖橙］','（動作）僅備忘','奧蕾莉亞','另一句。','【玩家選項】未定','A. 保留文字','下一場：CH01_SC02','CH01_SC02｜次場','維拉：第二場']
        xml=f'<w:document xmlns:w="{NS}"><w:body>'+''.join(map(paragraph,ps))+'<w:p><w:r><w:t>左</w:t><w:tab/><w:t>右</w:t><w:br/><w:t>續行</w:t></w:r></w:p><w:p><w:del><w:r><w:delText>DELETED</w:delText></w:r></w:del><w:ins><w:r><w:t>VISIBLE</w:t></w:r></w:ins></w:p><w:tbl><w:tr><w:tc>'+paragraph('第一格')+'</w:tc><w:tc>'+paragraph('第二格')+'</w:tc></w:tr></w:tbl></w:body></w:document>'
        make(src,xml);make(stored,xml,zipfile.ZIP_STORED);make(macro,xml,macro=True);make(dtd,'<!DOCTYPE x [<!ENTITY ext SYSTEM "https://invalid.example/never">]>'+xml)
        corrupt=bytearray(src.read_bytes());pos=corrupt.index(b'PK\x01\x02');corrupt[pos+16]^=1;bad.write_bytes(corrupt)
        digest=hashlib.sha256(src.read_bytes()).hexdigest()
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox','--disable-dev-shm-usage'])
            page=browser.new_page(accept_downloads=True,viewport={'width':1440,'height':900});errors=[];req=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:req.append(r.url));page.on('dialog',lambda d:d.accept())
            page.goto((ROOT/'editor/index.html').as_uri());page.locator('#manuscript-open').click();page.locator('#manuscript-file').set_input_files(src)
            page.wait_for_function("document.getElementById('manuscript-source').textContent.includes('Word 正文')")
            raw=page.locator('#manuscript-text').input_value();assert '埃斯特：原話［顯色：暖橙］' in raw;assert '左\t右\n續行' in raw;assert '第一格\t第二格' in raw;assert 'VISIBLE' in raw and 'DELETED' not in raw and 'NOT BODY' not in raw
            page.locator('#manuscript-mode').select_option('v6');page.locator('#manuscript-preview').click()
            assert '2 場' in page.locator('#manuscript-result').inner_text(),page.locator('#manuscript-result').inner_text()
            page.locator('#manuscript-adopt').click()
            with page.expect_download() as event:page.locator('#manuscript-notes').click()
            notes=root/'notes.json';event.value.save_as(notes);meta=json.loads(notes.read_text());assert any(n['source'].endswith('［顯色：暖橙］') for n in meta['notes']);assert any(n['kind']=='choice' for n in meta['notes'])
            with page.expect_download() as event:page.locator('#save').click()
            output=root/'draft.json';event.value.save_as(output);draft=json.loads(output.read_text())
            assert draft['scenes'][0]['lines']==[{'speaker':'nora','text':'原話'},{'speaker':'aurelia','text':'另一句。'}]
            assert draft['scenes'][0]['next']=='ch01_sc02' and draft['scenes'][0]['choices']==[]
            assert draft['manuscriptImport']==meta and hashlib.sha256(src.read_bytes()).hexdigest()==digest
            page.locator('#manuscript-open').click()
            for path in [bad,macro,dtd]:
                page.locator('#manuscript-file').set_input_files(path)
                page.wait_for_function("document.getElementById('manuscript-source').textContent.includes('讀取失敗')")
                assert page.locator('#manuscript-adopt').is_disabled()
            page.locator('#manuscript-file').set_input_files(stored);page.wait_for_function("document.getElementById('manuscript-source').textContent.includes('Word 正文')");assert page.locator('#manuscript-text').input_value()==raw
            page.locator('#manuscript-cancel').click()
            assert not errors,errors;assert all(x.startswith(('file:','data:','blob:')) for x in req),req
            browser.close()
    print('OK DOCX: stored and deflated body, tabs/linebreak, table and revisions, explicit V6 notes, source unchanged, CRC/macro/DTD rejection, offline only.')
if __name__=='__main__':main()
