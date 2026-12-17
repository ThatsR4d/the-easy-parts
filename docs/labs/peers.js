(() => {
  const get=id=>document.getElementById(id);
  const fmt=n=>n.toLocaleString('en-US');
  const tests=[];
  for(const [id,name] of [['A','Astra 6.3'],['F','Fable 5.2'],['O','Opus 5.5']]){
    peersData.tests[id].forEach((row,i)=>{
      get('tiny').append(new Option(name+' · case '+(i+1),tests.length));
      tests.push(row);
    });
  }
  function small(mode){
    const test=tests[get('tiny').selectedIndex];
    const {n,prior,edges}=test.case;
    const plans=[];
    function search(plan){
      if(plan.length===n){
        const changed=plan.map((s,i)=>+(s!==i));
        const total=changed.reduce((a,v)=>a+v,0);
        const repeats=changed.reduce((a,v,i)=>a+v*Number(prior[i]),0);
        plans.push({plan,total,repeats,score:mode==='T'?total*(n+1)+repeats:repeats*(n+1)+total});
        return;
      }
      for(const [i,j] of edges) if(i===plan.length&&!plan.includes(j)) search([...plan,j]);
    }
    search([]);
    plans.sort((a,b)=>a.score-b.score);
    const top=plans[0];
    get('optima').textContent=!top?'No feasible assignment. At least one person cannot get a distinct eligible slot.':
      plans.length+' feasible plans · '+plans.filter(x=>x.score===top.score).length+' optimal. One optimum moves '+top.total+' with '+top.repeats+' repeat'+(top.repeats===1?'':'s')+'.';
    get('arrangement').innerHTML='<table><thead><tr><th>Person</th><th>Eligible slots</th><th>Before</th><th>After</th></tr></thead><tbody>'+Array.from(prior,(p,i)=>{
      const j=top?.plan[i];
      return '<tr><td>'+String.fromCharCode(65+i)+(p==='1'?' *':'')+'</td><td>'+edges.filter(e=>e[0]===i).map(e=>e[1]+1).sort().join(', ')+'</td><td>'+(i+1)+'</td><td class="'+(j===i?'mint':'gold')+'">'+(top?j+1:'–')+'</td></tr>';
    }).join('')+'</tbody></table><p class="caption">* Previously moved. Amber marks a changed slot.</p>';
  }
  function render(){
    const pct=parseInt(get('cohort').value),mode=get('priority').value;
    const row=peersData.large.find(d=>d.mode===mode&&d.pct===pct);
    const delta=row.different_members[get('pair').value], [total,repeats]=row.solutions.A.counts;
    const common=total-delta/2, width=(delta/2)/(total+delta/2)*340;
    get('disagree').textContent=fmt(delta);
    get('counts').textContent='Both plans move '+fmt(total)+' people, including '+repeats+' repeat moves. '+fmt(delta)+' people move in only one plan.';
    get('overlap').innerHTML='<rect x="0" width="'+width+'" y="18" height="26" fill="#ffc277"/><rect x="'+width+'" width="'+(340-width*2)+'" y="18" height="26" fill="#73e1cd"/><rect x="'+(340-width)+'" width="'+width+'" y="18" height="26" fill="#c1b3ff"/>';
    get('sets').innerHTML='<span class="gold">'+fmt(delta/2)+' first only</span> · <span class="mint">'+fmt(common)+' both</span> · <span style="color:var(--lilac)">'+fmt(delta/2)+' second only</span>';
    small(mode);
  }
  document.querySelectorAll('select').forEach(el=>el.onchange=render);
  render();
})();
