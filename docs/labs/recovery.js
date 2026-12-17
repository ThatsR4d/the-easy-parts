(() => {
  const get=id=>document.getElementById(id);
  const decide=(state,age,ttl,limit)=>state==='pending'||(state==='retry'&&age!==null&&limit!==null&&age+limit<ttl);
  // Advance a stored receipt one second at a time. Probe each wait without
  // changing the next history. Unknown bounds include a witness past expiry.
  function test(state,age,ttl,limit,visit) {
    let total=0,dup=0;
    const back=age??41,last=limit??41;
    for(let prior=state==='pending'?-1:back;prior>=-1;prior--){
      let remaining=(state==='uncertain'||prior<0)?0:ttl;
      for(let t=0;t<prior&&remaining;t++)remaining--;
      for(let wait=0;wait<=last;wait++){
        const bad=prior!==-1 && remaining===0;
        total++;if(bad)dup++;
        if(visit)visit(prior,wait,bad);
        if(remaining)remaining--;
      }
    }
    return {total,dup};
  }
  function run(){
    const first=+get('first').value,age=125-first,delay=+get('delay').value;
    get('firstVal').textContent=first+' s';get('delayVal').textContent=delay+' s';
    get('startTime').textContent='85';
    get('clock').innerHTML='<path stroke="#637c8b" d="M0 34H300 M200 0V71"/><rect x="'+(first-85)*5+'" width="150" y="7" height="18" rx="3" fill="#73e1cd"/><rect x="200" width="'+Math.max(2,delay*5)+'" y="43" height="18" rx="3" fill="#ffc277"/>';
    const grid=get('grid');
    grid.style.gridTemplateColumns='repeat('+(age+2)+',1fr)';
    let cells='',witness;
    const {total,dup}=test('retry',age,30,delay,(prior,wait,bad)=>{
      cells+='<span style="grid-column:'+(prior<0?age+2:age-prior+1)+';grid-row:'+(wait+1)+';height:clamp(5px,1.4vw,12px);background:'+(bad?'#ff9589':'#51998f')+'"></span>';
      if(bad&&!witness)witness=[125-prior,125+wait];
    });
    grid.innerHTML=cells;
    const send=decide('retry',age,30,delay);
    get('verdict').textContent=send?'Send once':'Hold for reconciliation';
    get('verdict').style.color=send?'var(--sea)':'var(--warn)';
    get('tally').textContent=dup+' of '+total+' histories allow a duplicate.';
    get('witness').textContent=witness?'One example. Accepted at '+witness[0]+', forgotten at '+(witness[0]+30)+', retried at '+witness[1]+'.':'Latest arrival is '+(125+delay)+'. The earliest protection can expire is '+(first+30)+'.';
  }
  get('first').oninput=get('delay').oninput=run;
  for(const name of ['safe','edge','reset'])get(name).onclick=()=>{get('first').value=100;get('delay').value=name==='edge'?5:4;run();};
  get('audit').onclick=async()=>{
    get('audit').disabled=true;
    let n=0,w=0,errors=0;
    for(const state of ['pending','retry','uncertain']){
      for(let a=0;a<=41;a++){
        if(a%8===0){
          get('checked').textContent='Checking '+state+' jobs…';
          await new Promise(done=>setTimeout(done,0));
        }
        for(let ttl=1;ttl<=40;ttl++)for(let d=0;d<=21;d++){
          const args=[state,a===41?null:a,ttl,d===21?null:d];
          const {total,dup}=test(...args);
          n++;w+=total;
          if(decide(...args)!==(dup===0))errors++;
        }
      }
    }
    get('checked').textContent=n.toLocaleString('en-US')+' inputs · '+w.toLocaleString('en-US')+' histories · '+errors+' disagreements';
    get('audit').disabled=false;
  };
  run();
})();
