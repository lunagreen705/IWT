'use strict';
(() => {
  const $ = id => document.getElementById(id);
  const rooms = [
    ['terminal', '舊終端機室', '螢幕熄滅後才看見檯燈。留意前排椅背上那件酒紅色織物。'],
    ['landing', '降壓時刻', '透過側窗看鍋爐降壓。兩根煙囪與圓頂也能從中庭辨認。'],
    ['gallery', '半掩的書庫門', '門縫、壁燈和窗光落在不同位置。長椅上有一疊講義，還有一條酒紅色圍巾。'],
    ['arch', '盡頭的拱窗', '窗外還看得到煙囪。回到現實時重用這張圖，讓玻璃、銅管和石牆回到原位。'],
    ['clear', '無色窗格', '第一次顯影。三道尖拱、八瓣圓窗和落在腳邊的冷光都保持無色。'],
    ['threshold', '鎖門前十分鐘', '門縫亮著。氣送筒落下一枚膠囊，門後的人留給作者決定。'],
    ['campus', '雨後中庭', '從中庭對照連橋、銅綠圓頂與雙煙囪。左側拱窗對應舊書庫。'],
    ['library', '舊書庫閱覽室', '靠窗的桌燈還亮著。窗外能看見中庭對面的建築。'],
    ['lecture', '製圖教室・上課時', '幕上的軸承座對照黑板上的三視圖。切到下一張看放學後的同一間教室。'],
    ['classroom', '製圖教室・放學後', '幕布已收，講桌旁留著一盞小燈。〈頁邊〉的新教室試演共用這張底圖。'],
    ['workshop', '機械實習工場', '整排車床靠窗。近處桌上放著方料、圖紙和半成品。'],
    ['duty', '宿舍值班窗', '黃銅牌、鑰匙格與翻開的登記簿交代門禁。樓梯下還有兩雙鞋。'],
    ['evening', '雙人宿舍・黃昏', '兩張床的毯子顏色不同。門邊掛著書袋和圍裙，床位歸屬留白。'],
    ['dorm', '雙人宿舍・入夜', '同一間房。窗外只有對樓一扇亮窗，室內的暖光收在桌邊。']
  ];
  const items = {
    cg02: ['cg', 'CG 02', '../art/cg/margin-02.png', '頁邊　／　妳把書倒過來看。',
      '米拉指著頁邊，眼睛卻在看姊姊。維拉拉高圍巾，還在找那一行小字。', '試作　·　50% 歐陸文學圖像小說、25% 復古歐洲藝術電影、25% 歐洲紙墨式插畫。'],
    cg01: ['cg', 'CG 01', '../art/cg/margin-01.png', '頁邊　／　第一稿',
      '近景裡，米拉已瞇起眼睛笑了。切到紙墨稿，看她開口時在等誰的反應。', '前次試作　·　兩稿以同一句對照遮擋範圍，未指定正式插入點。'],
    prop: ['prop', 'PROP 01', '../art/props/stein.png', '舊書、鑰匙與銀杏髮夾',
      '先看舊書磨白的布角，再看鑰匙的齒形。髮夾旁另畫側面彈簧，讓人看得出它怎麼夾住頭髮。', '畫風已定　·　50% 歐陸古典博物圖鑑、30% 復古工業技術插畫、20% 日系懷舊手繪。']
  };
  rooms.forEach(([file,title,caption], i) => {
    const n = String(i+1).padStart(2,'0');
    items['bg'+n] = ['bg','BG '+n,'../game/art/backdrops/'+file+'.png',title,caption,'背景試作　·　'+(i<6?'04-B 分鏡':i===9?'〈頁邊〉網頁試演':'場景備選')];
    $('pick').add(new Option(n+'　'+title,'bg'+n));
  });
  const picture = $('picture'), overlay = $('dialogue');
  let key, mode = 'plain', frameReady = false, frameError = false;
  const line = sections[2].lines[4];
  const speaker = steinCues[line.speaker];
  overlay.setAttribute('aria-label',speaker.name+'「'+line.s+'」');
  // Use the existing fifth cue, portrait crop and dialogue geometry. Keep only the dialogue band.
  async function makeFrame() {
    const make = (w,h) => Object.assign(document.createElement('canvas'), {width:w,height:h});
    const actor = async file => {
      const img = new Image();
      img.src = '../game/art/'+file+'.png';
      await img.decode();
      return img;
    };
    try {
      const [classmate,sister] = await Promise.all([actor('scarf'),actor('book'),document.fonts.load('32px Terminal').catch(()=>{})]);
      const data = sections.slice();
      data[2] = {...sections[2], lines:sections[2].lines.map(cue=>({...cue,...steinCues[cue.speaker]}))};
      const render = iwtRender(overlay,make,{classmate,sister,rain:make(1,1)},data,false);
      render(2,4,6000,{quiet:true});
      overlay.getContext('2d').clearRect(0,0,1280,532);
      frameReady = true;
    } catch (e) {
      frameError = true;
      console.error(e);
    }
    layout();
  }
  function layout() {
    const cg = items[key][0] === 'cg', framed = cg && mode !== 'plain';
    $('stage').classList.toggle('fit',framed && frameReady && mode==='fit');
    overlay.hidden = !framed || !frameReady;
    $('modes').hidden = !cg;
    document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===mode)));
    $('note').textContent = !framed ? items[key][5] : frameError ? '請從完整的專案資料夾開啟，以載入對話框。' :
      !frameReady ? '對話框載入中…' : (speaker.name+'「'+line.s+'」　'+(mode==='fit'
          ? '將全圖等比縮入上方 532 px，保留指尖和頁邊。'
          : '對話框佔底部 188 px，遮住指尖與小字。'));
  }
  function show() {
    const hash = location.hash.slice(1);
    key = Object.hasOwn(items,hash) ? hash : 'cg02';
    const [set,id,path,title,caption] = items[key];
    $('plate').textContent = id;
    $('title').textContent = title;
    $('caption').textContent = caption;
    $('versions').hidden = set!=='cg';
    $('rooms').hidden = set!=='bg';
    if (set==='bg') $('pick').value = key;
    for (const a of document.querySelectorAll('nav a')) {
      const current = a.dataset.set ? a.dataset.set===set : a.hash==='#'+key;
      if(current) a.setAttribute('aria-current','true');
      else a.removeAttribute('aria-current');
    }
    $('size').textContent = '';
    $('original').href = path;
    $('status').hidden = true;
    picture.alt = title+'。'+caption;
    picture.src = path;
    layout();
  }
  function move(step) {
    if (items[key][0]==='cg') location.hash = key==='cg02'?'cg01':'cg02';
    if (items[key][0]==='bg') location.hash = $('pick').options[($('pick').selectedIndex+step+rooms.length)%rooms.length].value;
  }
  picture.onload = () => $('size').textContent = picture.naturalWidth+' × '+picture.naturalHeight+'　PNG';
  picture.onerror = () => {
    $('status').hidden = false;
    $('status').textContent = '找不到原圖。請保留專案資料夾結構。';
  };
  $('pick').onchange = e => location.hash = e.target.value;
  $('prev').onclick = () => move(-1);
  $('next').onclick = () => move(1);
  document.querySelectorAll('[data-mode]').forEach(b=>b.onclick=()=>{mode=b.dataset.mode;layout()});
  addEventListener('keydown',e=>{
    if (e.target.tagName==='SELECT' || e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.key==='ArrowLeft'||e.key==='ArrowRight') {e.preventDefault();move(e.key==='ArrowLeft'?-1:1)}
  });
  addEventListener('hashchange',show);
  show();
  makeFrame();
})();
