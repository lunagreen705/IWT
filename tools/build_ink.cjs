// Optional art build. From the repository root run node tools/build_ink.cjs
// with @napi-rs/canvas available. No JS or Node dependency in the Ren'Py game.
const fs = require("node:fs");
const path = require("node:path");
const { createCanvas } = require("@napi-rs/canvas");
const renderer = require("../web/ink/geometry.js");
const root = path.join(__dirname, "..");
const data = fs.readFileSync(path.join(root, "web/ink/cues.js"), "utf8");
const scenes = JSON.parse(data.trim().slice("const sections=".length, -1));
const canvas = createCanvas(1280, 720);
const draw = renderer(canvas, createCanvas, null, scenes, false);
const layouts = {
  // left, top, width, height, columns, frame count. The last frame holds.
  seek:   [170, 128, 1010, 452, 4, 28],
  rise:   [506, 116,  692, 466, 5, 26],
  margin: [360, 584,  856, 136, 4, 32]
};
const output = path.join(root, "game/art/ink");
fs.mkdirSync(output, {recursive:true});
for (const cue of scenes.flatMap(scene => scene.lines).filter(cue => cue.form)) {
  const [x,y,w,h,cols,count] = layouts[cue.form];
  const sheet = createCanvas(w*cols,h*Math.ceil(count/cols));
  const ctx = sheet.getContext("2d");
  for (let i=0; i<count; ++i) {
    draw(cue, i*1000/12);
    ctx.drawImage(canvas,x,y,w,h,(i%cols)*w,Math.floor(i/cols)*h,w,h);
  }
  const file = path.join(output, cue.form+".png");
  fs.writeFileSync(file,sheet.toBuffer("image/png"));
  console.log(cue.form, sheet.width, sheet.height, fs.statSync(file).size);
}

// Uncoloured tracery for the first chapter divider. No character colours yet.
const windowMark = createCanvas(400,460);
const pen = windowMark.getContext('2d');
pen.translate(200,12);
pen.strokeStyle = '#a6aaa9';
pen.lineWidth = 2;
function arch(x,y,w,h) {
  pen.beginPath();
  pen.moveTo(x-w,y+h);
  pen.lineTo(x-w,y+w*1.58);
  pen.quadraticCurveTo(x-w,y+w*.6,x,y);
  pen.quadraticCurveTo(x+w,y+w*.6,x+w,y+w*1.58);
  pen.lineTo(x+w,y+h);
  pen.closePath();
  pen.stroke();
}
function ring(x,y,r) {
  pen.beginPath();pen.arc(x,y,r,0,2*Math.PI);pen.stroke();
}
arch(0,0,150,423);
pen.lineWidth=1;
arch(0,8,145,410);
arch(0,23,135,385);
ring(0,146,75);ring(0,146,69);ring(0,146,19);
for(let i=0;i<8;i++) {
  const t=i*Math.PI/4;
  ring(45*Math.cos(t),146+45*Math.sin(t),17);
}
pen.lineWidth=1.65;
for (let x of [-90,0,90]) {
  const y=x===0?222:187;
  arch(x,y,45,408-y);arch(x,y+10,39,390-y);
  ring(x,y+50,21);
  pen.lineWidth=1;
  arch(x-19.5,y+72,19.5,328-y);arch(x+19.5,y+72,19.5,328-y);
  pen.lineWidth=1.65;
}
pen.lineWidth=1;
for (let y of [315,357]) {
   pen.beginPath();pen.moveTo(-135,y);pen.lineTo(135,y);pen.stroke();
}
fs.writeFileSync(path.join(output,'clear-window.png'),windowMark.toBuffer('image/png'));
