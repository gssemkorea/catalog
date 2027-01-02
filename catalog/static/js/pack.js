/* Osteo-Fit CMF catalog — packaging: choose a kind of pack to see it closer, then a product to open it packed.
   The products of a kind are in data-parts of its button; catalog.js opens them. Layout: css/pack.css. */
(function(){
  var pk=document.getElementById('packaging'), l=pk.querySelector('.pk-l'), one=pk.querySelector('.pk-one'), t=pk.querySelector('.pk-t'), list=pk.querySelector('.pk-p'),
      kinds=[].slice.call(pk.querySelectorAll('.pk-g button')), S=window.CAT.s;
  function of(k){return kinds.filter(function(b){return b.dataset.k===k})[0]}
  function show(b){                                                    /* no b: all kinds in one line */
    kinds.forEach(function(x){x.setAttribute('aria-pressed',x===b)}); l.classList.toggle('near',!!b); if(!b)return;
    var small=b.querySelector('img').src, big=S['pk_'+b.dataset.k].f, name=b.querySelector('b').textContent;
    if(matchMedia('(max-width:699px)').matches)big='';
    one.src=big||small; one.alt=name; one.classList.toggle('small',!big);              /* the single file has the small picture only */
    t.firstElementChild.textContent=name; t.lastElementChild.textContent=b.dataset.line;
    list.replaceChildren.apply(list,b.dataset.parts.split(' ').map(function(p){
      var a=document.createElement('button'); a.type='button'; a.textContent=a.dataset.r=p; a.dataset.at='Packed'; return a;
    }));
  }
  function pick(b){
    show(b&&b.getAttribute('aria-pressed')==='true'?null:b);
    if(l.getBoundingClientRect().top<0)l.scrollIntoView();
  }
  kinds.forEach(function(b){b.onclick=function(){pick(b)}});
  [].forEach.call(pk.querySelectorAll('.pk-hot'),function(h){
    var b=of(h.dataset.k); h.onclick=function(){pick(b); b.focus({preventScroll:true})};
    h.onpointerenter=function(){b.classList.add('hi')}; h.onpointerleave=function(){b.classList.remove('hi')};
  });
  pk.querySelector('.pk-back').onclick=function(){var b=pk.querySelector('.pk-g [aria-pressed=true]'); show(null); if(b)b.focus({preventScroll:true})};
})();
