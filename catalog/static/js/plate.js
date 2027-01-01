/* Osteo-Fit CMF catalog — product window: views, 3D, other sizes, anodized colour (plates only).
   Opened by catalog.js. window.CAT.p = product -> plate {c: standard colour, m: 3D file, a: camera azimuth} or screw {s: turning pictures, js/spin.js}; window.CAT.v = 3D viewer module. */
(function(){
  var CAT=window.CAT||{}, P=CAT.p||{}, $=function(i){return document.getElementById('pm-'+i)};
  var pm=document.getElementById('pm'); if(!pm)return;
  var COLORS=[['silver','Silver','#c4c4c1'],['gold','Gold','#d9c06a'],['green','Green','#4fae97'],['blue','Blue','#6c6db8']],   /* screen colours, not measured values */
      CAN3D=location.protocol!=='file:'&&!!window.DecompressionStream&&!!window.WebGL2RenderingContext,
      behind=[].slice.call(document.querySelectorAll('.top, main, .turn, footer')),
      part='', name='', info={}, plate=false, views=[], view=0, color=0, v3=null, sp=null, run=0, slow=false, last=null, down=null, files={};

  function tint(l){return plate&&color&&l!=='Packed'?'url(#pm-'+COLORS[color][0]+')':'none'}
  function drop(){run++; if(v3)v3.stop(); if(sp)sp.stop(); v3=sp=null}
  function still(v){
    if(v.svg)return picZoom({svg:v.svg.cloneNode(true),w:1760,h:2560},name+' dimensions');     /* zoom.js */
    if(v.l==='Packed')return picZoom(v,name+' packed');
    var i=new Image(); i.width=v.w; i.height=v.h; i.alt=(name+' '+v.l).trim(); i.style.filter=tint(v.l); i.src=v.f||v.c; return i;
  }
  function note(t){var n=document.createElement('p'); n.textContent=t; return n}
  function stage(){
    drop(); var st=$('st'); st.dataset.v=(views[view]||{l:'3D'}).l;
    if(view<views.length){st.replaceChildren(still(views[view])); return}
    if(info.s){turn(); return}
    var old=Object.keys(files); if(!files[part]&&old.length>5)delete files[old[0]];          /* keep the last six models in memory */
    var me=run, d=info, n=note('Loading 3D'); st.replaceChildren(still(plain()),n);        /* the picture stays until the model is ready */
    import(new URL(CAT.v,document.baseURI).href).then(function(m){
      return (files[part]=files[part]||m.load(new URL(d.m,document.baseURI).href)).then(function(g){
        if(me!==run)return;
        st.replaceChildren(); build(m,g,d.a);
        if(!slow&&cost()>28){slow=true; v3.stop(); st.replaceChildren(); build(m,g,d.a)}       /* weak graphics: fewer pixels and passes */
        st.append(note('Drag to rotate'));
      });
    }).catch(function(){
      delete files[part]; if(me!==run)return;
      drop(); st.replaceChildren(still(plain()),note('3D is not available on this device or connection.'));
    });
  }
  function turn(){                                                                             /* a screw turns as rendered pictures */
    var me=run, st=$('st'), s=picSpin(new URL(info.s,document.baseURI).href,name+' 3D',function(){
      if(me===run)st.replaceChildren(s.el,note('Drag to rotate and tilt'));
    },function(){
      if(me!==run)return; drop(); st.replaceChildren(still(plain()),note('3D is not available on this connection.'));
    });
    sp=s; st.replaceChildren(still(plain()),note('Loading 3D'));
  }
  function turns(){return info.s?location.protocol!=='file:'&&!!window.ResizeObserver:CAN3D&&CAT.v&&info.m}
  function plain(){return views.filter(function(v){return !v.svg&&v.l!=='Packed'})[0]}
  function build(m,g,az){
    v3=m.mount($('st'),{pos:g.pos,nor:g.nor,idx:g.idx,nv:g.nv,az:az},{},slow?{ss:1,n:48,k:1}:{});
    var c=v3.r.domElement, me=run;
    v3.oc.enableZoom=false;
    c.setAttribute('role','img'); c.setAttribute('aria-label',name+' 3D');
    c.addEventListener('webglcontextlost',function(){if(me===run&&v3&&v3.r.domElement===c){view=0; press(); stage()}});
    if(plate&&color)v3.metal(COLORS[color][2]);
  }
  function cost(){                                                                             /* ms for one frame while turning; best frame, because the first ones include start-up */
    var gl=v3.r.getContext(), px=new Uint8Array(4), best=1e9;
    for(var k=0;k<12&&best>28&&!(k>2&&best>90);k++){var t=performance.now(); v3.fast(); gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px); best=Math.min(best,performance.now()-t)}
    return best;
  }
  function press(){[].forEach.call($('v').querySelectorAll('button'),function(b,i){b.setAttribute('aria-pressed',i===view)})}
  function tile(i,label,pic){
    var b=document.createElement('button'); b.type='button'; b.append(pic,label);
    b.onclick=function(){if(view!==i){view=i; press(); stage()}}; return b;
  }
  function tiles(){
    var t=views.map(function(v,i){var im=new Image(); im.alt=''; im.src=v.c; return tile(i,v.l,im)});
    if(turns()){
      var s=document.createElement('span'); s.innerHTML='<svg viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true"><path d="M20 5l13 7.5v15L20 35 7 27.5v-15zM7 12.5L20 20l13-7.5M20 20v15"/></svg>';
      t.push(tile(views.length,'3D',s.firstChild));
    }
    var soon=plate&&CAN3D&&CAT.v&&!info.m;
    $('v').replaceChildren.apply($('v'),t.length>1?t:[]); if(soon)$('v').append(note('3D view in preparation')); press();
  }
  function paint(i){
    var std=info.c, k=COLORS[i][0]; color=i;
    [].forEach.call($('sw').children,function(b,j){b.setAttribute('aria-checked',j===i); b.tabIndex=j===i?0:-1});
    $('n').textContent=COLORS[i][1];
    $('k').textContent=k===std?(i?'Standard anodized color for this part.':'Standard finish for this part, not anodized.'):!i?'':std?'Concept color. Not the standard color for this part.':'Concept color, for reference only.';
    [].forEach.call($('v').querySelectorAll('img'),function(im,j){im.style.filter=tint(views[j].l)});
    var im=$('st').querySelector('img'); if(im)im.style.filter=tint((views[view]||views[0]).l);
    if(v3)v3.metal(i?COLORS[i][2]:null);
  }
  function standard(){                                                                         /* names the real finish before a colour is chosen */
    var i=COLORS.findIndex(function(c){return c[0]===info.c});
    $('std').textContent=i<0?'':'Standard: '+COLORS[i][1]+(i?'':' (not anodized)');
    [].forEach.call($('sw').children,function(b,j){b.classList.toggle('std',j===i); b.setAttribute('aria-label',COLORS[j][1]+(j===i?', standard':''))});
  }
  function close(){
    if(!pm.classList.contains('open'))return;
    drop(); pm.classList.remove('open'); $('st').replaceChildren(); behind.forEach(function(e){e.inert=false});
    if(last&&last.focus){document.body.getBoundingClientRect(); last.focus()} last=null;
  }
  COLORS.forEach(function(c,i){
    var b=document.createElement('button'); b.type='button'; b.style.setProperty('--c',c[2]); b.title=c[1];
    b.setAttribute('role','radio'); b.setAttribute('aria-label',c[1]); b.onclick=function(){paint(i)}; $('sw').append(b);
  });
  $('sw').addEventListener('keydown',function(e){
    var s={ArrowRight:1,ArrowDown:1,ArrowLeft:-1,ArrowUp:-1}[e.key]; if(!s)return;
    e.preventDefault(); paint((color+s+COLORS.length)%COLORS.length); $('sw').children[color].focus();
  });
  $('x').onclick=close;
  pm.addEventListener('pointerdown',function(e){down=e.target});
  pm.addEventListener('click',function(e){if(e.target===pm&&down===pm)close(); down=null});    /* a drag that ends outside does not close */
  document.addEventListener('keydown',function(e){if(e.key==='Escape')close()});
  var rw=innerWidth, rh=innerHeight, rt=0;
  addEventListener('resize',function(){clearTimeout(rt); rt=setTimeout(function(){
    if(innerWidth===rw&&Math.abs(innerHeight-rh)<=120)return; rw=innerWidth; rh=innerHeight; if(v3)stage()},200)});

  /* sizes = [{p: part, n: name, go(view)}], at = the view to start with, when another size was chosen in the open window */
  window.openProduct=function(p,title,sub,vs,sizes,at){
    var on=pm.classList.contains('open'), i=at==='3D'?vs.length:vs.findIndex(function(v){return v.l===at});
    part=p; name=title; info=P[p]||{}; plate='c' in info; views=vs; color=0;
    view=i<0||at==='3D'&&!turns()?+(vs[0].l==='Closed'&&vs.length>1):i;                         /* a case or tray starts with the lid open */
    if(!on){last=document.activeElement; pm.classList.add('open'); behind.forEach(function(e){e.inert=true})}
    $('t').textContent=title; $('s').textContent=sub; $('c').hidden=!plate;
    $('z').replaceChildren.apply($('z'),sizes.map(function(s){
      var b=document.createElement('button'); b.type='button'; b.textContent=s.n; b.title=s.p; b.setAttribute('aria-pressed',s.p===p);
      b.onclick=function(){if(s.p!==part)s.go((views[view]||{l:'3D'}).l)}; return b;
    }));
    var w=window.plateSpot&&plateSpot(p); $('w').replaceChildren.apply($('w'),w?[w]:[]);           /* where it sits on the skull: position.js */
    tiles(); if(plate){standard(); paint(0)} stage();
    if(on)$('z').querySelector('[aria-pressed=true]').focus({preventScroll:true}); else{$('x').focus({focusVisible:false}); pm.firstElementChild.scrollTop=0}
  };
})();
