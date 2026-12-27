// The reader chooses a frame. A change of speaker changes only the name and portrait.
function steinStage(canvas,make,art,mobile) {
  const W=1280,H=canvas.height,T=mobile?876:532,c=canvas.getContext('2d');
  const data=sections.slice();
  const lines=sections[2].lines.map(line=>({...line,...steinCues[line.speaker]}));
  data[2]={...sections[2],lines};
  const page=iwtRender(canvas,make,art,data,mobile);
  const frames={};
  function box(x,y,w,h,color) {
    c.fillStyle=color;
    c.fillRect(x,y,w,h);
  }
  function type(s,x,y,px,color='#e6e7e5',align='left') {
    c.textBaseline='alphabetic';
    c.textAlign=align;
    c.font=px+'px Terminal, "Noto Sans Mono CJK TC", "PingFang TC", monospace';
    c.fillStyle=color;
    c.fillText(s,x,y);
  }
  function baseline() {
    box(0,H-(mobile?12:8),W,mobile?6:4,'#39b87e');
  }
  function doubleFrame(age,quiet) {
    // age is supplied only by the test switch, never inferred from a line or a smile.
    const heat=age>=0 && age<950?(quiet?0.8:Math.sin(Math.PI*age/950)):0;
    const wobble=quiet?0:heat*1.45;
    const dx=wobble*Math.sin(age*.065),dy=wobble*Math.sin(age*.052);
    const k=mobile?1.5:1;
    c.save();
    c.lineJoin='miter';
    for(const [inset,size,color,offset] of [[5,6,'#8e2033',1],[13,2,'#c33848',-.6]]) {
      const a=inset*k;
      c.lineWidth=size*k;
      c.strokeStyle=color;
      c.strokeRect(a+dx*offset,T+a+dy*offset,W-2*a,H-T-2*a);
      if(heat) {
        c.strokeStyle='rgba(255,96,75,'+(.68*heat)+')';
        c.lineWidth=1.5*k;
        c.strokeRect(a+dx,T+a+dy,W-2*a,H-T-2*a);
      }
    }
    for(const x of [11*k,W-11*k])for(const y of [T+11*k,H-11*k]) {
      box(x-10*k,y-10*k,20*k,20*k,'#9e2138');
      box(x-6*k,y-6*k,12*k,12*k,'#21090e');
      box(x-3*k,y-3*k,6*k,6*k,'#f0535a');
    }
    c.restore();
  }
  function record(host,trace) {
    const unit=mobile?1.58:1;
    c.save();
    c.translate(mobile?30:24,mobile?28:22);
    c.scale(unit,unit);
    const label=host===1?(trace?'01   留痕試演  /  染色後':'01   留痕試演  /  染色前'):
        '0'+host+'   '+(host===2?steinCues.classmate:steinCues.sister).record;
    box(0,0,host===1?279:225,40,'rgba(6,9,10,.91)');
    if(host===3)box(14,13,14,14,'#e74050');
    else box(12,host===2?24:23,host===2?23:15,host===2?3:2,host===2?'#50da98':'#d9dedb');
    type(label,46,27,20);
    c.restore();
  }
  function tracePage(n,ms,trace,quiet) {
    const line=steinCues.lines[n],len=Math.min(line.length,1+Math.floor(ms*.014));
    const z=mobile?56:34,x=mobile?116:110,y=mobile?1001:601;
    const dy=mobile?93:55,cols=mobile?19:30;
    if(!frames[1])frames[1]=steinWindow(make,art,1,W,T,mobile);
    c.drawImage(frames[1],0,0);
    box(0,T,W,H-T,'#060707');
    box(0,T,W,2,'#e1e1e1');
    box(0,T+6,W,1,'#a0a0a0');
    type('04-B  /  0'+(n+1)+' / 04',W-42,mobile?76:51,mobile?36:21,'#bec2c2','right');
    type('>',x-z*1.2,y,z,'#aeb2b2');
    let cx=x,cy=y;
    for(let j=0,row=0;j<len;row++) {
      // Break on the full line so the last printed word never jumps during typing.
      let end=Math.min(j+cols,line.length);
      while(end<line.length && '，。！？、」'.includes(line[end]) && end>j+1)end--;
      const segment=line.slice(j,Math.min(end,len));
      cy=y+row*dy;
      j=end;
      type(segment,x,cy,z);
      cx=x+segment.length*z;
    }
    const full=len===line.length;
    if(!full || quiet || ms%1260<1020)box(cx+6,cy-(full?2:z*.79),z*.48,full?z*.1:z*.82,'#efefec');
    if(trace)baseline();
    return {full,count:len,settled:full};
  }
  function draw(host,n,ms,{glass=false,trace=true,quiet=false,heat=-1}={}) {
    let result;
    if(host===1) {
      result=tracePage(n,ms,trace,quiet);
    }else {
      function turn(x,y,z,t) {
        if(host===2) {
          const width=1.35*z;
          const a=quiet?1:.62+.38*Math.cos(t*4.2);
          box(Math.min(x+6,W-width-35),y-2,width,Math.round(z*.14),'rgba(96,219,159,'+a+')');
        }else {
          const side=Math.round(.63*z);
          box(Math.min(x+6,W-side-35),y-side+2,side,side,'#ee3f50');
        }
      }
      result=page(2,n,ms,{quiet,turn});
      if(glass) {
        if(!frames[host])frames[host]=steinWindow(make,art,host,W,T,mobile);
        c.drawImage(frames[host],0,0);
      }
      if(host===2)baseline();
      else doubleFrame(heat,quiet);
    }
    record(host,trace);
    return result;
  }
  return {draw,lines};
}

