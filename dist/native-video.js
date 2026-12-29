(() => {
 const $n=id=>document.getElementById(id);
 const models={
 wan:['https://github.com/Wan-Video/Wan2.2','Primary: official TI2V-5B native portrait 704 × 1280; approximately 24 GB NVIDIA VRAM. Requires first-frame reference per shot.'],
 freevideo:['https://github.com/FlashML-org/FreeVideo/blob/main/docs/Mac.md','Local Mac option: Apple silicon, experimental. Native image-to-video; select a portrait aspect and use one prompt per clip. Not connected automatically.'],
 cog:['https://github.com/zai-org/CogVideo','Alternate: CogVideoX1.5 image-to-video. Requires supported GPU and weights. No local inference integration yet.'],
 sora:['https://github.com/hpcaitech/Open-Sora','Alternate: native 9:16 image-to-video; high-memory GPU. No local inference integration yet.'],
 mochi:['https://github.com/genmoai/mochi','Research only: supplied repository could not be verified. No inference integration.']
 };
 const style='Native full-frame vertical 9:16 cinematic 3D animation in the original OWIW visual canon. Softly beveled block proportions, subtle expressive eyes and brows, sculpted layered hair, believable textured clothing, physically grounded gait and hand movement, natural realistic light, continuous camera movement, stable facial identity and size. No lip sync, no speech, no text overlays, no morphing, no repeated walking in place, no frozen frames, no blurred-fill borders, no GIF.';
 const specific={
 town:'A busy New Year market square with actual pedestrians shopping and crossing, camera glides down from the rooftops toward the mysterious shop. Niko enters the queue.',
 queue:'Show the named everyday activity, with bored pupils in classroom, then a crowded line of residents waiting; stage these as separate shots if possible. Keep camera movement motivated.',
 purchase:'Inside the memory shop, Niko watches the shopkeeper accept the transaction and slide a normal-sized new smartphone into Niko’s hands. Niko smiles with anticipation, then looks toward the glowing jars. No oversized phone.',
 hello:'At home, Niko approaches Grandpa, raises his fist for their familiar greeting, and waits. Grandpa hesitates and looks genuinely puzzled; Niko’s smile slowly fades. Both faces visible.',
 phone:'Niko laughs briefly at Grandpa’s puzzled question, looks down and taps his normal-sized smartphone, then his eyebrows rise and his smile vanishes. Grandpa watches, confused.',
 emptyphoto:'Over the shoulder, Niko sees a bus-stop photo with an empty bench. Rack focus to his stunned face; he takes a step back. Do not generate readable UI text.'
 };
 function build(){const p=String(typeof part==='undefined'?1:part);const ep=episode;return {title:ep.title,part:p,engine:$n('native-engine').value,shots:(ep.parts[p]||[]).map((s,i)=>{
 const names=s.cast.map(id=>CAST.find(c=>c.id===id)).filter(Boolean).map(c=>c.id+': '+c.bio).join(' ');
 const events=s.events?.map(e=>e.actor+' '+e.action+' '+e.prop+' ('+e.expression+')').join('; ')||s.action;
 return {id:i+1,narration:s.narration,planned_seconds:s.duration,prompt:[style,'Location: '+s.location+'. '+(specific[s.stage]||('Action: '+events+'.')),'Cast: '+names,'Story beat to show visually: '+s.narration,'Camera framing: '+s.focus+'. Start with a stable established pose, then purposeful motion and a visible reaction. Keep proportions and clothes matching approved scene reference.'].join(' ')};
 })}}
 const refresh=()=>{const data=build(),sel=$n('native-shot'),old=+sel.value;sel.replaceChildren(...data.shots.map((s,i)=>new Option((i+1)+' · '+s.narration.slice(0,62),i)));sel.value=String(Math.min(old||0,data.shots.length-1));$n('native-prompt').value=data.shots[+sel.value]?.prompt||'';const m=models[$n('native-engine').value];$n('native-docs').href=m[0];$n('native-engine-detail').textContent=m[1];};
 $n('native-shot').onchange=refresh;$n('native-engine').onchange=refresh;
 $n('native-copy').onclick=async()=>{refresh();try{await navigator.clipboard.writeText($n('native-prompt').value);toast('Native shot prompt copied')}catch{$n('native-prompt').select();toast('Select and copy prompt')}};
 $n('native-export').onclick=()=>{const u=URL.createObjectURL(new Blob([JSON.stringify(build(),null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=u;a.download='owiw-native-shots.json';a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)};
 let currentUrl;
 $n('native-file').onchange=()=>{const f=$n('native-file').files[0];if(!f)return;if(currentUrl)URL.revokeObjectURL(currentUrl);currentUrl=URL.createObjectURL(f);const v=$n('native-video');$n('native-preview').hidden=false;v.src=currentUrl;v.onloadedmetadata=()=>{const w=v.videoWidth,h=v.videoHeight,portrait=Math.abs(w/h-9/16)<0.035;$n('native-status').textContent=portrait?'Portrait geometry accepted — review motion & identity':'Not portrait — regenerate in native 9:16';$n('native-info').textContent=w+' × '+h+' · '+v.duration.toFixed(1)+' sec · '+f.name+(portrait?' • Inspect for glitches before approval.':' • No blur or stretch will be applied.');};v.onerror=()=>{$n('native-status').textContent='Cannot play this file; export H.264 MP4';};};
 document.addEventListener('click',e=>{if(e.target.closest('.part,[data-open],#load-pilot,#import-btn,#new-story,#ai-btn'))setTimeout(refresh,250)});
 document.addEventListener('change',e=>{if(e.target.closest('#shot-list'))refresh()});
 refresh();
})();
