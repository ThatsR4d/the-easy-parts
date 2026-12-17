(() => {
  const get=id=>document.getElementById(id);
  const text=x=>(+x.toFixed(2))+' h';
  function render(){
    const [i,r,w,s,p]=Array.from('irwsp',id=>{
      const n=+get(id).value;
      get(id+'v').textContent=n+({s:'×',p:'%'}[id]||' h');
      get(id).setAttribute('aria-valuetext',get(id+'v').textContent);
      return n;
    });
    const total=i+r+w,quick=i/s,wait=w*(1-p/100);
    const rows=[['Original',i,w],['Faster build',quick,w],['Less waiting',i,wait],['Both changes',quick,wait]];
    get('rows').innerHTML=rows.map(([label,code,delay])=>'<div class="statrow"><p><b>'+text(code+r+delay)+'</b>'+label+'</p><span class="rangebar" style="display:flex">'+[code,r,delay].map((x,k)=>'<i style="width:'+100*x/total+'%;background:'+['var(--sea)','var(--sun)','var(--lilac)'][k]+'"></i>').join('')+'</span></div>').join('');
    get('saved').textContent=text(i-quick+w-wait);
    get('difference').textContent='Faster implementation saves '+text(i-quick)+'. Removing '+p+'% of the waiting saves '+text(w-wait)+'. Review still takes '+text(r)+'.';
  }
  document.querySelectorAll('input').forEach(e=>e.oninput=render);render();
})();
