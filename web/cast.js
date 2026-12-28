// Offline design study. The labels describe visual states and set no story flags.
(async function () {
  const $=id=>document.getElementById(id), canvas=$('screen'), g=canvas.getContext('2d');
  const tabs=[...document.querySelectorAll('nav button')];
  const narrow=matchMedia('(max-aspect-ratio:11/10)'), motion=matchMedia('(prefers-reduced-motion: reduce)');
  const profiles=[
    ['諾拉','N.WEISS','透明','#d7dfdf','留下綠線','冷光穿過無色的窗格，落在石地上。'],
    ['維拉','V.STEIN','堅定意志','#50da98','換米拉說話',sections[2].lines[1].s],
    ['米拉','M.STEIN','憤怒','#f04454','觸碰紅框','對方卸下心防。她臉上的笑紋絲不動。'],
    ['洛朗','T.LAURENT','希望','#80bbff','告辭倒數','聊得正投契，他低頭看了一眼懷錶。'],
    ['基甸','G.VOSS','恐懼','#ffe362','說出真相','他靠著管線，指間轉著一枚測壓針。'],
    ['奧蕾莉亞','A.WEBER','愛與佔有','#c387ff','試看覆寫','我也想和妳待在一起。']
  ];
  const example='我只想和妳待在一起。', number=n=>String(n).padStart(2,'0');
  let host=0, on=false, quiet=motion.matches, since=0, timer, W,H,top,small,bg,plate;
  const ink='#e4e8e8';
  function type(s,x,y,size,color=ink,align='left'){
    g.fillStyle=color;g.textAlign=align;
    g.font=size+'px Terminal,"PingFang TC","Microsoft JhengHei",monospace';
    g.fillText(s,x,y);
  }
  function stroke(points,color,width=2){
    g.strokeStyle=color;g.lineWidth=width;g.beginPath();g.moveTo(...points[0]);
    for(const p of points.slice(1))g.lineTo(...p);
    g.stroke();
  }
  const box=(x,y,w,h,c)=>{g.fillStyle=c;g.fillRect(x,y,w,h)};
  const rect=(x,y,w,h,c,z=2)=>{g.strokeStyle=c;g.lineWidth=z;g.strokeRect(x,y,w,h)};
  const asset=path=>new Promise((resolve,reject)=>{
    const img=new Image();img.onload=()=>resolve(img);img.onerror=reject;img.src=path;
  });

  // The six arch crops share their source with the GitHub comparison sheet.
  function gallery(){
    small=narrow.matches;W=canvas.width=small?800:1280;H=canvas.height=small?1110:700;top=small?754:440;
    const k=Math.max(W/bg.width,top/bg.height);
    g.drawImage(bg,(W-bg.width*k)/2,(top-bg.height*k)/2,bg.width*k,bg.height*k);
    const shade=g.createLinearGradient(0,0,0,top);
    shade.addColorStop(0,'#070c11ed');shade.addColorStop(.47,'#09111bc4');shade.addColorStop(1,'#06090afc');
    box(0,0,W,top,shade);
    for(let y=0;y<top;y+=4)box(0,y,W,1,'#00000024');
    type('IWT   /   主場與彩窗',38,54,small?30:25);
    type(small?'點選窗格':'選擇窗格    1 — 6',W-38,53,small?25:20,'#bac6ca','right');
    box(38,76,W-76,1,'#778389');
    profiles.forEach(([name,,,color],i)=>{
      const active=host===i, col=small?3:6, w=active?147:126;
      const x=W*(.05+.9*((i%col)+.5)/col), base=(small?337:334)+Math.floor(i/col)*320;
      const sx=i%2?636:34, sy=96+230*Math.floor(i/2);
      g.save();g.translate(Math.round(x),base);g.scale(w/120,w/120);
      g.beginPath();g.moveTo(0,-191);g.quadraticCurveTo(-58,-151,-58,-105);
      g.lineTo(-60,0);g.lineTo(60,0);g.lineTo(58,-105);g.quadraticCurveTo(58,-151,0,-191);
      if(active){g.shadowColor=color;g.shadowBlur=18;g.fillStyle='#05090b';g.fill()}
      g.clip();g.shadowBlur=0;g.globalAlpha=active?1:.64;
      g.drawImage(plate,sx,sy,120,192,-60,-191,120,192);g.restore();
      type(number(i+1)+' '+name,x,base+44,small?29:24,active?ink:'#a8b1b6','center');
      if(active)box(x-66,base+61,132,3,color);
    });
  }
  function arcCorner(x,y,angle){
    g.save();g.translate(x,y);g.rotate(angle);g.strokeStyle='#528dda';g.lineWidth=2;
    for(const r of [40,63]){g.beginPath();g.arc(0,0,r,0,Math.PI/2);g.stroke()}
    for(let j=0;j<12;j++){
      g.rotate(Math.PI/26);box(47,-1,j%3===2?11:6,2,'#78b5eb');
    }
    g.restore();
  }
  function frame(w,h,t,color){
    rect(0,0,w,h,'#b8c3c7');box(1,6,w-2,1,'#788287');
    if(host===1 || (host===0&&on))box(0,h-6,w,5,'#39b87e');
    if(host===2){
      const dx=on&&!quiet?1.5*Math.sin(t/26):0;
      rect(3+dx,3-dx,w-6,h-6,'#8e2033',7);
      rect(13-dx,13+dx,w-26,h-26,on?'#ff7255':'#c33848',3);
      for(const x of [13,w-13])for(const y of [13,h-13]){
        box(x-11,y-11,22,22,'#a02839');box(x-6,y-6,12,12,'#21090e');box(x-3,y-3,6,6,color);
      }
    }
    if(host===3){
      arcCorner(w-2,8,Math.PI/2);arcCorner(2,h-2,-Math.PI/2);
      if(on)type('00:00:'+number(Math.max(0,7-Math.floor(t/1000))),w-85,54,small?30:26,color,'right');
    }
    if(host===4){
      const top=[[w-305,1],[w-240,1],[w-205,26],[w-215,1],[w-50,1],[w-1,50],[w-1,1]];
      const bottom=[[0,h-57],[0,h],[106,h],[139,h-26],[126,h],[w-260,h],[w-224,h-32],[w-231,h-10],[w-204,h-31],[w-213,h],[w,h]];
      for(const line of [top,bottom]){
        if(!on)stroke(line.map(([x,y])=>[x+5,y-6+(quiet?0:Math.sin(t/51)*3)]),'#dfad4277',4);
        stroke(line,color,on?5:3);
      }
    }
    if(host===5){
      for(let i=4;i<w;i+=15)for(const y of [1,h-19])box(i,y,1,18,'#a175cf');
      for(let i=4;i<h;i+=15)for(const x of [1,w-19])box(x,i,18,1,'#cb813c');
      rect(11,11,w-22,h-22,color,1);
      for(const x of [15,w-15])for(const y of [15,h-15]){
        box(x-15,y-1,30,2,'#ff943e');box(x-1,y-15,2,30,'#ff943e');
      }
    }
  }
  function cursor(x,y,t,color){
    if(host<=1){
      const len=host?44:20;
      if(!quiet)g.globalAlpha=host ? .73+.27*Math.cos(t/240):(t%1240<930?1:0);
      box(x-len,y,len,4,color);g.globalAlpha=1;
    }else if(host===2)box(x-21,y-19,21,21,color);
    else if(host===3){
      const cy=y-10-(quiet?0:Math.max(0,5-(t%1000)/27));
      for(const r of [12,6]){g.beginPath();g.arc(x-11,cy,r,0,Math.PI*2);g.strokeStyle=color;g.lineWidth=2;g.stroke()}
    }else if(host===4){
      y+=quiet||on?0:Math.sin(t/36)*4;
      g.fillStyle=color;g.beginPath();g.moveTo(x-13,y-24);g.lineTo(x,y);g.lineTo(x-26,y);g.fill();
    }else{
      box(x-18,y-25,9,29,'#ff9839');box(x-9,y-25,9,29,color);
    }
  }

  function paint(){
    clearTimeout(timer);
    const t=Math.max(0,performance.now()-since);
    if(on&&((host===2&&t>=950)||(host===3&&t>=7700)))on=false;
    const [name,,theme,color,action,body]=profiles[host];
    const speaker=host===1&&on?2:host;
    const w=W-48,h=H-top-22,font=small?33:30,x=small?60:70,y=small?156:140;
    const alt=['換回諾拉，維拉的綠線還在。',sections[2].lines[0].s,null,null,
      '他說中了。重影收攏，折線驟停。'];
    const line=(on&&alt[host])||body;
    const tag=host===5?'覆寫提案・示例文字':host===1?'維拉主場':'主場・'+theme;
    box(0,top-9,W,H-top+9,'#060809');g.save();g.translate(24,top);
    frame(w,h,t,color);
    type(number(speaker+1)+'  '+profiles[speaker][1],36,small?60:53,small?31:25);
    if(host!==3||!on)type(tag,w-(host===3?86:39),small?60:53,small?27:23,'#c0c9c8','right');
    box(36,small?87:74,w-72,1,'#5b6368');
    type('>',x-33,y,font,'#98a3a8');
    // Use the measured line width, keeping closing punctuation with the previous glyph.
    let row='',baseline=y;
    for(const ch of line){
      if(g.measureText(row+ch).width>w-2*x&&!('。，？！'.includes(ch))){
        type(row,x,baseline,font);row='';baseline+=font*1.55;
      }
      row+=ch;
    }
    type(row,x,baseline,font);
    if(host===5&&on){
      const progress=quiet?1:Math.min(1,t/460);
      const strokeWidth=g.measureText(line).width*progress;
      box(x,y-font*.35,strokeWidth,3,'#fe933d');
      if(progress<1)cursor(x+strokeWidth+12,y,t,color);
      else{
        const n=quiet?example.length:Math.min(example.length,Math.floor((t-460)/70)+1);
        const replacement=example.slice(0,n);
        type(replacement,x,y+font*1.65,font,'#ddbfff');
        cursor(x+g.measureText(replacement).width+28,y+font*1.65,t,color);
      }
    }else cursor(w-42,h-38,t,color);
    g.restore();
    const label=on?['隱去綠線','換維拉說話','停止試震','取消倒數','回到挑釁','還原選項'][host]:action;
    if($('trigger').textContent!==label)$('trigger').textContent=label;
    const caption=name+'主場，'+tag+'，'+profiles[speaker][1]+'。'+line+(on&&host===5?' 改為'+example:'')+
      (host===3&&on?' 倒數'+Math.max(0,7-Math.floor(t/1000))+'秒':'');
    if($('say').textContent!==caption)$('say').textContent=caption;
    if((on&&host===2) || (!quiet && (host<2||host===3||(host===4&&!on)||(host===5&&on&&t<1500))))
      timer=setTimeout(paint,[95,70,34,50,38,34][host]);
    else if(on&&host===3)timer=setTimeout(paint,Math.min(1000-t%1000,7700-t)+1);
  }
  function choose(i){
    host=(i+6)%6;on=false;since=performance.now();
    tabs.forEach((tab,j)=>tab.setAttribute('aria-pressed',String(j===host)));
    gallery();paint();
  }
  function reduce(value){
    quiet=value;$('quiet').setAttribute('aria-pressed',String(quiet));
    $('quiet').textContent=quiet?'恢復動態':'減少動態';paint();
  }
  try{
    [bg,plate]=await Promise.all([asset('../game/art/classroom.png'),asset('../art/dos-cast.svg'),
      document.fonts.load('32px Terminal').catch(()=>{})]);
    $('help').hidden=true;
    tabs.forEach((tab,i)=>tab.onclick=()=>choose(i));
    $('trigger').onclick=()=>{on=!on;since=performance.now();paint()};
    $('quiet').onclick=()=>reduce(!quiet);
    $('reset').onclick=()=>choose(host);
    addEventListener('keydown',e=>{
      if(e.repeat||e.metaKey||e.ctrlKey||e.altKey)return;
      const key=e.key.toLowerCase();
      if(/^[1-6]$/.test(key))choose(Number(key)-1);
      else if(key==='arrowleft'||key==='arrowright')choose(host+(key==='arrowleft'?-1:1));
      else if(key==='t')$('trigger').click();
      else if(key==='r')choose(host);
      else return;
      e.preventDefault();
    });
    narrow.addEventListener('change',()=>{gallery();paint()});
    motion.addEventListener('change',()=>reduce(motion.matches));
    choose(0);reduce(quiet);
  }catch(e){
    $('help').hidden=false;
    $('help').textContent='請下載完整倉庫，保留 art、game 與 web 的相對位置。';
    console.error(e);
  }
})();
