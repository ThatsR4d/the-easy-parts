(async () => {
  const el = id => document.getElementById(id);
  const input = el('payload'), level = el('level'), flip = el('flip');
  const names = ['JS reference','Rust A','Rust B','Rust C'];
  const cards = names.map(name => {
    const f = document.createElement('figure');
    f.innerHTML = '<canvas role="img" aria-label="'+name+' QR grid"></canvas><figcaption>'+name+'<span></span></figcaption>';
    el('codes').append(f);
    return f;
  });
  const notify = msg => {el('match').textContent = msg;};
  let wasm;
  try {
    const raw = Uint8Array.from(atob(portsWasm), c => c.charCodeAt(0));
    wasm = (await WebAssembly.instantiate(raw)).instance.exports;
  } catch {
    notify('This browser could not load WebAssembly.');
    el('scan').textContent='Open this page in an up-to-date browser or use the source linked below.';
    return;
  }
  function render() {
    const bytes = new TextEncoder().encode(input.value);
    el('bytes').textContent=bytes.length+' bytes';
    if (!bytes.length) {
      el('codes').hidden = true;
      notify('Enter some text to run the comparison.');
      el('scan').textContent=el('readback').textContent='';
      return;
    }
    el('codes').hidden = false;
    const Q=qrcodegen.QrCode;
    const qr=Q.encodeBinary(Array.from(bytes), [Q.Ecc.LOW,Q.Ecc.MEDIUM,Q.Ecc.QUARTILE,Q.Ecc.HIGH][level.selectedIndex]);
    const n=qr.size;
    const ref=Uint8Array.from({length:n*n},(_,i)=>+qr.getModule(i%n,Math.floor(i/n)));
    let matches=0, scans=0;
    cards.forEach((f,i) => {
      let grid=ref;
      if (i>0) {
        new Uint8Array(wasm.memory.buffer,wasm.input(),bytes.length).set(bytes);
        const len=wasm.encode(i-1,bytes.length,level.selectedIndex);
        grid = new Uint8Array(wasm.memory.buffer,wasm.output(),len).slice();
        if (i===3 && flip.getAttribute('aria-pressed')==='true') grid[len-1]^=1;
      }
      const size=Math.sqrt(grid.length), factor=Math.max(4,Math.ceil(300/(size+8)));
      const c=f.querySelector('canvas'),ctx=c.getContext('2d',{willReadFrequently:true});
      c.width=c.height=(size+8)*factor;
      ctx.fillStyle='white';ctx.fillRect(0,0,c.width,c.height);ctx.fillStyle='#08111c';
      let diff=0;
      grid.forEach((bit,j)=>{
        if (bit!==ref[j]) diff++;
        if (bit) ctx.fillRect((4+j%size)*factor,(4+Math.floor(j/size))*factor,factor,factor);
      });
      const match=grid.length===ref.length && diff===0;
      if(i && match) matches++;
      f.classList.toggle('bad',!match);
      f.querySelector('span').textContent=i?(size!==n?'Size differs':diff+' different'):(n+' × '+n);
      const read=jsQR(ctx.getImageData(0,0,c.width,c.height).data,c.width,c.height,{inversionAttempts:'dontInvert'});
      if (read && read.binaryData.length===bytes.length && bytes.every((b,j)=>read.binaryData[j]===b)) scans++;
      if (i===3) el('readback').textContent=read?new TextDecoder().decode(new Uint8Array(read.binaryData)):'No decode';
    });
    notify(matches+' of 3 ports match exactly');
    el('scan').textContent=scans+' of 4 grids decode to the original bytes. Compared '+(n*n).toLocaleString()+' squares per port.';
  }
  let timer;
  input.addEventListener('input',()=>{clearTimeout(timer);timer=setTimeout(render,130);});
  level.onchange=render;
  flip.onclick=()=>{flip.setAttribute('aria-pressed',flip.getAttribute('aria-pressed')!=='true');render();};
  el('reset').onclick=()=>{input.value=input.defaultValue;level.selectedIndex=1;flip.setAttribute('aria-pressed','false');render();};
  render();
})();
