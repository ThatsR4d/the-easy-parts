(() => {
  const get=id=>document.getElementById(id);
  const {books,runs}=intentData;
  function draw(){
    const goal=get('purpose').value, style=get('format').value;
    const counts=(g,s)=>runs.filter(r=>r.goal===g&&r.style===s).map(r=>r.answer).join(' / ');
    const titles=new Set();
    get('books').innerHTML=books.map(([id,title])=>{
      const skipped=goal==='reading'&&titles.has(title);
      titles.add(title);
      return '<div class="line" style="padding:12px 0"><small class="'+(skipped?'gold':'mint')+'">'+id+' · '+(skipped?'Already counted':'Counted')+'</small><p lang="fr">'+title+'</p></div>';
    }).join('');
    get('answer').textContent=counts(goal,style);
    get('why').textContent=goal==='reading'?'One title appears twice. A reader only needs one copy.':goal==='audit'?'Both copies need to be checked. A duplicate title can still be a different edition.':'The model counted every record both times. The brief never said which unit mattered.';
    get('rows').innerHTML=['plain','role','labels'].map((s,i)=>'<tr><th scope="row">'+['Plain','Role','RTF'][i]+'</th>'+['reading','audit','none'].map(g=>'<td style="'+(s===style&&g===goal?'color:#071820;background:#ffc277;text-align:center;font-weight:700':'text-align:center')+'">'+counts(g,s)+'</td>').join('')+'</tr>').join('');
  }
  get('purpose').onchange=get('format').onchange=draw;draw();
})();
