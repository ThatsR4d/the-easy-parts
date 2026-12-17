(() => {
  const get=id=>document.getElementById(id);
  const cats=['accepted','machine','claimed'], colors=['#73e1cd','#c1b3ff','#ffc277'];
  function render(){
    const n={all:3,checked:2,accepted:1}[get('status').value];
    const selected=mathData.find(x=>x.year==get('year').value);
    const sum=(row,suffix='')=>cats.slice(0,n).reduce((v,key)=>v+row[key+suffix],0);
    const max=Math.max(...mathData.map(row=>sum(row)));
    const factor=175/max;
    const bars=mathData.map((r,i)=>{
      let y=195;
      const bar=cats.slice(0,n).map((key,j)=>{
        const h=factor*r[key]; y-=h;
        return '<rect x="'+(i*8+14)+'" y="'+y+'" width="6" height="'+h+'" fill="'+colors[j]+'"/>';
      }).join('');
      return (r===selected?'<rect x="'+(12+i*8)+'" y="10" width="10" height="190" fill="#275265"/>':'')+bar;
    }).join('');
    get('plot').innerHTML='<svg role="img" aria-label="Annual counts from 1975 to 2026. Select a year below for details." viewBox="0 0 445 227" width="100%"><path d="M10 195h422M10 20h422" stroke="#436474"/>'+bars+'<g fill="#bfd0d8" font-family="monospace" font-size="14"><text x="12" y="16">'+max+'</text><text x="12" y="220">1975</text><text x="207" y="220">2000</text><text x="396" y="220">2026</text></g></svg>';
    get('yr').textContent=selected.year;
    get('which').textContent=selected.year+' · '+selected.ranked+' ranked problems';
    get('total').textContent=sum(selected);
    get('stats').innerHTML=cats.map((key,i)=>'<div class="statrow"><p><b style="color:'+colors[i]+'">'+(i<n?selected[key]:'out')+'</b>'+['Expert-accepted','Machine-checked','Claims'][i]+'</p><span class="rangebar"><i style="background:'+colors[i]+';width:'+(i<n?100*selected[key]/max:0)+'%"></i></span></div>').join('');
    get('involved').textContent=sum(selected,'_ai')+' of '+sum(selected)+' selected results are marked as involving AI. The vertical scale follows the highest annual count under your filter.';
  }
  get('year').oninput=get('status').onchange=render;
  get('earlier').onclick=()=>{get('year').value=mathData.slice(0,-1).reduce((a,b)=>b.accepted>a.accepted?b:a).year;render();};
  get('latest').onclick=()=>{get('year').value=2026;render();};
  render();
})();
