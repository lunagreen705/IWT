// Inspect real Ren'Py screenshots produced by tools/test_engine.py --screens DIR.
const assert = require('node:assert/strict');
const path = require('node:path');
const {createCanvas, loadImage} = require('@napi-rs/canvas');

const dir = process.argv[2];
assert(dir, 'node tools/test_traces.cjs <screenshots-directory>');

// Each trace has its own DOS edge and its own piece of the 400 × 460 window.
const regions = {
  vera:    [[580,636,120,7], [805,483,260,42]],
  mila:    [[59,70,51,52], [805,341,80,140]],
  laurent: [[1077,76,88,84], [860,196,150,150]],
  gideon:  [[119,606,253,28], [985,341,80,140]],
  aurelia: [[978,577,181,59], [895,375,80,106]],
};

async function read(name) {
  const image = await loadImage(path.join(dir, name + '.png'));
  assert.deepEqual([image.width,image.height], [1280,720]);
  const g = createCanvas(1280,720).getContext('2d');
  g.drawImage(image, 0, 0);
  return g;
}

function colour(g, rect) {
  const bytes = g.getImageData(...rect).data;
  let count = 0;
  for (let i=0; i<bytes.length; i+=4) {
    const r=bytes[i], b=bytes[i+2], green=bytes[i+1];
    if (Math.max(r,green,b)-Math.min(r,green,b) > 45) ++count;
  }
  return count;
}

(async () => {
  const all = await read('five');
  async function checkNight(name, people) {
    const night = await read(name);
    for (const [owner, pair] of Object.entries(regions)) {
      for (const rect of pair) {
        const count = colour(night, rect);
        const total = colour(all, rect);
        assert(total > 60, 'Missing trace in five.png ' + owner);
        assert.equal(count, people.includes(owner) ? total : 0, name + ' / ' + owner + ' / ' + rect);
      }
    }
  }
  for (const key of Object.keys(regions)) await checkNight('night_' + key, [key]);
  await checkNight('sheets/pair/night_mila_laurent', ['mila', 'laurent']);
  // Repeating Mila changes the sentence, not the window. All panes survive to morning.
  for (const name of ['five_mila', 'notebook']) {
    const scene = await read(name);
    const plate = [735,113,400,460];
    assert(Buffer.from(all.getImageData(...plate).data).equals(Buffer.from(scene.getImageData(...plate).data)),
           name + ' window changed');
  }
  const overlay = await read('five_overlay');
  for (const [name, [edge]] of Object.entries(regions)) {
    assert.equal(colour(overlay, edge), colour(all, edge), name + ' edge clipped by overlay');
  }
  console.log('OK five individual DOS traces, separate panes, combined window, next morning and overlay');

  // A lone file must leave exactly the same workbench as two missing files.
  for (const mode of ['old', 'new', 'both']) {
    async function workbench(folder) {
      const g = await read('sheets/' + folder + '/sheet_' + mode);
      return Buffer.from(g.getImageData(83, 210, 1114, 300).data);
    }
    const lines = await workbench('neither');
    for (const folder of ['old-only', 'new-only']) {
      assert(lines.equals(await workbench(folder)), folder + ' / ' + mode + ' mixed plates');
    }
    assert(!lines.equals(await workbench('pair')), mode + ' never loaded the pair');
  }
  console.log('OK Mila + Laurent traces and W-17 full workbench in all three views');
})().catch(e => { console.error(e); process.exitCode = 1; });
