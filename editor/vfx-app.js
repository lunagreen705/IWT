/* B63 non-canon visual-only laboratory; no persisted author data. */
(()=>{
 'use strict';
 const V=window.IWTVisual,$=id=>document.getElementById(id),ctx=$('sample').getContext('2d');
 const presets={
 off:['關閉','無','原場景，不疊加特效。'],
 rain:['雨','現實層','室外或窗外氣候。低對比，不用來表示角色情緒。'],
 snow:['雪','現實層','細小冷白點，主要表示時間與環境。'],
 grain:['膠片顆粒','現實層','低對比復古膠片質感，保留人物五官。'],
 anomaly:['細微視覺異常','敘事／精神層','稀疏細線，供總監指定短暫異常；避免滿幅閃爍。'],
 paper_dust:['紙塵浮游','現實層','低密度暖灰紙塵，適合檔案室與光束附近。'],
 window_light:['無色窗光','現實層','冷白斜線，初始窗光不得由彩色取代。'],
 trace_echo:['留痕回響','精神層','僅顯示已取得角色的幾何記號；未取得或未指定時完全無色、無記號。'],
 nora_observe:['埃斯特・無色觀察','精神層／作者指定','淡白不閉合角線，中央留白；不代表已取得留痕。'],
 nora_reciprocal:['埃斯特・雙向影響','精神層／作者指定','淡白雙向開放線形，彼此影響而不取代對方色彩。'],
 aurelia_outward:['奧蕾莉亞・橙色外向連結','精神層／作者指定','向外開放的橙色線形，單獨選用，不自動觸發。'],
 aurelia_inward:['奧蕾莉亞・紫色內向包圍','精神層／作者指定','內縮紫色封閉輪廓，單獨選用，不自動觸發。']
 };
 let mode='window_light',raf=0,t0=0,elapsed=0;
 const traces=()=>[...document.querySelectorAll('[data-actor]:checked')].map(x=>x.value);
 function background(){
  ctx.fillStyle='#11191b';ctx.fillRect(0,0,1280,720);
  ctx.strokeStyle='#526063';ctx.lineWidth=2;ctx.strokeRect(12,12,1256,696);
  // restrained fictional geometry; not a storyboard or official design.
  ctx.fillStyle='#202b2d';ctx.fillRect(985,50,220,404);ctx.strokeStyle='#465557';ctx.lineWidth=6;ctx.strokeRect(985,50,220,404);
  for(let x=1040;x<1205;x+=55){ctx.beginPath();ctx.moveTo(x,50);ctx.lineTo(x,454);ctx.stroke();}
  ctx.fillStyle='#172022';ctx.fillRect(0,510,1280,210);
  ctx.fillStyle='#a6b5b6';ctx.font='20px monospace';ctx.fillText('IWT / NON-CANON STAGE 1280 × 720',38,48);
  ctx.fillStyle='#7d9192';ctx.font='18px monospace';ctx.fillText('READING SAFE AREA / NO AUTHOR TEXT',38,560);
 }
 function draw(ms=0){
  background();V.paint(ctx,mode,Number($('strength').value)/100,ms,!$('motion').checked,traces());
  $('strength-value').value=$('strength').value+'%';
  $('trace-note').textContent=mode==='trace_echo'&&!traces().length?'目前無留痕：效果不顯示。':'';
 }
 function stop(){if(raf)cancelAnimationFrame(raf);raf=0;}
 function restart(){stop();elapsed=0;draw(0);if($('motion').checked&&V.activeEffect({mode,intensity:Number($('strength').value)/100},traces())){t0=performance.now();const loop=now=>{elapsed=now-t0;draw(elapsed);raf=requestAnimationFrame(loop);};raf=requestAnimationFrame(loop);}}
 function select(m){mode=m;$('effect-name').textContent=presets[m][0];$('layer').textContent=presets[m][1];$('description').textContent=presets[m][2];for(const b of $('modes').children)b.setAttribute('aria-pressed',String(b.dataset.mode===m));restart();}
 for(const m of V.EFFECTS){const b=document.createElement('button');b.dataset.mode=m;b.textContent=presets[m][0];b.type='button';b.onclick=()=>select(m);$('modes').append(b);}
 for(const el of [$('strength'),$('motion'),...document.querySelectorAll('[data-actor]')])el.addEventListener('input',restart);
 $('clear').onclick=()=>select('off');
 $('save').onclick=()=>{const link=document.createElement('a');link.download='IWT-non-canon-'+mode+'.png';link.href=$('sample').toDataURL('image/png');link.click();};
 window.addEventListener('pagehide',stop);
 select(mode);
})();
