/* Osteo-Fit CMF catalog — view toggle, theme toggle, zoom modal, search.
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
  var TK='osteofit.theme', tb=document.getElementById('t-dark'),
      mq=window.matchMedia?matchMedia('(prefers-color-scheme:light)'):null;
  function stored(){try{return localStorage.getItem(TK)}catch(e){return null}}
  function applyTheme(t,save,animate){
    if(animate){root.classList.add('theming');setTimeout(function(){root.classList.remove('theming')},300)}
    root.dataset.theme=t;
    if(tb){tb.setAttribute('aria-pressed',t==='dark');tb.setAttribute('aria-label',t==='dark'?'다크 모드 (켜짐)':'다크 모드 (꺼짐)')}
    if(save){try{localStorage.setItem(TK,t)}catch(e){}}
  }
  applyTheme(root.dataset.theme==='light'?'light':'dark',false,false);
  if(tb)tb.onclick=function(){applyTheme(root.dataset.theme==='dark'?'light':'dark',true,true)};
  if(mq&&mq.addEventListener)mq.addEventListener('change',function(){if(!stored())applyTheme(mq.matches?'light':'dark',false,true)});

  /* ---- zoom modal: one button per view, dimension drawings, set images ------- */
  var modal=document.getElementById('modal'),mi=document.getElementById('mi'),mv=document.getElementById('mv'),
      mx=document.getElementById('mx'),main=document.querySelector('main'),last=null,
      behind=[].slice.call(document.querySelectorAll('.top, main, footer'));
  function setBehind(on){behind.forEach(function(el){el.inert=on})}
  function show(v){mi.width=v.w; mi.height=v.h; mi.src=v.f||v.c}
  function openM(title,sub,views,svg){   /* svg: a dimension drawing, shown before the views */
    document.getElementById('mt').textContent=title; document.getElementById('ms').textContent=sub;
    mi.alt=(title+' '+sub).trim(); mv.textContent=''; mi.hidden=!!svg;
    var first=views[0].l==='Closed'&&views[1]?1:0;   /* the enlarged view starts with the lid open */
    if(svg){
      svg=svg.cloneNode(true); svg.classList.add('big'); mi.before(svg);
      views=[{l:'Dimensions',c:(views.filter(function(x){return x.l==='Front'})[0]||views[0]).c,svg:true}].concat(views);
    }else show(views[first]);
    if(views.length>1)views.forEach(function(v,i){
      var b=document.createElement('button'),im=document.createElement('img');
      b.type='button'; b.setAttribute('aria-pressed',i===first); im.src=v.c; im.alt=''; im.className='rr'; b.append(im,v.l);
      b.onclick=function(){
        if(svg)svg.toggleAttribute('hidden',!v.svg);
        mi.hidden=!!v.svg; if(!v.svg)show(v);
        [].forEach.call(mv.children,function(x){x.setAttribute('aria-pressed',x===b)});
      };
      mv.append(b);
    });
    last=document.activeElement; modal.classList.add('open'); setBehind(true); mx.focus();
  }
  function closeM(){
    if(!modal.classList.contains('open'))return;
    modal.classList.remove('open'); setBehind(false); mv.textContent='';
    var g=modal.querySelector('.dimv'); if(g)g.remove();
    if(last&&last.focus){if(main)main.getBoundingClientRect();last.focus()} last=null;
  }
  function describe(part,from){
    var it=from.classList.contains('item')&&from.dataset.r===part?from:document.querySelector('.item[data-r="'+part+'"]');
    if(!it)return ''; var d=it.cells?it.cells[0]:(it.querySelector('.desc')||it.querySelector('.vd')); return d?d.textContent:'';
  }
  function openPart(el){
    var part=el.dataset.r, card=el.closest('.card'), cut=part.indexOf('|'); if(!R[part])return;
    var sub=cut>0?card.dataset.sub:(describe(part,el)||(card&&card.dataset.sub)||'');
    openM(cut>0?part.slice(0,cut):part,sub,R[part]);
  }
  document.addEventListener('click',function(e){
    if(modal.classList.contains('open')){ if(e.target===modal||e.target.id==='mx') closeM(); return; }
    var d=e.target.closest('.dimz'); if(d){openM(d.dataset.title,d.dataset.sub||'',R[d.dataset.title],d.querySelector('.dimv:not([hidden])')); return;}
    var s=e.target.closest('.set');
    if(s){var i=S[s.dataset.set]; openM(s.dataset.title,s.dataset.sub,[{f:i.f||s.querySelector('img').src,w:i.w,h:i.h}]); return;}
    var p=e.target.closest('.var[data-r]')||e.target.closest('tr[data-r], .card[data-r], .zoom[data-r]');
    if(p&&p.closest('.dimg')&&pickAnchor(p,true))return;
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
  /* anchor screws: one drawing per type; hovering a row previews that model, a click keeps it */
  function pickAnchor(row,keep){
    var z=row.closest('.dimg').querySelector('.dimz'); if(!z||!z.offsetParent)return false;   /* hidden while searching */
    z.querySelectorAll('.dimv').forEach(function(g){
      var on=g.dataset.dim===row.dataset.r, im=g.querySelector('image');
      if(on&&im.dataset.href){im.setAttribute('href',im.dataset.href); delete im.dataset.href}
      g.toggleAttribute('hidden',!on);
    });
    z.dataset.title=row.dataset.r; z.dataset.sub=row.cells[0].textContent;
    if(keep){
      row.parentNode.querySelectorAll('tr').forEach(function(x){x.setAttribute('aria-pressed',x===row)});
      z.scrollIntoView({block:'nearest'});
    }
    return true;
  }
  document.querySelectorAll('.dimg .dimz').forEach(function(z){
    var t=z.closest('.dimg').querySelector('.parts');
    t.addEventListener('mouseover',function(e){var r=e.target.closest('tr[data-r]'); if(r)pickAnchor(r)});
    t.addEventListener('mouseleave',function(){pickAnchor(t.querySelector('[aria-pressed=true]'))});
  });
  /* hovering a screw table row shows that part in the picture beside it */
  document.querySelectorAll('.group.series').forEach(function(g){
    var z=g.querySelector('.zoom[data-r]'), im=z&&z.querySelector('img'); if(!im)return;
    g.addEventListener('mouseover',function(e){
      var t=e.target.closest('tr[data-r]'); if(!t||z.dataset.r===t.dataset.r)return;
      var v=R[t.dataset.r][0], b=z.querySelector('.sbar');
      z.dataset.r=t.dataset.r; im.srcset=''; im.src=v.c; im.width=v.w; im.height=v.h; if(b)b.style.visibility='hidden';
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
    hits.textContent=term?n+'건':'';
  }
  q.addEventListener('input',run);
  var h=location.hash.replace('#','');
  if(h&&/^[a-z]+$/.test(h)&&document.getElementById(h)){setTimeout(function(){document.getElementById(h).scrollIntoView()},0)}
  run();
})();
