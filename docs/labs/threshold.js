(() => {
  const get=id=>document.getElementById(id);
  function update() {
    const k=Number(get('cut').value);
    get('bar').textContent=k+'%';
    let rows='',plots='';
    migrationData.forEach((a,i)=>{
      const n=a.filter(x=>x>=k).length;
      const name=['GPT-6.3 Astra','Claude Sonnet 5.5'][i];
      const color=i?'#ffc277':'#73e1cd';
      const avg=a.reduce((s,x)=>s+x,0)/a.length;
      rows+='<div class="statrow"><p><b>'+n+' / '+a.length+'</b>'+name+'</p><span class="rangebar"><i style="background:'+color+';width:'+100*n/a.length+'%"></i></span><p class="caption">Mean pass rate '+avg.toFixed(1)+'%</p></div>';
      plots+='<p style="margin:.9rem 0 .5rem">'+name+'</p><div aria-hidden="true" style="display:grid;grid-template-columns:repeat(20,1fr);gap:3px">'+a.map(x=>'<span style="aspect-ratio:1;background:'+(x>=k?color:'#354756')+'"></span>').join('')+'</div>';
    });
    get('counts').innerHTML=rows;get('chips').innerHTML=plots;
    document.querySelectorAll('.runline button').forEach(b=>b.setAttribute('aria-pressed',parseInt(b.textContent)===k));
  }
  get('cut').oninput=update;
  document.querySelectorAll('.runline button').forEach(b=>b.onclick=()=>{get('cut').value=parseInt(b.textContent);update();});
  update();
})();
