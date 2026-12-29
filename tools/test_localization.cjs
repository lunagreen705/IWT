const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),os=require('node:os'),cp=require('node:child_process');
const T=require('../editor/localization-core.js'),L=require('../editor/story-core.js');
const temp=fs.mkdtempSync(path.join(os.tmpdir(),'iwt-localization-'));
try{
 const sourceFile=path.join(temp,'source.json');cp.execFileSync('node',[path.join(__dirname,'test_story_editor.cjs'),'--fixture',path.join(temp,'draft.rpy'),sourceFile]);
 const source=JSON.parse(fs.readFileSync(sourceFile,'utf8')),before=JSON.stringify(source);
 const table=T.create(source,'en-US');
 assert.equal(T.validate(source,table).missing.length,table.entries.length);
 assert.throws(()=>T.apply(source,table),/未翻譯/);
 const first=table.entries.find(x=>x.kind==='line'),choice=table.entries.find(x=>x.kind==='choice'),tone=table.entries.find(x=>x.kind==='tone');
 assert(first&&choice&&tone);first.translation='Localized [literal] {ink} "quote"\nsecond line';choice.translation='Translated choice';tone.translation='Translated tone';
 const cast=table.entries.find(x=>x.key==='cast:nora');cast.translation='Esther';
 const partial=T.apply(source,table,{allowFallback:true});assert.equal(JSON.stringify(source),before);
 assert.equal(partial.localization.castNames.nora,'Esther');assert.equal(partial.localization.missing,table.entries.length-4);assert.deepEqual(partial.flags,source.flags);assert.equal(L.validate(partial).errors.length,0);
 const structure=p=>({flags:p.flags,scenes:L.script(p).scenes.map(s=>({id:s.id,next:s.next,speakers:s.lines.map(l=>l.speaker),destinations:s.choices.map(c=>c.target)})),cues:p.direction.cues.map(({anchor,...rest})=>rest),lineRules:p.lineRules.map(({anchor,...rest})=>rest),choiceRules:p.choiceRules.map(({anchor,tones,...rest})=>({...rest,actors:tones.map(t=>t.actor)}))});
 assert.deepEqual(structure(partial),structure(source));assert.deepEqual(L.scan(partial),L.scan(source));
 const stale=structuredClone(table);stale.entries[0].source+='!';assert(T.validate(source,stale).errors.length);assert.throws(()=>T.apply(source,stale,{allowFallback:true}),/原文/);
 const missing=structuredClone(table);missing.entries.pop();assert(T.validate(source,missing).errors.length);
 const duplicate=structuredClone(table);duplicate.entries.push(duplicate.entries[0]);assert(T.validate(source,duplicate).errors.length);
 const wrong=structuredClone(table);wrong.entries[2].context='wrong';assert(T.validate(source,wrong).errors.length);
 const injection=structuredClone(table);injection.entries[2].translation='bad\u0000';assert(T.validate(source,injection).errors.length);
 assert.throws(()=>T.create(partial),/作者原稿/);
 for(const r of table.entries)if(!r.translation)r.translation='Translated '+r.key;
 const result=T.apply(source,T.parse(JSON.stringify(table)));assert.equal(result.localization.missing,0);assert.equal(L.validate(result).errors.length,0);assert.deepEqual(structure(result),structure(source));
 const native=L.compile(result,{directed:true});assert(native.includes('Localized [[literal] {{ink} \\"quote\\"\\nsecond line'));assert(native.includes('Character("Esther"'));assert(native.includes('Translated tone'));assert(native.includes('iwt_logic_scene_'));
 const opening=JSON.parse(fs.readFileSync(path.join(__dirname,'../editor/opening-reference.js'),'utf8').split('window.IWTOpeningReference=')[1].trim().replace(/;$/,''));const actual={kind:'iwt-story-logic',schema:1,direction:opening,flags:[],lineRules:[],choiceRules:[]};const actualTable=T.create(actual,'ja-JP');assert.equal(actualTable.entries.filter(r=>r.kind==='line').length,72);assert.equal(T.validate(actual,actualTable).errors.length,0);assert.deepEqual(T.apply(actual,actualTable,{allowFallback:true}).direction,actual.direction);
 if(process.argv[2]==='--fixture'){fs.writeFileSync(process.argv[3],JSON.stringify(source));fs.writeFileSync(process.argv[4],JSON.stringify(table));fs.writeFileSync(process.argv[5],JSON.stringify(result));}
 console.log('OK localization: source immutable, exact context, translations/tones/cast, stale/missing/duplicate rejection, cue re-anchoring, branch/state parity, native escaping, actual 72-page source.');
}finally{fs.rmSync(temp,{recursive:true,force:true});}
