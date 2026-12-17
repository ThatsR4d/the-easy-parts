(() => {
  const data=activityData,get=id=>document.getElementById(id), fmt=x=>x.toLocaleString('en-US');
  function update(){
    const view=get('view').value;
    const group=data[view];
    const rows=[];
    if(view==='talks'){
      get('note').textContent='November 11–12, 2026. Count a session once when a term appears in its captions. A word match says little about the depth of a discussion. Open a term to see the sessions.';
      for(const key of Object.keys(group[0]).slice(2)){
        const hits=group.filter(x=>Number(x[key]));
        rows.push([key,hits.length,null,hits.map(h=>[h.talk,h.talk.split('/').pop().replaceAll('-',' ')])]);
      }
      rows.sort((a,b)=>b[1]-a[1]);
    } else {
      const releases=view==='releases';
      get('note').textContent=releases?'October 17 to November 13 and November 14 to December 11, 2026 UTC. Excludes drafts and prereleases. Tagging habits vary. Open a project to inspect its releases.':'October 15 to November 11 and November 12 to December 9, 2026. A download can be an automated install. Open a package to inspect the original daily counts.';
      for(const key of releases?data.repos:new Set(group.map(x=>x.package))){
        const hits=group.filter(x=>(x.repo||x.package)===key);
        let a=0,b=0;
        for (const row of hits){
          const add=releases?1:Number(row.downloads);
          if((row.day||row.published_utc.slice(0,10))<(releases?'2026-11-14':'2026-11-12')) a+=add;
          else b+=add;
        }
        const links=releases?hits.map(x=>[x.url,x.tag+' · '+x.published_utc.slice(0,10)]):[['https://api.npmjs.org/downloads/range/2026-10-15:2026-12-09/'+key,'View the registry data']];
        if(!links.length)links.push(['https://github.com/'+key+'/releases','See release history']);
        rows.push([key,a,b,links]);
      }
    }
    function bar(value,den,color){
      return '<span style="display:block;margin-top:4px" class="rangebar"><i style="background:'+color+';width:'+100*value/den+'%"></i></span>';
    }
    get('data').replaceChildren();
    for(const [name,a,b,links] of rows){
      const row=document.createElement('details'), cap=document.createElement('summary');
      row.className='readmore';row.style.marginTop='1rem';
      const den=b===null?group.length:Math.max(a,b,1);
      const count=b===null?fmt(a)+' / '+den:fmt(a)+' → '+fmt(b);
      cap.innerHTML='<span style="overflow-wrap:anywhere">'+name+'</span> <b style="display:inline-block;font-variant-numeric:tabular-nums">'+count+'</b>'+bar(a,den,'#73e1cd')+(b===null?'':bar(b,den,'#ffc277'));
      row.append(cap);
      for(const [href,title] of links){
        const link=document.createElement('a');
        link.style.cssText='display:block;padding:.55em 0';link.href=href;link.textContent=title+' ↗';row.append(link);
      }
      get('data').append(row);
    }
  }
  get('view').onchange=update;update();
})();