// Symmetrical tracery studies. Only the narrator uses the original uncoloured opening plate.
function steinWindow(make,art,host,w,h,mobile) {
  const tile=make(w,h),p=tile.getContext('2d');
  const green=host===2,lead='#06090c',pi=Math.PI;
  const radial=p.createRadialGradient(w/2,h*.54,10,w/2,h*.54,h*.78);
  const edge=host===1?'#20272a':green?'#0b382a':'#350c16';
  radial.addColorStop(0,edge);radial.addColorStop(.69,'#080c0e');radial.addColorStop(1,'#040606');
  p.fillStyle=radial;p.fillRect(0,0,w,h);
  p.translate(w/2,h/2+(mobile?50:6));p.scale(mobile?1.48:1,mobile?1.48:1);
  if(host===1) {
    p.drawImage(art.clear,-200,-230,400,460);
    return tile;
  }
  const palette=green?['#062c26','#07503c','#0c8357','#1cbd78','#62efaa','#c9ffe1']:
                      ['#200811','#410812','#6f091f','#a31027','#e5393d','#ff9377'];
  function arch(b,top,base) {
    p.beginPath();p.moveTo(-b,base);p.lineTo(-b,top+b*1.43);
    p.quadraticCurveTo(-b,top+b*.6,0,top);
    p.quadraticCurveTo(b,top+b*.6,b,top+b*1.43);
    p.lineTo(b,base);p.closePath();
  }
  function stroke(color,width) { p.strokeStyle=color;p.lineWidth=width;p.stroke(); }
  function ring(x,y,r,color,pen=lead,width=3) {
    p.beginPath();p.arc(x,y,r,0,2*pi);
    if(color){p.fillStyle=color;p.fill()}
    stroke(pen,width);
  }
  function bar(x,y,u,v,color,width) {
    p.beginPath();p.moveTo(x,y);p.lineTo(u,v);stroke(color,width);
  }
  function polygon(color,...xy) {
    p.beginPath();p.moveTo(xy[0],xy[1]);
    for(let i=2;i<xy.length;i+=2)p.lineTo(xy[i],xy[i+1]);
    p.closePath();p.fillStyle=color;p.fill();stroke(lead,2);
  }
  // Outer stone casings and the two sidelights.
  for(const side of [-1,1]) {
    p.save();p.scale(side,1);
    for(const x of [236,328]) {
      p.save();p.translate(x,0);
      p.globalAlpha=x===236?.72:.32;
      arch(38,-132,218);stroke('#727471',1);
      arch(32,-123,212);stroke(palette[2],2);
      for(let j=0;j<6;j++) {
        const y=-66+j*50;
        polygon(palette[Math.abs(j-2)%3],-26,y,0,y-24,26,y,0,y+24);
        ring(0,y,5,palette[3]);
      }
      p.restore();
    }
    p.restore();
  }
  for(const [b,col,l] of [[185,'#48494a',2],[179,'#aaaea8',1],[169,palette[2],5],[159,'#c1b8a7',1]]) {
    arch(b,-236+(185-b),229-(185-b)*.37);stroke(col,l);
  }
  p.save();
  arch(154,-202,214);p.clip();
  p.fillStyle=palette[1];p.fillRect(-155,-214,310,440);
  for(let side of [-1,1]) {
    p.save();p.scale(side,1);
    for(let j=0;j<10;j++)for(let i=0;i<4;i++) {
      const x=i*40,y=j*44-214,k=(j+i*3)%3;
      polygon(palette[k],x,y,x+40,y,x+40,y+44);
      polygon(palette[green?3-k:2-k],x,y,x,y+44,x+40,y+44);
    }
    p.restore();
  }
  if(green) {
    // Three lancets are all crossed by the same uninterrupted horizontal transoms.
    for(let i=-1;i<=1;i++) {
      p.save();p.translate(100*i,0);
      arch(47,i?-36:4,216);p.fillStyle=palette[0];p.fill();stroke(lead,8);stroke(palette[4],1);
      p.clip();
      for(let j=0;j<=3;j++) {
        const y=38+j*48;
        for(let s of [-1,1]) {
          polygon(palette[1+(i*i+j)%3],0,y,s*46,y,s*46,y+48,0,y+48);
          polygon(palette[4-(j+i*i)%3],0,y-20,s*24,y+14,0,y+46);
        }
      }
      ring(0,i?13:52,19,palette[2]);ring(0,i?13:52,10,palette[4]);
      p.restore();
    }
    for(let y of [87,135,183]) {
      bar(-154,y,154,y,lead,9);bar(-154,y,154,y,palette[4],2);
      if(y===135)bar(-154,y,154,y,palette[5],1);
    }
  }else {
    // Repeated sealed squares. Narrow hot seams stay inside the leadwork.
    for(const x of [-92,92])for(let j=0;j<4;j++) {
      const y=j*56+18;
      p.fillStyle=palette[j%3+1];p.fillRect(x-24,y-23,48,48);
      p.lineWidth=4;p.strokeStyle=lead;p.strokeRect(x-24,y-23,48,48);
    }
    for(let i=0;i<8;i++) {
      const b=112-i*14,y=96;
      p.fillStyle=palette[[0,2,1,3,0,2,1,3][i]];p.fillRect(-b,y-b,b*2,b*2);
      p.strokeStyle=lead;p.lineWidth=6;p.strokeRect(-b,y-b,b*2,b*2);
      p.strokeStyle=palette[i%2?4:3];p.lineWidth=i===3?2:1;p.strokeRect(-b+4,y-b+4,b*2-8,b*2-8);
      for(const a of [-1,1])for(const q of [-1,1]) {
        const x=a*(b-7),v=y+q*(b-7);
        polygon(palette[i%3+2],x-6,v,x,v-6,x+6,v,x,v+6);
      }
    }
    bar(-11,96,11,96,palette[5],1.5);
  }
  p.save();p.translate(0,-81);
  ring(0,0,85,lead);ring(0,0,80,palette[1],palette[4],1);ring(0,0,75,lead);
  for(let j=0;j<12;j++) {
    p.rotate(pi/6);
    p.beginPath();p.moveTo(0,-19);p.bezierCurveTo(-21,-44,-14,-67,0,-73);
    p.bezierCurveTo(14,-67,21,-44,0,-19);p.fillStyle=palette[2+j%2];p.fill();
    stroke(palette[4],.8);ring(0,-57,5,palette[4],lead,1);
  }
  ring(0,0,24,palette[1]);ring(0,0,18,palette[4]);ring(0,0,12,palette[2]);
  if(green)bar(-10,0,10,0,palette[5],3);
  else{p.fillStyle=palette[5];p.fillRect(-5,-5,10,10)}
  p.restore();p.restore();
  return tile;
}
