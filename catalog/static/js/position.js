/* Osteo-Fit CMF catalog — plates in position: a quiet skull as a map, the plates that sit on it around it.
   window.CAT.m = side -> {bone, silver, anod: picture, plates: [{p: product, b: box, c: point on the plate}]}, in parts of the picture.
   Silver and anodized plates are rendered from the same camera as the skull, so one picture lies exactly over the other. */
(function(){
  var CAT=window.CAT||{}, M=CAT.m||{}, R=CAT.r||{}, P=CAT.p||{}, ring=document.getElementById('ring'); if(!ring||!M.R)return;
  var sk=ring.querySelector('.sk'), bone=sk.querySelector('.bone'), pl=sk.querySelector('.pl'), list=ring.querySelector('.list'), svg=ring.querySelector('svg'), ctl=document.getElementById('ps-c'),
      side='R', tone='anod', width=0, height=0, now='', tm=0, kept=bone.src, narrow=matchMedia('(max-width:980px)'),
      calm=matchMedia('(prefers-reduced-motion:reduce)').matches, fresh=!calm;

  function el(tag,cls){var e=document.createElement(tag); if(cls)e.className=cls; return e}
  function at(s,p){return M[s].plates.filter(function(q){return q.p===p})}
  function products(s){var seen={}; return M[s].plates.filter(function(q){return !seen[q.p]&&(seen[q.p]=1)})}
  function cut(b){                                                     /* keeps only the plate in box b */
    return 'inset('+[b[1],1-b[2],1-b[3],b[0]].map(function(x){return (Math.max(0,x-.006)*100).toFixed(2)+'%'}).join(' ')+')';
  }
  function light(p){                                                   /* this product and its places; '' = all of them */
    if(p===now)return; now=p;
    ring.classList.toggle('on',!!p);
    [].forEach.call(ring.querySelectorAll('.pt,g'),function(e){e.classList.toggle('hot',!!p&&e.dataset.r===p)});
    sk.querySelector('.hits').replaceChildren.apply(sk.querySelector('.hits'),p?at(side,p).map(function(q){
      var i=el('img','hit'); i.alt=''; i.src=pl.src; i.style.clipPath=cut(q.b); return i;
    }):[]);
  }
  function card(q,left){
    var b=el('button','pt '+(left?'l':'r')), v=R[q.p][0], i=new Image(), t=el('span'), n=el('b'), s=el('i'),
        name=(window.partText?partText(q.p):'').replace(/ (Left|Right)$/,''), m=name.match(/^(Micro|Mid|Mini|Maxi) (?:Plate )?(.+)$/);
    b.type='button'; b.dataset.r=q.p; i.alt=''; i.loading='lazy'; i.src=v.c; i.dataset.c=(P[q.p]||{}).c||'';
    n.textContent=m?m[2]:name; s.textContent=(m?m[1]+' ':'')+q.p; t.append(n,s); b.append(i,t);
    b.onmouseenter=b.onfocus=function(){light(q.p)};
    b.onmouseleave=b.onblur=function(){if(!narrow.matches)light('')};
    return b;
  }
  function draw(){
    width=ring.clientWidth; height=ring.clientHeight; if(!width)return;                          /* hidden while searching */
    now=null; light('');
    var ps=products(side).sort(function(a,b){return a.c[0]-b.c[0]}), half=Math[side==='R'?'ceil':'floor'](ps.length/2), down=function(a,b){return a.c[1]-b.c[1]},
        cols=[ps.slice(0,half).sort(down),ps.slice(half).sort(down)], order=narrow.matches?ps.slice().sort(down):cols[0].concat(cols[1]);
    list.replaceChildren.apply(list,order.map(function(q){return card(q,cols[0].indexOf(q)>=0)})); svg.replaceChildren();
    if(narrow.matches){ring.classList.remove('pre'); near(); return}
    var H=height, w=sk.offsetWidth, h=sk.offsetHeight, x0=(width-w)/2, y0=(H-h)/2, first=list.firstChild, pw=first.offsetWidth, ph=first.offsetHeight, lines='';
    cols.forEach(function(g,right){
      var step=Math.min(94,(H-ph)/(g.length-1)), top=(H-step*(g.length-1)-ph)/2;
      g.forEach(function(q,i){
        var y=top+i*step, k=(y+ph/2-H/2)/(H/2), bow=Math.max(0,(1-Math.sqrt(1-k*k*.92))*(width/2-w/2-pw)*.9), x=right?width-pw-bow:bow,    /* the columns bend around the skull */
            ax=right?x-8:x+pw+8, ay=y+ph/2, e=list.querySelector('[data-r="'+q.p+'"]');
        e.style.left=x+'px'; e.style.top=y+'px';
        e.style.setProperty('--dx',x0+q.c[0]*w-x-pw/2+'px'); e.style.setProperty('--dy',y0+q.c[1]*h-ay+'px');
        lines+='<g data-r="'+q.p+'">'+at(side,q.p).map(function(s){
          var px=x0+s.c[0]*w, py=y0+s.c[1]*h, mx=right?Math.max(px+10,ax-46):Math.min(px-10,ax+46);
          return '<path pathLength="1" d="M'+px.toFixed(1)+' '+py.toFixed(1)+'L'+mx.toFixed(1)+' '+ay.toFixed(1)+'H'+ax.toFixed(1)+'"/>';
        }).join('')+'</g>';
      });
    });
    svg.innerHTML=lines;
  }
  function near(){                                                     /* phones: the product in the middle of the strip */
    var m=list.getBoundingClientRect(), best=null, d=1e9; m=m.left+m.width/2;
    [].forEach.call(list.children,function(e){var r=e.getBoundingClientRect(), x=Math.abs(r.left+r.width/2-m); if(x<d){d=x; best=e}});
    if(best)light(best.dataset.r);
  }
  function under(e){                                                   /* the product under the pointer, the smallest box first */
    var r=sk.getBoundingClientRect(), x=(e.clientX-r.left)/r.width, y=(e.clientY-r.top)/r.height, a=function(q){return (q.b[2]-q.b[0])*(q.b[3]-q.b[1])};
    var q=M[side].plates.filter(function(q){return x>q.b[0]-.01&&x<q.b[2]+.01&&y>q.b[1]-.01&&y<q.b[3]+.01}).sort(function(a1,b1){return a(a1)-a(b1)})[0]; return q?q.p:'';
  }
  sk.onpointermove=function(e){if(e.pointerType!=='touch'){var p=under(e); light(p); sk.style.cursor=p?'pointer':''}};
  sk.onpointerleave=function(e){if(e.pointerType!=='touch'&&!narrow.matches)light('')};
  sk.onclick=function(e){var p=under(e), b=p&&list.querySelector('[data-r="'+p+'"]'); if(b){b.focus({preventScroll:true}); b.click()}};
  list.addEventListener('scroll',function(){if(narrow.matches){clearTimeout(tm); tm=setTimeout(near,80)}},{passive:true});

  function show(){                                                     /* another side or surface */
    var m=M[side]; if(m.bone.f)bone.src=m.bone.f; if(m[tone].f)pl.src=m[tone].f;
    ring.classList.toggle('anod',tone==='anod');
    [].forEach.call(ctl.querySelectorAll('button'),function(b){b.setAttribute('aria-pressed',(b.dataset.side||b.dataset.tone)===(b.dataset.side?side:tone))});
    draw();
  }
  if(M.L){                                                             /* the single file has one picture only */
    ctl.hidden=false;
    ctl.onclick=function(e){var b=e.target.closest('button'); if(!b)return; if(b.dataset.side)side=b.dataset.side; else tone=b.dataset.tone; show()};
  }
  if(fresh&&!narrow.matches)ring.classList.add('pre');                 /* the plates leave their places once, when the section comes into view */
  new IntersectionObserver(function(es,o){if(es.some(function(x){return x.isIntersecting})){o.disconnect(); setTimeout(function(){ring.classList.remove('pre')},150)}},{threshold:.35}).observe(ring);
  new ResizeObserver(function(){if(ring.clientWidth!==width||!narrow.matches&&ring.clientHeight!==height)draw()}).observe(ring);

  /* the product window: the same skull, small, with a dot at every place of this plate */
  window.plateSpot=function(p){
    var s=at('R',p).length?'R':M.L&&at('L',p).length?'L':''; if(!s)return null;
    var box=el('div','spot'), map=el('div','sk'), i=new Image(), t=el('p'), n=at(s,p).length;
    i.className='bone'; i.alt=''; i.src=M[s].bone.f||kept; map.style.aspectRatio=M[s].bone.w+'/'+M[s].bone.h; map.append(i);
    at(s,p).forEach(function(q){var d=el('s'); d.style.left=q.c[0]*100+'%'; d.style.top=q.c[1]*100+'%'; map.append(d)});
    t.textContent='Example position'+(n>1?'s':'')+'. Illustration, not surgical guidance.'; box.append(map,t); return box;
  };
})();
