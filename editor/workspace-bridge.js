/* Optional local iframe bridge. Standalone editors keep existing behavior. */
(function(){'use strict';
 const token=new URLSearchParams(location.search).get('workspace');
 if(window.parent===window||!token||!/^[a-f0-9]{32}$/.test(token))return;
 const send=(name,data={})=>window.parent.postMessage({kind:'iwt-workspace-bridge',token,name,...data},'*');
 window.IWTWorkspaceBridge={register(api){
  window.addEventListener('message',event=>{
   if(event.source!==window.parent||(location.protocol!=='file:'&&event.origin!==location.origin))return;
   const d=event.data;if(!d||d.kind!=='iwt-workspace-bridge'||d.token!==token)return;
   try{
    if(d.name==='load'){api.load(d.payload);send('loaded');}
    else if(d.name==='collect'){send('snapshot',{payload:api.get()});}
    else if(d.name==='saved')api.saved?.();
   }catch(err){send('error',{message:String(err.message||err)});}
  });
  const routes={'index.html':'script','characters.html':'characters','assets.html':'assets','timeline.html':'timeline','story.html':'story','graph.html':'graph','localization.html':'localization','workspace.html':'workspace'};
  document.addEventListener('click',e=>{const a=e.target.closest('a[href]');if(!a||a.hasAttribute('download'))return;const dest=a.getAttribute('href');if(routes[dest]){e.preventDefault();send('navigate',{tool:routes[dest]});}});
  send('ready');
 }};
})();
