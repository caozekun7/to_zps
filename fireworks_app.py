import streamlit as st
import html
from streamlit.components.v1 import html as components_html

st.set_page_config(page_title="烟花", layout="wide", initial_sidebar_state="collapsed")

# 使用固定默认参数（侧边栏已隐藏），如需调整可在此修改变量
colors_input = "#ff3b3b,#ffd93b,#3bffb5,#8c66ff"
density = 1               # 增大以产生更多粒子
speed = 1.2              # 粒子速度倍率
bg_color = "#000000"
canvas_height = 900
canvas_width = 1800
subtitle_text = "小黄给你看烟花，天天开心O" #zimu
subtitle_speed = 10.0     # 字幕滚动周期（秒）
autoplay = True
interval_ms = 700

# sanitize and prepare values
colors = [c.strip() for c in colors_input.split(",") if c.strip()]
if not colors:
    colors = ["#ff3b3b", "#ffd93b", "#3bffb5", "#8c66ff"]

# Escape subtitle for safe embedding
subtitle_safe = html.escape(subtitle_text).replace("\n", "  •  ")

# Build HTML with centered clear marquee and enhanced particle effects
html_content = f"""
<!doctype html>
<html>
<head>
<meta charset="utf-8" />
<style>
  html,body {{ margin:0; padding:0; overflow:hidden; background:{bg_color}; height:100%; }}
  #stage {{ display:block; width:100%; height:100%; background:{bg_color}; }}
  /* 中央虚化滚动字幕容器 */
  .subtitle {{
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%,-50%);
    width: 80%;
    height: 72px;
    display:flex;
    align-items:center;
    justify-content:flex-start;
    overflow:hidden;
    pointer-events:none;
    z-index: 6;
  }}
  .subtitle .inner {{
    display:inline-block;
    white-space:nowrap;
    will-change:transform;
    animation: marquee linear infinite;
    font-size:44px;
    color: rgba(255,255,255,0.98);
    text-shadow: 0 2px 10px rgba(0,0,0,0.8), 0 0 18px rgba(255,255,255,0.04);
    padding-left: 120%;
    font-weight:800;
    letter-spacing:1px;
  }}
  @keyframes marquee {{
    0% {{ transform: translateX(0); }}
    100% {{ transform: translateX(-100%); }}
  }}
  /* 底部提示（可选） */
  .hint {{
    position: absolute;
    bottom: 12px;
    left: 12px;
    color: rgba(255,255,255,0.7);
    font-size:14px;
    z-index:5;
    pointer-events:none;
  }}
  @media (max-width:600px) {{
    .subtitle .inner {{ font-size:20px; height:48px; }}
  }}
  body,html {{ height:100%; }}
</style>
</head>
<body>
<canvas id="stage" width="{canvas_width}" height="{canvas_height}"></canvas>

<div class="subtitle" aria-hidden="true">
  <div class="inner" id="marqueeText">{subtitle_safe} &nbsp; • &nbsp; {subtitle_safe}</div>
</div>
<div class="hint">提示：点击画布可触发烟花</div>

<script>
(() => {{
  const colors = {colors};
  const density = {density};
  const speedFactor = {speed};
  const autoplay = {str(autoplay).lower()};
  const interval = {interval_ms};
  const canvas = document.getElementById('stage');
  let ctx = canvas.getContext('2d');
  let ratio = window.devicePixelRatio || 1;

  // Keep logical size consistent; scale for DPR
  function fitCanvas() {{
    canvas.width = {canvas_width} * ratio;
    canvas.height = {canvas_height} * ratio;
    canvas.style.width = '{canvas_width}px';
    canvas.style.height = '{canvas_height}px';
    ctx = canvas.getContext('2d');
    ctx.scale(ratio, ratio);
  }}
  fitCanvas();

  let cw = {canvas_width}, ch = {canvas_height};
  let rockets = [];
  let particles = [];

  function rand(min, max) {{ return Math.random() * (max - min) + min; }}
  function randInt(min,max) {{ return Math.floor(rand(min,max+1)); }}

  class Rocket {{
    constructor(x=null) {{
      this.x = x !== null ? x : rand(60, cw-60);
      this.y = ch + rand(0, 60);
      this.vx = rand(-1.6, 1.6);
      this.vy = rand(-10.5, -13.5) * speedFactor;
      this.color = colors[Math.floor(Math.random() * colors.length)];
      this.exploded = false;
      this.tail = []; // for trailing effect
    }}
    update() {{
      this.tail.push({{x:this.x, y:this.y}});
      if (this.tail.length > 6) this.tail.shift();
      this.x += this.vx;
      this.y += this.vy;
      this.vy += 0.14 * speedFactor;
      if (this.vy >= 0 && !this.exploded) {{
        this.explode();
        this.exploded = true;
      }}
      // draw rocket head + trail
      ctx.beginPath();
      for (let i=this.tail.length-1;i>=0;i--) {{
        const t = this.tail[i];
        const alpha = (i+1)/this.tail.length * 0.9;
        ctx.fillStyle = this.color;
        ctx.globalAlpha = alpha;
        ctx.fillRect(t.x-1.5, t.y-1.5, 3, 3);
      }}
      ctx.globalAlpha = 1;
    }}
    explode() {{
      const count = Math.floor(60 * density);
      for (let i=0;i<count;i++) {{
        particles.push(new Particle(this.x, this.y, this.color));
      }}
      // 产生若干“火星”快速短寿命的小粒子
      for (let i=0;i<Math.floor(10 * density/4); i++) {{
        particles.push(new Spark(this.x, this.y, this.color));
      }}
    }}
  }}

  class Particle {{
    constructor(x, y, color) {{
      this.x = x;
      this.y = y;
      const angle = rand(0, Math.PI*2);
      const speed = rand(1.5 * speedFactor, 6.5 * speedFactor) * (0.6 + Math.random()*1.4);
      this.vx = Math.cos(angle) * speed;
      this.vy = Math.sin(angle) * speed;
      this.alpha = 0.9 + Math.random()*0.1;
      this.decay = rand(0.008, 0.018) * (1/speedFactor);
      this.color = color;
      this.size = rand(1.6, 3.8) * (0.8 + Math.random()*1.2);
      this.twinkle = Math.random() < 0.25;
    }}
    update() {{
      this.vx *= 0.995;
      this.vy *= 0.995;
      this.vy += 0.06 * speedFactor;
      this.x += this.vx;
      this.y += this.vy;
      this.alpha -= this.decay;

      // draw with glow
      ctx.beginPath();
      ctx.globalAlpha = Math.max(this.alpha, 0);
      ctx.shadowBlur = Math.max(this.size * 2, 6);
      ctx.shadowColor = this.color;
      ctx.fillStyle = this.color;
      ctx.arc(this.x, this.y, this.size, 0, Math.PI*2);
      ctx.fill();

      // occasional twinkle (flicker)
      if (this.twinkle && Math.random() < 0.06) {{
        ctx.beginPath();
        ctx.shadowBlur = 0;
        ctx.globalAlpha = Math.max(this.alpha, 0);
        ctx.fillStyle = 'rgba(255,255,255,0.9)';
        ctx.arc(this.x + rand(-1,1), this.y + rand(-1,1), Math.max(0.8, this.size*0.6), 0, Math.PI*2);
        ctx.fill();
      }}

      ctx.shadowBlur = 0;
      ctx.globalAlpha = 1;
    }}
  }}

// 小火星类：快速且短寿命，增加爆炸密度
  class Spark {{
    constructor(x,y,color) {{
      this.x = x; this.y = y;
      const angle = rand(0, Math.PI*2);
      const s = rand(2.5, 8) * speedFactor;
      this.vx = Math.cos(angle) * s;
      this.vy = Math.sin(angle) * s;
      this.alpha = 0.8 + Math.random()*0.2;
      this.decay = rand(0.02, 0.06);
      this.color = color;
      this.size = rand(0.8, 1.8);
    }}
    update() {{
      this.vx *= 0.98;
      this.vy *= 0.98;
      this.vy += 0.08 * speedFactor;
      this.x += this.vx;
      this.y += this.vy;
      this.alpha -= this.decay;
      ctx.beginPath();
      ctx.globalAlpha = Math.max(this.alpha, 0);
      ctx.shadowBlur = Math.max(this.size * 3, 4);
      ctx.shadowColor = this.color;
      ctx.fillStyle = this.color;
      ctx.arc(this.x, this.y, this.size, 0, Math.PI*2);
      ctx.fill();
      ctx.shadowBlur = 0;
      ctx.globalAlpha = 1;
    }}
  }}

  function loop() {{
    // slight fade for trails
    ctx.fillStyle = 'rgba(0,0,0,0.12)';
    ctx.fillRect(0,0,cw,ch);
    // update rockets
    for (let i = rockets.length-1; i>=0; i--) {{
      rockets[i].update();
      if (rockets[i].exploded) rockets.splice(i,1);
    }}
    // update particles
    for (let i = particles.length-1; i>=0; i--) {{
      particles[i].update();
      if (particles[i].alpha <= 0) particles.splice(i,1);
    }}
    requestAnimationFrame(loop);
  }}

  // auto spawn
  let autoTimer = null;
  function startAuto() {{
    if (autoTimer) clearInterval(autoTimer);
    if (autoplay) {{
      autoTimer = setInterval(() => {{
        rockets.push(new Rocket());
      }}, interval);
    }}
  }}
  startAuto();

  // click to spawn rocket aimed at click x
  canvas.addEventListener('click', (e) => {{
    const rect = canvas.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const r = new Rocket(x);
    r.vy = rand(-14, -9) * speedFactor;
    rockets.push(r);
  }});

  // warm start
  for (let i=0;i<4 * density;i++) rockets.push(new Rocket());

  loop();

  // marquee speed control
  const marquee = document.getElementById('marqueeText');
  if (marquee) {{
    marquee.style.animationDuration = {subtitle_speed} + 's';
  }}

  // handle resize (keeps logical size constants but rescales for DPR)
  window.addEventListener('resize', () => {{
    ratio = window.devicePixelRatio || 1;
    fitCanvas();
    cw = {canvas_width}; ch = {canvas_height};
  }});
}})();
</script>
</body>
</html>
"""

# Render HTML component — 让画布与字幕居中显示
components_html(html_content, height=canvas_height + 30, scrolling=False)

st.caption("已隐藏侧边栏，仅显示烟花与居中虚化字幕。")