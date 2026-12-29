/* Optional local iframe bridge. Standalone editors keep existing behavior. */
(function(){'use strict';
 const token=new URLSearchParams(location.search).get('workspace');
 if(window.parent===window||!token||!/^[a-f0-9]{32}$/.test(token))return;
 const send=(name,data={})=>window.parent.postMessage({kind:'iwt-workspace-bridge',token,name,...data},'*');
 window.IWTWorkspaceBridge={register(api){
  let revision=0,loaded=false;
  const changed=()=>{if(loaded){revision++;send('changed',{revision});}};
  for(const name of ['input','change','click'])document.addEventListener(name,changed);
  window.addEventListener('message',event=>{
   if(event.source!==window.parent||(location.protocol!=='file:'&&event.origin!==location.origin))return;
   const d=event.data;if(!d||d.kind!=='iwt-workspace-bridge'||d.token!==token)return;
   try{
    if(d.name==='load'){loaded=false;api.load(d.payload);loaded=true;send('loaded');}
    else if(d.name==='collect'){if(d.payload?.flush)document.activeElement?.blur();send('snapshot',{payload:api.get(),request:d.payload?.request,revision});}
    else if(d.name==='saved'&&(d.payload?.revision===revision||d.payload?.revision===undefined))api.saved?.();
   }catch(err){send('error',{message:String(err.message||err),request:d.payload?.request});}
  });
  const routes={'index.html':'script','characters.html':'characters','assets.html':'assets','timeline.html':'timeline','story.html':'story','graph.html':'graph','localization.html':'localization','workspace.html':'workspace'};
  document.addEventListener('click',e=>{const a=e.target.closest('a[href]');if(!a||a.hasAttribute('download'))return;const dest=a.getAttribute('href');if(routes[dest]){e.preventDefault();send('navigate',{tool:routes[dest]});}});
  send('ready');
 }};
})();
