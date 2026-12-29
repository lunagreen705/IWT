/* Verify a portable progress record against a revised author draft; no native save reads. */
const fs=require('node:fs'),L=require('../editor/story-core.js'),K=require('../editor/checkpoint-core.js');
try{const [story,save]=process.argv.slice(2);if(!story||!save)throw Error('Usage: node tools/checkpoint_inspect.cjs story.json checkpoint.json');const result=K.replay(L.parse(fs.readFileSync(story,'utf8')),K.parse(fs.readFileSync(save,'utf8')));console.log(JSON.stringify(result,null,2));}
catch(e){console.error(e.message);process.exitCode=1;}
