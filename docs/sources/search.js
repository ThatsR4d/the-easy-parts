(() => {
  const byId=id=>document.getElementById(id);
  const search=byId('search'), kind=byId('kind'), topic=byId('topic');
  const params=new URLSearchParams(location.search);
  const normalize=s=>s.normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
  const records=library.map(([category,subject,title,url,discussion])=>({
    category,subject,title,url,discussion,domain:new URL(url).hostname.replace(/^www\./,''),
    key:normalize([category,subject,title,url].join(' '))
  }));
  for(const [menu,slot,all] of [[kind,'category','All sources'],[topic,'subject','All topics']]){
    menu.add(new Option(all,''));
    const labels=Array.from(new Set(records.map(s=>s[slot])));
    if(menu===topic)labels.sort();
    for(const k of labels)menu.add(new Option(k,k));
    if(labels.includes(params.get(menu.id)))menu.value=params.get(menu.id);
  }
  search.value=params.get('q')||'';
  let filtered=[],cursor=0;
  function append(user=false) {
    const start=cursor;
    for(const entry of filtered.slice(start,start+24)){
      const item=document.createElement('article');
      item.className='source';
      item.innerHTML='<div><small></small><span class="domain"></span></div><div><a class="headline"></a></div>';
      item.querySelector('small').textContent=entry.category;
      item.querySelector('.domain').textContent=entry.domain;
      const title=item.querySelector('.headline');
      title.href=entry.url;
      title.textContent=entry.title+' ↗';
      if(entry.discussion){
        const a=document.createElement('a');
        a.className='origin';a.href=entry.discussion;a.textContent='Read the note →';title.after(a);
      }
      byId('items').append(item);
      if(user&&cursor===start)title.focus({preventScroll:true});
      cursor++;
    }
    byId('matches').textContent=filtered.length?'Showing '+cursor+' of '+filtered.length:'No matches. Try fewer words.';
    byId('more').hidden=cursor>=filtered.length;
    if(user)byId('items').children[start]?.scrollIntoView({block:'start'});
  }
  function refresh(){
    cursor=0;
    const words=normalize(search.value).trim().split(/\s+/);
    filtered=records.filter(r=>(!kind.value||kind.value===r.category)&&(!topic.value||topic.value===r.subject)&&words.every(w=>r.key.includes(w)));
    byId('items').replaceChildren();
    append();
    if(location.protocol!=='file:'){
      const q=new URLSearchParams();
      for(const [name,value] of [['kind',kind.value],['topic',topic.value],['q',search.value.trim()]]) if(value)q.set(name,value);
      try{history.replaceState(null,'',location.pathname+(q.size?'?'+q:''));}catch{}
    }
  }
  byId('clear').onclick=()=>{search.value=kind.value=topic.value='';refresh();search.focus();};
  search.oninput=kind.onchange=topic.onchange=refresh;
  byId('more').onclick=()=>append(true);
  refresh();
})();
