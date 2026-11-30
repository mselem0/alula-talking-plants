(function () {
  'use strict';
  var O=window.Oasis, T=window.T, app=document.getElementById('app');
  var list=window.PLANTS.slice().sort(function(a,b){return a.n-b.n});
  var id=new URLSearchParams(location.search).get('p'), i=list.findIndex(function(p){return p.id===id});
  document.title=T.site; document.querySelector('.brand-row a').textContent=T.site;
  document.querySelector('.brand-row a').setAttribute('aria-label',T.site);
  document.querySelector('.site-footer p').textContent=T.site+' · '+T.entrance;
  document.querySelectorAll('noscript').forEach(function(n){n.textContent=T.noScript});
  if(i<0){document.title=T.notFoundPage+' - '+T.site;app.innerHTML='<div class="notfound"><div class="frame">'+O.placeholder({name:'?'},false)+'</div><h1>'+O.esc(T.notFoundTitle)+'</h1><p>'+O.esc(T.notFound)+'</p><a class="btn primary" href="index.html?lang='+O.lang+'#plants">'+O.icon('grid')+O.esc(T.all)+'</a></div>';return;}
  var p=list[i],prev=list[(i-1+list.length)%list.length],next=list[(i+1)%list.length]; document.title=p.name+' - '+T.site;
  app.innerHTML='<div class="plant-grid"><div class="media">'+O.figure(p,{eager:true,name:true,video:true})+'</div><div class="body"><div class="plant-meta"><h1>'+O.esc(p.name)+'</h1>'+(p.sci?'<p class="sci">'+O.esc(p.sci)+'</p>':'')+'</div><div class="panel" style="margin-top:20px"><div id="player"></div></div><div class="ask" aria-disabled="true"><span class="ic">'+O.icon('chat')+'</span><div><strong>'+O.esc(T.ask)+' <span class="soon">'+O.esc(T.soon)+'</span></strong><small>'+O.esc(T.askDesc)+'</small></div></div><nav class="pn" aria-label="'+O.esc(T.all)+'"><a class="prev" href="plant.html?p='+encodeURIComponent(prev.id)+'&lang='+O.lang+'" rel="prev">'+O.icon('prev')+'<span><small>'+O.esc(T.prev)+'</small>'+O.esc(prev.name)+'</span></a><a class="next" href="plant.html?p='+encodeURIComponent(next.id)+'&lang='+O.lang+'" rel="next"><span><small>'+O.esc(T.next)+'</small>'+O.esc(next.name)+'</span>'+O.icon('next')+'</a><a class="all" href="index.html?lang='+O.lang+'#plants">'+O.icon('grid')+O.esc(T.all)+'</a></nav></div></div>';
  var root=document.getElementById('player'),api=O.createPlayer(root,p,{video:app.querySelector('video.talk')});
  O.startWithGesture(api,{root:root,title:p.name,label:T.tap,cta:T.tap,media:O.figure(p,{eager:true,name:false}).replace('class="frame','class="tts-frame frame')});
})();
