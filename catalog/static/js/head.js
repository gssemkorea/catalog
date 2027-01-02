/* Osteo-Fit CMF catalog — top bar: opens the product menu and the settings, and names the section being read.
   Loaded after chapters.js, which fills the groups of the menu and handles the links. */
(function(){
  var root=document.documentElement, body=document.body, top=document.querySelector('.top'), $=function(i){return document.getElementById(i)},
      menu=$('menu'), view=$('view'), mb=$('menu-b'), mm=$('menu-m'), vb=$('view-b'), q=$('q'), now=$('here'), lines=[].slice.call(menu.querySelectorAll('.hl')), links=lines.concat([].slice.call(top.querySelectorAll('.hd-a'))),
      parts=[].slice.call(document.querySelectorAll('.family,#sets,#packaging')), wait=0;

  /* the pictures are those of the shortcuts on the first screen, fetched when the menu opens */
  lines.forEach(function(a){
    var im=document.querySelector('.pidx a[href="'+a.getAttribute('href')+'"] img').cloneNode(); im.removeAttribute('data-part'); im.className=''; im.loading='lazy'; a.prepend(im);
  });

  function shut(){
    menu.hidden=view.hidden=true; top.classList.remove('open'); [mb,mm,vb].forEach(function(b){b.setAttribute('aria-expanded',false)});
  }
  function flip(p,b){
    var on=p.hidden; shut(); if(!on)return;
    p.hidden=false; b.setAttribute('aria-expanded',true); top.classList.toggle('open',p===menu);
  }
  mb.onclick=function(){flip(menu,mb)}; mm.onclick=function(){flip(menu,mm)}; vb.onclick=function(){flip(view,vb)};
  $('find-b').onclick=function(){shut(); top.classList.add('seek'); q.focus({preventScroll:true})};
  q.addEventListener('focus',shut);
  q.addEventListener('blur',function(){if(!q.value)top.classList.remove('seek')});
  document.addEventListener('click',function(e){if(!top.contains(e.target)||e.target.closest('a'))shut()});
  document.addEventListener('focusin',function(e){if(!top.contains(e.target))shut()});
  document.addEventListener('keydown',function(e){
    if(e.key!=='Escape')return; var b=[mb,mm,vb].filter(function(x){return x.getAttribute('aria-expanded')==='true'})[0];
    if(b){shut(); b.focus()}
  });

  function here(){
    wait=0; var y=top.getBoundingClientRect().bottom+120, x=innerWidth/2, at=null, find=body.classList.contains('q');
    parts.forEach(function(s){var r=s.getBoundingClientRect(); if(r.top<=y&&r.bottom>y&&r.left<x&&r.right>x)at=s});
    if(find)at=null; else if(!q.value&&document.activeElement!==q)top.classList.remove('seek');
    now.textContent=at?at.dataset.t||at.id.charAt(0).toUpperCase()+at.id.slice(1):'';
    now.classList.toggle('in',!!at&&!at.dataset.t);                  /* wide screens mark that link instead */
    links.forEach(function(a){a.setAttribute('aria-current',!!at&&a.hash==='#'+at.id)});
    var o=$('overview'); top.classList.toggle('first',!find&&(root.classList.contains('pg')?Math.abs(o.getBoundingClientRect().left)<x&&o.scrollTop<40:scrollY<40));
  }
  function soon(){if(!wait)wait=setTimeout(here,80)}
  addEventListener('scroll',soon,{passive:true,capture:true}); addEventListener('resize',soon); q.addEventListener('input',soon);
  here();
})();
