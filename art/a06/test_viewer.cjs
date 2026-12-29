/* Offline Node test double: verifies actual requested files and UI states, not raster rendering. */
const vm=require('node:vm'),fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const dir=__dirname,root=path.resolve(dir),requests=new Set(),calls=[],nodes={}
function el(tagName='DIV'){
 return {tagName,children:[],dataset:{},options:[{},{},{}],attrs:{},
 replaceChildren(...x){this.children=x},setAttribute(k,v){this.attrs[k]=v},
 getContext(){return ctx}}
}
const ctx={save(){},restore(){},beginPath(){},rect(){},clip(){},clearRect(...a){calls.push(['clear',a])},drawImage(...a){calls.push(['draw',a])},fillRect(){}}
const document={getElementById(id){return nodes[id]??=el()},createElement(tag){return el(tag.toUpperCase())}}
const global={document,Image:class{set src(p){this.path=p}decode(){const p=path.resolve(root,this.path);assert(fs.existsSync(p),p);requests.add(p);return Promise.resolve()}},console,setTimeout}
global.window=global;global.addEventListener=()=>{};
vm.createContext(global)
for(const p of ['../a05/cast.js','cast.js'])vm.runInContext(fs.readFileSync(path.resolve(root,p),'utf8'),global)
const js=fs.readFileSync(path.join(root,'index.html'),'utf8').match(/<script>\n([\s\S]+)<\/script>/)[1];vm.runInContext(js,global)
const run=code=>vm.runInContext(code,global)
;(async()=>{
 let count=0;
 for(let a=0;a<6;a++){
  for(let g=0;g<3;g++){
   run(`who=${a};group=${g};index=0;view=0`)
   const rows=run('rows()'); if(!rows.length)continue;
   for(let i=0;i<rows.length;i++){
    for(let v=0;v<(g===2?1:3);v++){
     for(let s=0;s<4;s++){
      run(`index=${i};view=${v};shot=${s}`);calls.length=0
      await run('render()')
      assert(calls.some(c=>c[0]==='draw'))
      assert.notEqual(nodes.status.textContent,'素材讀取失敗，請下載完整倉庫並保持目錄。')
      if(rows[i].maxView==='half'){assert(run('shot')>=2);assert(nodes.shots.children[0].disabled)}
      count++
     }
    }
   }
  }
 }
 assert.equal(count,936)
 console.log('OK simulated canvas UI',count,'combinations;',requests.size,'real source paths')
})().catch(e=>{console.error(e);process.exitCode=1})
