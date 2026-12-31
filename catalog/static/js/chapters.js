/* Osteo-Fit CMF catalog — two ways to read the main page, chosen in the top bar:
   html.pg  one product line per screen, turned sideways with the menu, the bar below, the arrow keys or a swipe;
   without  the single long page, in its original order.
   Loaded last: search (body.q) and the enlarged views come from catalog.js and plate.js. Layout: css/chapters.css. */
(function(){
  var rail=document.querySelector('main'), ch=rail?[].slice.call(rail.querySelectorAll('.ch')):[]; if(!ch.length)return;
  var root=document.documentElement, body=document.body, $=function(i){return document.getElementById(i)}, pv=$('pv'), nx=$('nx'), now=$('now'), q=$('q'),
      foot=document.querySelector('footer'), sets=$('sets'), menu=document.querySelector('.top nav'), tabs=[].slice.call(menu.querySelectorAll('a:not(.one)')),
      calm=matchMedia('(prefers-reduced-motion:reduce)'), cur=-1, timer=0, held=false, KEY='osteofit.page';

  function paged(){return root.classList.contains('pg')}
  function finding(){return body.classList.contains('q')}
  function smooth(){return calm.matches?'auto':'smooth'}
  function find(id){var e=id&&$(id); return e?Math.max(0,ch.indexOf(e.closest('.ch'))):-1}
  function name(i){return ch[i]?ch[i].dataset.t:''}
  function here(){return location.hash.slice(1)}
  function plain(){return location.pathname+location.search}        /* the first screen has the plain address */

  function arrange(p){                                             /* the complete sets sit before the product lines on the long page, beside the packaging when turned */
    if(p)ch[ch.length-1].prepend(sets); else{ch[0].append(sets); rail.after(foot)}
  }
  function mark(i){                                                /* menu and bar show screen i */
    if(i===cur)return; cur=i;
    tabs.forEach(function(t,k){t.setAttribute('aria-current',k===i)});
    var t=tabs[i]; menu.scrollTo({left:t.offsetLeft-menu.offsetLeft-(menu.clientWidth-t.offsetWidth)/2,behavior:smooth()});
    pv.disabled=!i; nx.disabled=i===ch.length-1; pv.textContent=name(i-1); nx.textContent=name(i+1); now.textContent=(i+1)+' / '+ch.length;
  }
  function warm(i,all){                                            /* pictures below the fold and on the next screen are ready before they are seen */
    if(!ch[i])return; var n=0;
    [].some.call(ch[i].querySelectorAll('img[loading=lazy]'),function(im){if(im.getClientRects().length){im.loading='eager'; n++} return !all&&n>=14});
  }
  function settle(){                                               /* the screen has stopped moving */
    clearTimeout(timer); timer=0; if(!paged()||finding())return;
    var x=cur*rail.clientWidth; if(Math.abs(rail.scrollLeft-x)>1)rail.scrollTo({left:x,behavior:'instant'});
    if(foot.parentNode!==ch[cur])ch[cur].append(foot);             /* the company lines close every screen */
    if(Math.max(0,find(here()))!==cur)history.replaceState(null,'',cur?tabs[cur].hash:plain());
    warm(cur,true); warm(cur+1); warm(cur-1);
  }
  function go(i,to){                                               /* to: element inside the screen */
    i=Math.max(0,Math.min(ch.length-1,i)); var far=cur<0||Math.abs(i-cur)!==1, same=i===cur, x=i*rail.clientWidth;
    if(!same||!to)ch[i].scrollTo({top:0,behavior:same?smooth():'instant'});
    if(!same&&far&&cur>=0){ch[i].classList.remove('in'); void ch[i].offsetWidth; ch[i].classList.add('in')}
    mark(i); rail.scrollTo({left:x,behavior:far?'instant':smooth()});
    if(to)ch[i].scrollTo({top:to.getBoundingClientRect().top-ch[i].getBoundingClientRect().top+ch[i].scrollTop-(parseFloat(getComputedStyle(to).scrollMarginTop)||0),behavior:same?smooth():'instant'});
    clearTimeout(timer); timer=0; if(far)settle(); else timer=setTimeout(settle,1200);
  }
  function open(id,push){
    var e=$(id), i=Math.max(0,find(id)), top=!e||e===rail||e===ch[i]||!e.previousElementSibling&&e.parentNode===ch[i];   /* the start of its screen */
    if(q.value){q.value=''; q.dispatchEvent(new Event('input'))}
    var to=!i&&top?'':'#'+id; if(push&&location.hash!==to)history.pushState(null,'',to||plain());
    go(i,top?null:e);
  }

  /* groups of a product line, beside or above its pictures */
  ch.forEach(function(c){
    var w=c.classList.contains('family')&&c.querySelector('.wrap'), g=w?w.querySelectorAll('.group'):[]; if(g.length<2)return;
    var n=document.createElement('nav'); n.className='gidx'; n.setAttribute('aria-label',c.dataset.t);
    [].forEach.call(g,function(x,k){
      var a=document.createElement('a'), i=document.createElement('i'); x.id=c.id+'-'+(k+1); a.href='#'+x.id;
      i.textContent=x.querySelector('.count').dataset.n; a.append(x.querySelector('h3').textContent,i); n.append(a);
    });
    w.prepend(n);
  });

  /* switch between the two ways without losing the place */
  function spot(){                                                 /* last section or group that has reached the top of the window */
    var best='', top=document.querySelector('.top').getBoundingClientRect().bottom+90;
    [].forEach.call((paged()?ch[cur]:rail).querySelectorAll('.family,.system,.sets,.group'),function(e){if(e.id&&e.getClientRects().length&&e.getBoundingClientRect().top<=top)best=e.id});
    return best||(paged()&&cur?ch[cur].id:'');
  }
  function buttons(){$('m-pages').setAttribute('aria-pressed',paged()); $('m-scroll').setAttribute('aria-pressed',!paged())}
  function choose(p){
    if(p===paged())return; if(q.value){q.value=''; q.dispatchEvent(new Event('input'))}
    var id=spot(); root.classList.toggle('pg',p); try{localStorage.setItem(KEY,p?'pages':'scroll')}catch(e){}
    buttons(); arrange(p); cur=-1; clearTimeout(timer); timer=0;
    if(p){scrollTo({top:0,behavior:'instant'}); open(id,false)}
    else{history.replaceState(null,'',id?'#'+id:plain()); if(id)$(id).scrollIntoView({behavior:'instant'}); else scrollTo({top:0,behavior:'instant'})}
    dispatchEvent(new Event('resize'));                            /* the first-screen canvas has a new size */
  }
  $('m-pages').onclick=function(){choose(true)}; $('m-scroll').onclick=function(){choose(false)};

  function stopped(){mark(Math.max(0,Math.min(ch.length-1,Math.round(rail.scrollLeft/rail.clientWidth)))); settle()}
  rail.addEventListener('scroll',function(){if(paged()&&!finding()&&!held){clearTimeout(timer); timer=setTimeout(stopped,140)}},{passive:true});
  rail.addEventListener('touchstart',function(){held=true},{passive:true});
  ['touchend','touchcancel'].forEach(function(k){rail.addEventListener(k,function(e){if(e.touches.length)return; held=false; if(paged()&&!finding()){clearTimeout(timer); timer=setTimeout(stopped,200)}},{passive:true})});
  addEventListener('resize',function(){if(paged()&&!finding()&&cur>=0)rail.scrollTo({left:cur*rail.clientWidth,behavior:'instant'})});
  pv.onclick=function(){open(tabs[cur-1].hash.slice(1),true)};
  nx.onclick=function(){open(tabs[cur+1].hash.slice(1),true)};
  document.addEventListener('click',function(e){
    var a=paged()&&e.target.closest('a[href^="#"]'); if(!a||e.defaultPrevented||e.button||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
    e.preventDefault(); open(a.hash.slice(1),!a.closest('.gidx'));
  });
  addEventListener('popstate',function(){
    var i=Math.max(0,find(here())); if(!paged()||i===cur)return;
    mark(i); rail.scrollTo({left:i*rail.clientWidth,behavior:'instant'}); settle();
  });
  document.addEventListener('keydown',function(e){
    var t=e.target; if(!paged()||finding()||e.defaultPrevented||e.ctrlKey||e.metaKey||e.altKey||document.querySelector('.modal.open,.pm.open')||/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))return;
    if(e.key==='ArrowRight'&&!nx.disabled){e.preventDefault(); nx.click()}
    else if(e.key==='ArrowLeft'&&!pv.disabled){e.preventDefault(); pv.click()}
    else if(!t.closest||!t.closest('.ch')){                                    /* nothing on the screen has focus yet: scroll it anyway */
      var c=ch[cur], p=c.clientHeight*.88, d={PageDown:p,PageUp:-p,ArrowDown:60,ArrowUp:-60,Home:-1e6,End:1e6}[e.key];
      if(e.key===' '&&!(t.closest&&t.closest('button,a')))d=e.shiftKey?-p:p;
      if(d){e.preventDefault(); c.scrollBy({top:d,behavior:smooth()})}
    }
  });
  /* the search list runs over all screens; leaving it brings the screen back */
  var found=false;
  q.addEventListener('input',function(){
    var on=finding(); if(paged()&&on)rail.scrollTop=0; if(on===found)return; found=on; if(!paged())return;
    if(on)rail.append(foot); else{rail.scrollTop=0; settle()}
  });
  [$('v-shape'),$('v-sku')].forEach(function(b){b.addEventListener('click',function(){if(paged())warm(cur,true)})});
  addEventListener('beforeprint',function(){arrange(false)});
  addEventListener('afterprint',function(){if(paged()){arrange(true); (finding()?rail:ch[cur]).append(foot)}});

  buttons();
  if(paged()){arrange(true); open(here(),false)}
  else if(here()&&$(here()))setTimeout(function(){$(here()).scrollIntoView()},0);
})();
