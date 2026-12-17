// Synthetic shift-and-stack control. The star atlas is separate from the data.
(() => {
  const byId = id => document.getElementById(id);
  const speed = byId("speed");
  const align = byId("align");
  const sourceSpeed = 2;
  const count = 31, middle = 15;
  const side = 295, center = 147;
  const rand = seed => () => {
    seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
    return seed / 4294967296;
  };
  const random = rand(202612);
  const frames = Array.from({length: count}, (_, t) => {
    const image = new Float32Array(side * side);
    const column = center + sourceSpeed * (t - middle);
    for (let i = 0; i < image.length; ++i) {
      const x = i % side - column;
      const y = Math.floor(i / side) - center;
      const noise = Math.sqrt(-2 * Math.log(1 - random())) * Math.cos(2 * Math.PI * random());
      image[i] = noise + 1.85 * Math.exp(-(x*x + y*y) / 4);
    }
    return image;
  });

  function stack(canvas, drift, single = false) {
    const ctx = canvas.getContext("2d");
    const n = canvas.width, height = canvas.height;
    const rgba = ctx.createImageData(n,height);
    const left = center - Math.floor(n / 2);
    const top = center - Math.floor(height / 2);
    const shifts = frames.map((_,t) => Math.round(drift * (t - middle)));
    for (let i = 0; i < n*height; ++i) {
      const at = (top + Math.floor(i / n)) * side + left + i % n;
      let sum = 0;
      if (single) {
        sum = frames[middle][at];
      } else {
        for (let j = 0; j < count; ++j) sum += frames[j][at + shifts[j]];
        sum /= Math.sqrt(count);
      }
      // Keep one background standard deviation at the same display level.
      const grain = Math.max(-1.1, sum);
      const bright = Math.max(0, sum - 2.9);
      rgba.data[i*4]     = 11 + 7*grain + 61*bright;
      rgba.data[i*4 + 1] = 30 + 13*grain + 25*bright;
      rgba.data[i*4 + 2] = 44 + 16*grain + 10*bright;
      rgba.data[i*4 + 3] = 255;
    }
    ctx.putImageData(rgba,0,0);
  }
  function update() {
    const drift = Number(speed.value);
    const matched = drift === sourceSpeed;
    const shown = (drift > 0 ? "+" : "") + drift.toFixed(1);
    speed.setAttribute("aria-valuetext", shown + " pixels per frame");
    speed.style.setProperty("--fill", ((drift+3)/6)*100 + "%");
    byId("value").value = shown;
    byId("result").value = matched ? "Aligned" : Math.abs(drift-sourceSpeed) < .4 ? "Near match" : "Dispersed";
    align.textContent = matched ? "Try zero drift" : "Align frames";
    stack(byId("plate"),drift);
  }
  speed.addEventListener("input",update);
  align.addEventListener("click", () => {
    speed.value = Number(speed.value) === sourceSpeed ? 0 : sourceSpeed;
    update();
  });
  byId("method").addEventListener("click", () => {
    byId("sky-details").showModal();
    stack(byId("single"),0,true);
    stack(byId("still"),0);
    stack(byId("stacked"),sourceSpeed);
  });
  update();

  // Decorative atlas, rendered once per viewport size. No image or network input.
  function atlas(canvas) {
    const rng = rand(43210);
    const ctx = canvas.getContext("2d");
    const w = canvas.width = Math.round(Math.min(canvas.clientWidth * 1.4, 2000));
    const h = canvas.height = Math.round(Math.min(canvas.clientHeight * 1.4, 1300));
    if (!w || !h) return;
    const haze = document.createElement("canvas");
    const cols = haze.width = Math.ceil(w / 2);
    const rows = haze.height = Math.ceil(h / 2);
    const buffer = haze.getContext("2d");
    const data = buffer.createImageData(cols, rows);
    const lattice = Float32Array.from({length:65536},rng);
    const ease = x => x*x*(3-2*x);
    function noise(x,y) {
      const i = Math.floor(x), j = Math.floor(y);
      const u = ease(x - i), v = ease(y - j);
      const k = (i + j*257) & 65535;
      return (1-v)*((1-u)*lattice[k]+u*lattice[(k+1)&65535]) +
        v*((1-u)*lattice[(k+257)&65535]+u*lattice[(k+258)&65535]);
    }
    for (let j=0; j<rows; ++j) {
      for (let i=0; i<cols; ++i) {
        const x=i/cols, y=j/rows;
        const X=x*7, Y=y*5;
        const d = noise(X,Y) - .5;
        const t = (y + .64*x - .75 + .23*d);
        const cloud = .52*noise(X+d,Y+1) + .27*noise(3*X,3*Y) +
          .14*noise(8*X,8*Y) + .07*noise(19*X,19*Y);
        const a = Math.exp(-18*t*t) * cloud**2.5 * 115 + rng()*3;
        const p = 4*(j*cols+i);
        data.data[p] = 8 + .48*a;
        data.data[p+1] = 15 + 1.2*a;
        data.data[p+2] = 23 + 1.65*a;
        data.data[p+3] = 255;
      }
    }
    buffer.putImageData(data,0,0);
    ctx.drawImage(haze,0,0,w,h);
    const colors = ["#b1d1ff","#f2fbfe","#ffce8a","#8ee3e1","#dce6fd"];
    ctx.globalCompositeOperation = "lighter";
    for (let i=0; i<w*h/180; ++i) {
      const x=rng()*w, y=rng()*h;
      const size=.26 + rng()**10 * 1.12;
      const band=(y/h + .64*x/w - .75);
      if (Math.abs(band)>.18 && rng()<.52) continue;
      ctx.globalAlpha=.15 + rng()*.65;
      ctx.fillStyle=colors[Math.floor(rng()*colors.length)];
      ctx.beginPath(); ctx.arc(x,y,size,0,2*Math.PI); ctx.fill();
    }
    function glint(x,y,r,c) {
      const g = ctx.createRadialGradient(x,y,0,x,y,r*8);
      g.addColorStop(0,"#ffffff");
      g.addColorStop(.105,c);
      g.addColorStop(.23,c+"60");
      g.addColorStop(.5,c+"14");
      g.addColorStop(1,c+"00");
      ctx.fillStyle = g;
      ctx.fillRect(x-8*r,y-8*r,16*r,16*r);
      if (r < 2.6) return;
      ctx.save();
      ctx.translate(x,y);
      ctx.rotate(.17);
      ctx.fillStyle = c+"a5";
      for (let j=0; j<4; ++j) {
        ctx.rotate(Math.PI/2);
        ctx.beginPath(); ctx.moveTo(-.8,0); ctx.lineTo(0,7*r); ctx.lineTo(.8,0); ctx.fill();
      }
      ctx.restore();
    }
    ctx.globalAlpha=1;
    for (let i=0; i<w*h/20000; ++i) glint(rng()*w,rng()*h,.9+rng()**3*2.1,colors[i%5]);
    glint(.36*w,.31*h,4.4,"#a4dfff");
    glint(.89*w,.39*h,4.8,"#ffd59b");
    glint(.85*w,.12*h,3.4,"#a4dfff");
    glint(.43*w,.56*h,3.3,"#bad4ff");
  }
  const stars = byId("stars");
  let resize;
  new ResizeObserver(() => {
    clearTimeout(resize);
    resize = setTimeout(() => atlas(stars),100);
  }).observe(stars);
})();
