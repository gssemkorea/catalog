/* Osteo-Fit CMF catalog — a screw that turns as rendered pictures: three heights of 36 pictures each.
   picSpin(url, alt, ready, failed) returns {el, stop}. ready() runs when the first picture is drawn.
   File: number of pictures (2 bytes), then row, column and size of each (1 + 1 + 4), then the WebP pictures, angled view first. */
window.picSpin=function(url,alt,ready,failed){
  var c=document.createElement('canvas'), g=c.getContext('2d'), N=36, EL=[0,30,60], pics={}, work=[], az=0, el=30, from=null, shown=null, stop=new AbortController();
  c.className='sp'; c.tabIndex=0; c.setAttribute('role','img'); c.setAttribute('aria-label',alt+', turns with the arrow keys');

  function row(){return EL.reduce(function(a,b,i){return Math.abs(b-el)<Math.abs(EL[a]-el)?i:a},0)}
  function pick(){                                                      /* the nearest picture that has arrived */
    var r=row(), k=((Math.round(az*N/360)%N)+N)%N, best=null, d=1e9;
    for(var i in pics){var p=pics[i], t=Math.abs(p.k-k), e=Math.abs(p.r-r)*N+Math.min(t,N-t); if(e<d){d=e; best=p}}
    return best;
  }
  function draw(force){
    var p=pick(); if(!p||p===shown&&!force)return;
    var s=getComputedStyle(c), w=c.clientWidth-parseFloat(s.paddingLeft)*2, h=c.clientHeight-parseFloat(s.paddingTop)*2, q=window.devicePixelRatio||1;
    if(!(w>0&&h>0))return;
    var W=Math.round(w*q), H=Math.round(h*q); if(c.width!==W||c.height!==H){c.width=W; c.height=H} else g.clearRect(0,0,W,H);
    var z=Math.min(W/p.im.width,H/p.im.height), x=p.im.width*z, y=p.im.height*z;
    g.imageSmoothingQuality='high'; g.drawImage(p.im,(W-x)/2,(H-y)/2,x,y); shown=p;
  }
  function add(r,k,bytes){
    var im=new Image(), u=URL.createObjectURL(new Blob([bytes],{type:'image/webp'})); im.src=u;
    return im.decode().then(function(){
      if(stop.signal.aborted)return; var first=!shown; pics[r+'_'+k]={r:r,k:k,im:im}; if(first&&ready){ready(); ready=null} draw();
    }).finally(function(){URL.revokeObjectURL(u)});
  }
  async function load(){
    var f=await fetch(url,{signal:stop.signal}); if(!f.ok)throw new Error(f.status);
    var rd=f.body.getReader(), buf=new Uint8Array(1<<20), n=0, at=0, list=null, i=0, v;
    for(;;){
      var x=await rd.read(); if(x.done)break;
      if(n+x.value.length>buf.length){var b=new Uint8Array(Math.max(buf.length*2,n+x.value.length)); b.set(buf.subarray(0,n)); buf=b}
      buf.set(x.value,n); n+=x.value.length; v=new DataView(buf.buffer);
      if(!list&&n>=2&&n>=2+6*v.getUint16(0,true)){
        list=[]; for(var j=0,m=v.getUint16(0,true);j<m;j++)list.push([buf[2+6*j],buf[3+6*j],v.getUint32(4+6*j,true)]); at=2+6*m;
      }
      while(list&&i<list.length&&n>=at+list[i][2]){work.push(add(list[i][0],list[i][1],buf.slice(at,at+list[i][2]))); at+=list[i++][2]}
    }
    if(!list||i<list.length)throw new Error('incomplete'); await Promise.all(work);
  }
  c.addEventListener('pointerdown',function(e){if(e.button)return; from=[e.clientX,e.clientY,az,el]; c.setPointerCapture(e.pointerId)});
  c.addEventListener('pointermove',function(e){
    if(!from)return; az=from[2]-(e.clientX-from[0])*.75; el=Math.max(0,Math.min(EL[2],from[3]+(e.clientY-from[1])*.4)); draw();
  });
  ['pointerup','pointercancel','lostpointercapture'].forEach(function(t){c.addEventListener(t,function(){if(from){from=null; el=EL[row()]}})});
  c.addEventListener('keydown',function(e){
    var m={ArrowLeft:[10,0],ArrowRight:[-10,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key]; if(!m)return;
    e.preventDefault(); az+=m[0]; el=EL[Math.max(0,Math.min(2,row()+m[1]))]; draw();
  });
  var ro=new ResizeObserver(function(){draw(true)}); ro.observe(c);
  load().catch(function(){                                             /* what has arrived is still shown: failed() only when there is no picture */
    return Promise.allSettled(work).then(function(){if(!stop.signal.aborted&&!shown&&failed)failed()});
  });
  return {el:c,stop:function(){stop.abort(); ro.disconnect(); pics={}}};
};
