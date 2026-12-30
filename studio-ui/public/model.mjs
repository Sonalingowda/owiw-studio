export const STAGES = [['script','Script'],['scenes','Scenes'],['animation','Animation'],['narration','Narration'],['editing','Editing'],['export','Export']];
export const PRESETS = Object.freeze({character:'niko',town:'owiw-town',visual_style:'owiw-cinematic',narrator:'niko-approved'});
export const ID_RE = /^[A-Za-z0-9_-]{1,80}$/;
const jobStates = ['queued','running','completed','failed','cancelled'];
const stageStates = ['pending','running','completed','failed','skipped','cancelled'];
export const isActive = job => ['queued','running'].includes(job?.state);
export const isReady = cap => cap?.ready===true && cap?.engine?.api_version===1 && cap?.engine?.features?.generate===true && Object.values(PRESETS).every(p=>Array.isArray(cap.engine.preset_ids)&&cap.engine.preset_ids.includes(p));
export function makeRequest(script,mode,settings,requestId){
  const text=script.trim();if(!text||text.length>80000)throw new Error('Enter a script or story prompt (up to 80,000 characters).');
  if(!['single','two_part'].includes(mode)||(typeof requestId!=='string'||!ID_RE.test(requestId)))throw new Error('Invalid production request.');
  return {request_id:requestId,script:text,episode_mode:mode,presets:{...PRESETS},settings:{duration_seconds:Number(settings.duration_seconds),aspect_ratio:settings.aspect_ratio,narration_speed:Number(settings.narration_speed),narration_delivery:settings.narration_delivery}};
}
export function normalizedJob(j){
  if(!j||typeof j.id!=='string'||!ID_RE.test(j.id)||!jobStates.includes(j.state))throw new Error('Invalid job response from engine.');
  const stages=STAGES.map(([id,label])=>{
    const s=Array.isArray(j.stages)?j.stages.find(s=>s?.id===id):null;
    const count=Number.isFinite(s?.completed)&&Number.isFinite(s?.total)&&s.total>0&&s.completed>=0&&s.completed<=s.total?{completed:s.completed,total:s.total,unit:typeof s.unit==='string'?s.unit.slice(0,32):''}:null;
    return {id,label,state:stageStates.includes(s?.state)?s.state:'unknown',count,message:typeof s?.message==='string'?s.message.slice(0,300):''};
  });
  const readyOutputs=Array.isArray(j.outputs)?j.outputs.filter(o=>o?.status==='ready'&&typeof o.id==='string'&&ID_RE.test(o.id)&&['single','part1','part2','combined'].includes(o.part)):[];
  return {id:j.id,state:j.state,title:typeof j.title==='string'?j.title.slice(0,180):'Untitled episode',created_at:typeof j.created_at==='string'?j.created_at:'',episode_mode:j.episode_mode,progress_percent:typeof j.progress_percent==='number'&&Number.isFinite(j.progress_percent)&&j.progress_percent>=0&&j.progress_percent<=100?j.progress_percent:null,stages,outputs:readyOutputs,retryable:j.retryable===true,resumable:j.resumable===true,message:typeof j.message==='string'?j.message.slice(0,700):'',error:typeof j.error==='string'?j.error.slice(0,700):''};
}
export function outputUrl(jobId,outputId,download=false){if(typeof jobId!=='string'||typeof outputId!=='string'||!ID_RE.test(jobId)||!ID_RE.test(outputId))throw new Error('Invalid export ID');return `/api/v1/jobs/${jobId}/outputs/${outputId}${download?'?download=1':''}`;}
export const outputLabel = part=>({single:'Video',part1:'Part 1',part2:'Part 2',combined:'Combined'})[part]||'Video';
export function formatDuration(n){if(!Number.isFinite(n)||n<0)return '';return `${Math.floor(n/60)}:${String(Math.floor(n%60)).padStart(2,'0')}`;}

export const scriptSupported=(cap,script)=>cap?.engine?.features?.script_mode!=='approved_episode_only'||(typeof cap.engine.approved_script==='string'&&script.trim().replace(/\s+/g,' ').toLowerCase()===cap.engine.approved_script.trim().replace(/\s+/g,' ').toLowerCase());
