/* Osteo-Fit CMF catalog — view toggle, theme toggle, product and set windows, search.
   Image URLs come from window.CAT (built from img/renders.json). */
(function(){
  var body=document.body, root=document.documentElement;
  var CAT=window.CAT||{}, R=CAT.r||{}, S=CAT.s||{};
  /* single-file export: part <img> carry only data-part; fill src from the map */
  document.querySelectorAll('img[data-part]:not([src])').forEach(function(im){var v=R[im.dataset.part]; if(v){im.src=v[0].c}});

  /* ---- view: shape / sku ------------------------------------------------- */
  var VK='osteofit.view';
  function setView(v){
    body.classList.toggle('shape',v==='shape');
    document.getElementById('v-shape').setAttribute('aria-pressed',v==='shape');
    document.getElementById('v-sku').setAttribute('aria-pressed',v!=='shape');
    try{localStorage.setItem(VK,v)}catch(e){}
  }
  var v='shape';
  try{v=localStorage.getItem(VK)||localStorage.getItem('view_bw')||localStorage.getItem('view_w')||'shape'}catch(e){}
  setView(v);
  document.getElementById('v-shape').onclick=function(){setView('shape')};
  document.getElementById('v-sku').onclick=function(){setView('sku')};

  /* ---- theme: dark / light ----------------------------------------------- */
  var TK='osteofit.theme', on=document.getElementById('t-dark'), off=document.getElementById('t-light'),
      mq=window.matchMedia?matchMedia('(prefers-color-scheme:light)'):null;
  function stored(){try{return localStorage.getItem(TK)}catch(e){return null}}
  function applyTheme(t,save,animate){
    if(animate){root.classList.add('theming');setTimeout(function(){root.classList.remove('theming')},300)}
    root.dataset.theme=t;
    on.setAttribute('aria-pressed',t==='dark'); off.setAttribute('aria-pressed',t!=='dark');
    if(save){try{localStorage.setItem(TK,t)}catch(e){}}
  }
  applyTheme(root.dataset.theme==='light'?'light':'dark',false,false);
  on.onclick=function(){applyTheme('dark',true,true)}; off.onclick=function(){applyTheme('light',true,true)};
  if(mq&&mq.addEventListener)mq.addEventListener('change',function(){if(!stored())applyTheme(mq.matches?'light':'dark',false,true)});

  /* ---- set pictures: one large image ------------------------------------- */
  var modal=document.getElementById('modal'),mi=document.getElementById('mi'),
      mx=document.getElementById('mx'),main=document.querySelector('main'),last=null,
      behind=[].slice.call(document.querySelectorAll('.top, main, .turn, footer'));
  function setBehind(on){behind.forEach(function(el){el.inert=on})}
  function openM(title,sub,v){
    document.getElementById('mt').textContent=title; document.getElementById('ms').textContent=sub;
    mi.alt=(title+' '+sub).trim(); mi.width=v.w; mi.height=v.h; mi.src=v.f;
    last=document.activeElement; modal.classList.add('open'); setBehind(true); mx.focus();
  }
  function closeM(){
    if(!modal.classList.contains('open'))return;
    modal.classList.remove('open'); setBehind(false);
    if(last&&last.focus){if(main)main.getBoundingClientRect();last.focus()} last=null;
  }

  /* ---- products: the window of plate.js ----------------------------------- */
  function describe(part,from){
    var it=from&&from.classList.contains('item')&&from.dataset.r===part?from:document.querySelector('.item[data-r="'+part+'"]');
    if(!it)return ''; var d=it.cells?it.cells[0]:(it.querySelector('.desc')||it.querySelector('.vd')); return d?d.textContent:'';
  }
  window.partText=describe;                                              /* position.js */
  function dimension(part){                                              /* the drawing of an anchor screw */
    var g=document.querySelector('.dimz .dimv[data-dim="'+part+'"]'); if(!g)return null;
    g=g.cloneNode(true); g.removeAttribute('hidden');
    var im=g.querySelector('image'); if(im&&im.dataset.href)im.setAttribute('href',im.dataset.href); return g;
  }
  function sizes(part){                                                  /* the other rows of the same screw table */
    var row=document.querySelector('.series tr[data-r="'+part+'"]'); if(!row)return [];
    var l=[].map.call(row.parentNode.querySelectorAll('tr[data-r]'),function(r){
      var m=r.cells[0].textContent.match(/^[\d.]+mm( x [\d.]+mm)+/), p=r.dataset.r;
      return m&&{p:p,n:m[0].replace(/mm x /g,' x ').replace(/mm$/,' mm'),go:function(at){product(p,describe(p),at)}};
    });
    return l.length>1&&l.every(Boolean)?l:[];
  }
  function product(part,sub,at){                                         /* at: the view to keep when another size is chosen */
    var vs=R[part], cut=part.indexOf('|'), d=dimension(part); if(!vs)return;
    if(d)vs=[{l:'Dimensions',c:(vs.filter(function(x){return x.l==='Front'})[0]||vs[0]).c,svg:d}].concat(vs);
    openProduct(part,cut>0?part.slice(0,cut):part,sub,vs,sizes(part),at);
  }
  function openPart(el){
    var part=el.dataset.r, card=el.closest('.card');
    product(part,part.indexOf('|')>0?card.dataset.sub:(describe(part,el)||(card&&card.dataset.sub)||''),el.dataset.at);
  }
  document.addEventListener('click',function(e){
    if(modal.classList.contains('open')){ if(e.target===modal||e.target.id==='mx') closeM(); return; }
    var d=e.target.closest('.dimz'); if(d){product(d.dataset.title,d.dataset.sub||''); return;}
    var s=e.target.closest('.set');
    if(s){var i=S[s.dataset.set]; openM(s.dataset.title,s.dataset.sub,{f:i.f||s.querySelector('img').src,w:i.w,h:i.h}); return;}
    var p=e.target.closest('.var[data-r]')||e.target.closest('tr[data-r], .card[data-r], .zoom[data-r], .pt[data-r], .pk-p [data-r]');
    if(p&&p.closest('.dimg'))pickAnchor(p,true);
    if(p) openPart(p);
  });
  document.addEventListener('keydown',function(e){
    if((e.key==='Enter'||e.key===' ')&&e.target.matches&&e.target.matches('tr[data-r]')){e.preventDefault(); e.target.click()}
  });
  /* hovering a card shows its front view; a closed case or tray shows its open view */
  document.querySelectorAll('.card[data-r] .pic').forEach(function(b){
    b.addEventListener('mouseenter',function(){
      if(b.querySelector('.alt'))return;
      var vs=R[b.closest('.card').dataset.r]||[], want=vs[0]&&vs[0].l==='Closed'?'Open':'Front',
          v=vs.filter(function(x){return x.l===want})[0]; if(!v)return;
      var i=new Image(); i.className='rr alt'; i.alt=''; i.onload=function(){b.classList.add('two')}; i.src=v.c; b.append(i);
    });
  });
  /* anchor screws: one drawing per type; hovering a row previews that model, a click keeps it and opens its window */
  function pickAnchor(row,keep){
    var z=row.closest('.dimg').querySelector('.dimz'); if(!z||!z.offsetParent)return;   /* hidden while searching */
    z.querySelectorAll('.dimv').forEach(function(g){
      var on=g.dataset.dim===row.dataset.r, im=g.querySelector('image');
      if(on&&im.dataset.href){im.setAttribute('href',im.dataset.href); delete im.dataset.href}
      g.toggleAttribute('hidden',!on);
    });
    z.dataset.title=row.dataset.r; z.dataset.sub=row.cells[0].textContent;
    if(keep)row.parentNode.querySelectorAll('tr').forEach(function(x){x.setAttribute('aria-pressed',x===row)});
  }
  document.querySelectorAll('.dimg .dimz').forEach(function(z){
    var t=z.closest('.dimg').querySelector('.parts');
    t.addEventListener('mouseover',function(e){var r=e.target.closest('tr[data-r]'); if(r)pickAnchor(r)});
    t.addEventListener('mouseleave',function(){pickAnchor(t.querySelector('[aria-pressed=true]'))});
  });
  /* hovering a screw table row shows that part in the picture beside it; leaving the table brings the default size back */
  document.querySelectorAll('.group.series').forEach(function(g){
    var z=g.querySelector('.zoom[data-r]'), im=z&&z.querySelector('img'); if(!im)return;
    var part=z.dataset.r, keep=im.cloneNode();
    g.querySelector('.parts').addEventListener('mouseleave',function(){
      if(z.dataset.r===part)return;
      z.dataset.r=part;
      ['srcset','src','width','height'].forEach(function(k){if(keep.hasAttribute(k))im.setAttribute(k,keep.getAttribute(k))});
    });
    g.addEventListener('mouseover',function(e){
      var t=e.target.closest('tr[data-r]'); if(!t||z.dataset.r===t.dataset.r)return;
      var v=R[t.dataset.r][0];
      z.dataset.r=t.dataset.r; im.srcset=''; im.src=v.c; im.width=v.w; im.height=v.h;
    });
  });
  document.addEventListener('keydown',function(e){if(e.key==='Escape')closeM()});
})();

