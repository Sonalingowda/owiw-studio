import test from 'node:test';import assert from 'node:assert/strict';import {isReady,makeRequest,normalizedJob,outputUrl,PRESETS,STAGES} from '../public/model.mjs';
const ready={ready:true,engine:{api_version:1,features:{generate:true},preset_ids:Object.values(PRESETS)}};
test('ready only for compatible and all locked presets',()=>{assert.equal(isReady(ready),true);assert.equal(isReady({...ready,ready:false}),false);assert.equal(isReady({...ready,engine:{...ready.engine,preset_ids:['niko']}}),false);assert.equal(isReady(null),false)});
test('request keeps exact original text and locked preset IDs',()=>{const j=makeRequest('  In this town\nNiko runs.  ','two_part',{duration_seconds:60,aspect_ratio:'9:16',narration_speed:1,narration_delivery:'storytelling'},'test-id');assert.equal(j.script,'In this town\nNiko runs.');assert.equal(j.episode_mode,'two_part');assert.deepEqual(j.presets,PRESETS);assert.throws(()=>makeRequest(' ','single',{},'x'));assert.throws(()=>makeRequest('a','invalid',{},'x'))});
test('no fabricated progress for unknown stages, units or output',()=>{const j=normalizedJob({id:'job1',state:'running',stages:[{id:'animation',state:'running',completed:10,total:20,unit:'frames'}],outputs:[{id:'x',part:'part1',status:'rendering'}]});assert.equal(j.progress_percent,null);assert.equal(j.stages.length,STAGES.length);assert.equal(j.stages[0].state,'unknown');assert.equal(j.stages[2].count.completed,10);assert.equal(j.outputs.length,0)});
test('completion is not assumed from job terminal state',()=>{const j=normalizedJob({id:'job',state:'completed',progress_percent:100,outputs:[]});assert.equal(j.outputs.length,0);assert.ok(j.stages.every(x=>x.state==='unknown'));});
test('ready exports only, invalid output IDs rejected, recovery flags carried',()=>{const j=normalizedJob({id:'job',state:'failed',retryable:true,resumable:true,outputs:[{id:'p1',part:'part1',status:'ready'},{id:'pending',part:'part2',status:'running'},{part:'part2',status:'ready'},{id:'../bad',part:'combined',status:'ready'}]});assert.deepEqual(j.outputs.map(x=>x.id),['p1']);assert.equal(j.retryable,true);assert.equal(j.resumable,true);assert.throws(()=>normalizedJob({state:'completed'}));assert.throws(()=>outputUrl('job','../x'));assert.equal(outputUrl('job','p1',true),'/api/v1/jobs/job/outputs/p1?download=1')});

import {scriptSupported} from '../public/model.mjs';
test('approved-only engine refuses uncompiled scripts',()=>{
  const cap={engine:{features:{script_mode:'approved_episode_only'},approved_script:'Approved\n story'}};
  assert.equal(scriptSupported(cap,'approved   story'),true);
  assert.equal(scriptSupported(cap,'a different idea'),false);
  assert.equal(scriptSupported({engine:{features:{}}},'another script'),true);
});
