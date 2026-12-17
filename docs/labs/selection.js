(() => {
  const get = id => document.getElementById(id);
  const groups = Object.values(selectionData);
  const fmt = n => String(Math.round(n*10)/10);
  const keys=['fast','slow','short','long','random','perfect'];
  function evaluate(k) {
    const totals={fast:0,slow:0,short:0,long:0,random:0,perfect:0,stop:0};
    for(const trials of groups) {
      const sums={...Object.fromEntries(Object.keys(totals).map(x=>[x,0]))};
      let n=0;
      function draw(order) {
        if (order.length<k) {
          for(const t of trials) if(!order.includes(t)) draw([...order,t]);
          return;
        }
        n++;
        // Every ordering is equally likely. Break duration/token ties by trial ID.
        const by=(field)=>[...order].sort((a,b)=>a[field]-b[field]||trials.indexOf(a)-trials.indexOf(b));
        const time=by(1),out=by(2), first=order.findIndex(t=>t[0]);
        sums.fast+=time[0][0]; sums.slow+=time[k-1][0];
        sums.short+=out[0][0]; sums.long+=out[k-1][0];
        sums.random+=order[0][0]; sums.perfect+=+(first>=0);
        sums.stop+=first<0?k:first+1;
      }
      draw([]);
      for(const key of Object.keys(sums)) totals[key]+=sums[key]/n;
    }
    return totals;
  }
  const rows=Array.from({length:5},(_,i)=>evaluate(i+1));
  const tally=[0,0,0];
  for(const t of groups) {
    const passes=t.reduce((v,r)=>v+r[0],0);
    const which=passes===5?0:passes===0?2:1;
    tally[which]++;
    const x=document.createElement('span');
    x.style.cssText='aspect-ratio:1;border-radius:2px;background:'+['var(--sea)','var(--sun)','#506376'][which];
    x.title=passes+' of 5 passed';
    get('tiles').append(x);
  }
  get('spread').innerHTML='<span class="mint">'+tally[0]+' tasks always passed.</span> '+tally[2]+' never did. <span class="gold">Only '+tally[1]+' had mixed results.</span> Those are the only ones where your choice can change the grade.';
  function draw() {
    const k=+get('budget').value, rule=get('policy').value;
    const r=rows[k-1];
    get('k').textContent=k;
    get('grade').textContent=fmt(r[rule]);
    get('spend').textContent='passes on '+k*groups.length+' attempts';
    get('gap').textContent=rule==='perfect'?'This assumes the answer key is free and always right.':'Perfect selection could gain '+fmt(r.perfect-r[rule])+' more passes from the same batch.';
    get('bars').innerHTML=Array.from(get('policy').options).map(({text,value})=>
      '<div class="statrow"><p><b>'+fmt(r[value])+'</b>'+text+'</p><span class="rangebar"><i style="width:'+100*r[value]/groups.length+'%;background:'+(value===rule?'var(--sun)':'var(--sea)')+'"></i></span></div>').join('');
    const gain=k===1?'Start with one try per task.':'Even with perfect selection, going from '+(k-1)+' to '+k+' attempts buys '+fmt(r.perfect-rows[k-2].perfect)+' additional passes for 66 extra runs.';
    get('next').textContent=gain+' With an instant, infallible checker you could stop at the first success within this budget. That would take '+fmt(r.stop)+' attempts on average across the whole set.';
  }
  get('budget').oninput=get('policy').onchange=draw;
  draw();
})();