(function(){
  var q=document.getElementById('q'),hits=document.getElementById('hits'),items=[].slice.call(document.querySelectorAll('.item'));
  function esc(s){return s.replace(/[&<>]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;'}[c]})}
  function hl(el,text,term){
    if(!el)return; if(!term){el.textContent=text;return}
    var i=text.toLowerCase().indexOf(term);
    el.innerHTML= i<0?esc(text):esc(text.slice(0,i))+'<mark>'+esc(text.slice(i,i+term.length))+'</mark>'+esc(text.slice(i+term.length));
  }
  items.forEach(function(it){
    it._dEl=it.querySelector('.desc')||it.querySelector('.vd')||(it.cells&&it.cells[0]); it._pEl=it.querySelector('.card>.pn')||it.querySelector('.vp')||(it.cells&&it.cells[1]);
    it._d=it.dataset.d; it._p=it.dataset.p; it._dText=it._dEl?it._dEl.textContent:'';
    it._pText=it.tagName==='TR'?it.cells[1].firstChild.textContent:(it._pEl?it._pEl.textContent:'');
  });
  function run(){
    var term=q.value.trim().toLowerCase().replace(/\s+/g,' ');
    document.body.classList.toggle('q',!!term);
    var n=0;
    items.forEach(function(it){
      var ok=!term||it._d.indexOf(term)>=0||it._p.indexOf(term)>=0;
      it.classList.toggle('hit',ok); if(ok&&!it.classList.contains('var'))n++;
      hl(it._dEl,it._dText,ok&&term?term:'');
      if(it.tagName==='TR'){var tn=it.cells[1].firstChild; if(tn&&tn.nodeType===3){var s=document.createElement('span');it.cells[1].replaceChild(s,tn);} hl(it.cells[1].firstChild,it._pText,ok&&term?term:'');}
      else if(it._pEl) hl(it._pEl,it._pText,ok&&term?term:'');
    });
    document.querySelectorAll('.card.shape').forEach(function(c){c.classList.toggle('has',c.querySelectorAll('.item.hit').length>0)});
    document.querySelectorAll('.group').forEach(function(g){
      var c=g.querySelectorAll('.v-sku .item.hit, tr.item.hit').length; g.classList.toggle('has',c>0);
      var b=g.querySelector('.count'); if(b)b.textContent=term?c+' / '+b.dataset.n:b.dataset.n;
    });
    document.querySelectorAll('.family').forEach(function(f){f.classList.toggle('has',f.querySelectorAll('.group.has').length>0)});
    document.body.classList.toggle('none',!!term&&n===0);
    hits.textContent=term?n+(n===1?' item':' items'):'';
  }
  q.addEventListener('input',run);
  run();
})();

/* ---- first screen: the case opens by itself once (frames from #motion on a canvas) ---- */
(function(){
  var hero=document.querySelector('.hero.play'), data=document.getElementById('motion'); if(!hero||!data)return;
  var c=hero.querySelector('.mo'), x=c.getContext('2d'), btn=hero.querySelector('.mo-btn'), small=innerWidth<=760,
      big=c.clientWidth*Math.min(2,devicePixelRatio||1)>1700&&!((navigator.connection||{}).downlink<5),   /* sharp screen on a fast line */
      urls=JSON.parse(data.textContent)[small?'m':big?'h':'f'], N=urls.length, file=[], bm={}, wait={},
      SEC=4.6, HOLD=900, AHEAD=7,                                     /* seconds to open, pause before it, frames decoded in advance */
      pos=0, to=0, last=0, busy=false, ready=false, seen=false, need=0;
  function near(k){for(var d=0;d<N;d++){if(file[k-d])return k-d; if(file[k+d])return k+d} return -1}   /* nearest frame that has arrived */
  function decode(k){
    if(k<0||bm[k]||wait[k])return; wait[k]=1;
    (file[k] instanceof Blob?createImageBitmap(file[k]):Promise.resolve(file[k])).then(function(b){wait[k]=0; bm[k]=b; if(!busy)draw()},function(){wait[k]=0});
  }
  function pick(k){                                                   /* large frames take too long to decode while drawing: keep a few ready */
    var dir=to>pos||!pos?1:-1, want={}, i, best=-1;
    for(i=0;i<=AHEAD;i++){var n=near(Math.max(0,Math.min(N-1,k+dir*i))); want[n]=1; decode(n)}
    for(i in bm)if(best<0||Math.abs(i-k)<Math.abs(best-k))best=+i;
    for(i in bm)if(!want[i]&&+i!==best){if(bm[i].close)bm[i].close(); delete bm[i]}
    return best<0?null:bm[best];
  }
  function draw(){
    var e=pos*pos*(3-2*pos), i=pick(Math.round(e*(N-1)));
    var r=Math.min(2,devicePixelRatio||1), w=Math.round(c.clientWidth*r), h=Math.round(c.clientHeight*r);
    if(c.width!==w||c.height!==h){c.width=w;c.height=h}
    x.clearRect(0,0,w,h); if(!i)return;
    var u=Math.min(1,e/.2), z=1+(small?.55:0)*(1-u*u*(3-2*u)), s=w/i.width*z;   /* phones: the closed case is drawn larger */
    x.imageSmoothingQuality='high'; x.drawImage(i,(w-i.width*s)/2,(h-i.height*s)/2,i.width*s,i.height*s);
  }
  function tick(now){
    var step=Math.min(100,now-last)/1000/SEC; last=now;
    pos=to>pos?Math.min(to,pos+step):Math.max(to,pos-step*1.6);
    draw(); if(pos!==to)return requestAnimationFrame(tick);
    busy=false; btn.disabled=false; btn.textContent=to?'Close the case':'Open the case';
  }
  function wake(){if(!busy){busy=true;last=performance.now()-16;requestAnimationFrame(tick)}}
  function go(t){to=t; wake()}
  function auto(){if(ready&&seen)setTimeout(function(){if(!to&&btn.disabled)go(1)},HOLD)}
  function get(u){
    var img=function(){return new Promise(function(ok,no){var i=new Image(); i.onload=function(){ok(i)}; i.onerror=no; i.src=u})};
    return window.createImageBitmap&&location.protocol!=='file:'?fetch(u).then(function(r){if(!r.ok)throw 0; return r.blob()}):img();
  }
  function load(k){
    return get(urls[k]).then(function(f){file[k]=f; if(!busy)draw()},function(){})
    .then(function(){if((small||k%2===0)&&!--need){ready=true; auto()}})}
  function start(){                                                   /* first frame, then every 8th, 4th, 2nd, the rest */
    var rank=function(k){return k%8?k%4?k%2?3:2:1:0}, q=[];
    for(var k=0;k<N;k++){if(k)q.push(k); if(small||k%2===0)need++}
    q.sort(function(a,b){return rank(a)-rank(b)||a-b});
    function next(){if(q.length)return load(q.shift()).then(next)}
    load(0).then(function(){for(var j=0;j<6;j++)next()});
  }
  btn.addEventListener('click',function(){go(to?0:1)});
  c.addEventListener('pointerenter',function(e){if(e.pointerType==='mouse'&&ready&&!to&&!busy)go(1)});   /* closed case: hovering opens it */
  addEventListener('resize',draw);
  new IntersectionObserver(function(e,o){if(e[0].isIntersecting){o.disconnect();start()}}).observe(hero);
  new IntersectionObserver(function(e,o){if(e[0].isIntersecting){o.disconnect();seen=true;auto()}},{threshold:.5}).observe(c);
})();

/* the staged panels (css/band.css): the lights come on once, when the panel is first seen */
document.querySelectorAll('.band.staged').forEach(function(b){
  b.classList.add('unlit');
  new IntersectionObserver(function(e,o){if(e[0].isIntersecting){o.disconnect();b.classList.remove('unlit')}},{threshold:.15}).observe(b);
});
