(function () {
  'use strict';
  var O=window.Oasis, T=window.T, w=document.getElementById('welcome');
  document.title=T.site;
  document.querySelector('.brand-row a').textContent=T.site;
  document.querySelector('.brand-row a').setAttribute('aria-label',T.site);
  document.querySelector('.hero h1').textContent=T.site;
  document.querySelector('.hero .eyebrow').textContent=T.entrance;
  document.querySelector('.hero .tag').textContent=T.tagline;
  document.querySelector('.hero-player').setAttribute('aria-label',T.welcomeLabel);
  document.querySelector('.section').setAttribute('aria-label',T.all);
  document.querySelector('.site-footer p').textContent=T.site+' · '+T.entrance;
  document.querySelectorAll('noscript').forEach(function(n){n.textContent=T.noScript});
  w.innerHTML=O.figure(window.WELCOME,{eager:true,video:true})+'<div class="welcome-controls"></div>';
  var wplayer=w.querySelector('.welcome-controls'), video=w.querySelector('video.talk');
  var wapi=O.createPlayer(wplayer,window.WELCOME,{video:video});
  var welcomeTranscript=wplayer.querySelector('.transcript');
  var transcriptToggle=document.createElement('button');
  transcriptToggle.type='button';
  transcriptToggle.className='welcome-transcript-toggle';
  transcriptToggle.setAttribute('aria-controls','welcome-transcript');
  welcomeTranscript.id='welcome-transcript';
  var mobileWelcome=window.matchMedia('(max-width: 559px)');
  var transcriptExpanded=!mobileWelcome.matches;
  function syncWelcomeTranscript(){
    welcomeTranscript.hidden=mobileWelcome.matches&&!transcriptExpanded;
    transcriptToggle.setAttribute('aria-expanded',String(transcriptExpanded));
    transcriptToggle.textContent=transcriptExpanded?T.transcriptHide:T.transcriptShow;
  }
  transcriptToggle.addEventListener('click',function(){
    transcriptExpanded=!transcriptExpanded;
    syncWelcomeTranscript();
  });
  welcomeTranscript.parentNode.insertBefore(transcriptToggle,welcomeTranscript);
  if(mobileWelcome.addEventListener) mobileWelcome.addEventListener('change',syncWelcomeTranscript);
  else mobileWelcome.addListener(syncWelcomeTranscript);
  syncWelcomeTranscript();
  if(new URLSearchParams(location.search).get('scan')==='1') O.startWithGesture(wapi,{root:wplayer,title:T.site,label:T.welcomeTap,cta:T.welcomeTap,media:O.figure(window.WELCOME,{eager:true})});
  wplayer.insertAdjacentHTML('afterbegin','<p class="pt">'+O.icon('volume')+T.listen+'</p>');
  function card(p){return '<a class="card" href="plant.html?p='+encodeURIComponent(p.id)+'&lang='+O.lang+'" aria-label="'+O.esc(p.name+' — '+T.listenHint)+'">'+O.figure(p)+'<h3>'+O.esc(p.name)+'</h3>'+(p.sci?'<p class="sci">'+O.esc(p.sci)+'</p>':'')+'<span class="hint"><span class="dot">'+O.icon('play')+'</span>'+T.listenHint+'</span></a>';}
  document.getElementById('grid').innerHTML=window.PLANTS.slice().sort(function(a,b){return a.n-b.n}).map(card).join('');
})();
