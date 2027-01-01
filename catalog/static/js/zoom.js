/* Osteo-Fit CMF catalog — zoom inside one picture: wheel, pinch, double click, buttons, keys.
   picZoom(view, alt) returns the element. view = {c: small file, f: large file, w, h} or {svg: drawing, w, h}. */
window.picZoom=function(v,alt){
  var box=document.createElement('div'), im=v.svg||new Image(), tip=document.createElement('p'), bar=document.createElement('div'),
      s=1, x=0, y=0, at={};
  box.className='zm'; box.tabIndex=0; box.setAttribute('role','group'); box.setAttribute('aria-label',alt+', zoom');
  if(!v.svg){
    im.alt=alt; im.width=v.w; im.height=v.h; im.draggable=false; im.decoding='async';
    if(v.f&&v.c&&v.f!==v.c){im.style.backgroundImage='url("'+v.c+'")'; im.onload=function(){im.style.backgroundImage=''}}   /* the small file fills in while the large one loads */
    im.src=v.f||v.c;
  }
  tip.textContent=matchMedia('(pointer:coarse)').matches?'Pinch to zoom, drag to move':'Scroll to zoom, drag to move';
  bar.className='zm-b';
  [['−','Zoom out',function(){by(1/1.6)}],['+','Zoom in',function(){by(1.6)}],['Reset','Reset zoom',function(){to(1,0,0)}]].forEach(function(b){
    var e=document.createElement('button'); e.type='button'; e.textContent=b[0]; e.setAttribute('aria-label',b[1]); e.onclick=b[2]; bar.append(e);
  });
  box.append(im,tip,bar);

  function max(){                                                      /* a little past one picture pixel per screen pixel */
    var c=getComputedStyle(im), w=box.clientWidth-(parseFloat(c.paddingLeft)||0)*2, h=box.clientHeight-(parseFloat(c.paddingTop)||0)*2;   /* no style yet before it is on the page */
    return Math.max(3,1.4*v.w/Math.max(1,Math.min(w,h*v.w/v.h))/(window.devicePixelRatio||1));
  }
  function to(k,nx,ny){
    var W=box.clientWidth, H=box.clientHeight;
    s=Math.min(max(),Math.max(1,k)); x=Math.min(0,Math.max(W*(1-s),nx)); y=Math.min(0,Math.max(H*(1-s),ny));
    im.style.transform=s>1?'translate('+x+'px,'+y+'px) scale('+s+')':''; box.classList.toggle('in',s>1);
    bar.children[0].disabled=bar.children[2].disabled=s<=1; bar.children[1].disabled=s>=max()-.001;
  }
  function on(k,px,py){k=Math.min(max(),Math.max(1,k)); to(k,px-(px-x)*k/s,py-(py-y)*k/s)}           /* the point under the pointer stays put */
  function by(f){on(s*f,box.clientWidth/2,box.clientHeight/2)}
  function pos(e){var r=box.getBoundingClientRect(); return [e.clientX-r.left,e.clientY-r.top]}
  function pts(){return Object.keys(at).map(function(k){return at[k]})}

  box.addEventListener('wheel',function(e){
    e.preventDefault(); var p=pos(e); on(s*Math.exp(-Math.max(-240,Math.min(240,e.deltaY*(e.deltaMode?32:1)))*.0022),p[0],p[1]);
  },{passive:false});
  box.addEventListener('dblclick',function(e){if(bar.contains(e.target))return; var p=pos(e); s>1?to(1,0,0):on(4,p[0],p[1])});
  box.addEventListener('pointerdown',function(e){
    if(bar.contains(e.target)||e.button)return; at[e.pointerId]=pos(e); box.setPointerCapture(e.pointerId);
  });
  box.addEventListener('pointermove',function(e){
    var a=at[e.pointerId]; if(!a)return; var n=pos(e), two=pts();
    if(two.length===2){
      var o=two[0]===a?two[1]:two[0], d0=Math.hypot(a[0]-o[0],a[1]-o[1]), d1=Math.hypot(n[0]-o[0],n[1]-o[1]), mx=(n[0]+o[0])/2, my=(n[1]+o[1])/2;
      at[e.pointerId]=n; if(d0>4)on(s*d1/d0,mx,my); to(s,x+(n[0]-a[0])/2,y+(n[1]-a[1])/2);
    }else{at[e.pointerId]=n; to(s,x+n[0]-a[0],y+n[1]-a[1])}
  });
  ['pointerup','pointercancel','lostpointercapture'].forEach(function(t){box.addEventListener(t,function(e){delete at[e.pointerId]})});
  box.addEventListener('keydown',function(e){
    if(e.target!==box)return; var k=e.key, d=60, m={ArrowLeft:[d,0],ArrowRight:[-d,0],ArrowUp:[0,d],ArrowDown:[0,-d]}[k];
    if(k==='+'||k==='=')by(1.6); else if(k==='-')by(1/1.6); else if(k==='0')to(1,0,0); else if(m&&s>1)to(s,x+m[0],y+m[1]); else return;
    e.preventDefault(); e.stopPropagation();
  });
  to(1,0,0); return box;
};
