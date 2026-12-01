<!--
  Song Map. Every dot is a song; songs with similar Spotify audio numbers and the same broad
  style sit close together. Colours = 8 style families (Okabe-Ito colour-blind-safe palette).
  Search or click a song: its 6 closest songs fan out around it on smooth curves.
-->
<script>
  import { onMount } from "svelte";
  import * as d3 from "d3";
  import { songGraph as G } from "../data.js";

  // Okabe-Ito based. Acoustic & roots was #4C9BE8 (almost the same blue as Rock & indie); now a violet
  // checked against Rock & indie in normal vision and protan/deutan/tritan simulations.
  // Colour is never the only cue: see the legend highlight, the tooltip and the ring labels.
  const COLORS = ["#CC79A7", "#56B4E9", "#D55E00", "#E69F00", "#F0E442", "#009E73", "#9155EB", "#BBBBBB"];
  const WORDS = {
    energy: ["energetic", "calm"], valence: ["happy", "moody"], danceability: ["danceable", "floaty"],
    acousticness: ["acoustic", "produced"], speechiness: ["wordy", "melodic"],
    instrumentalness: ["instrumental", "vocal"], tempo: ["fast", "slow"], loudness: ["loud", "soft"],
    liveness: ["live-feel", "studio-clean"],
  };
  const PAD = 28;
  const hay = G.songs.map((s) => (s[0] + " " + s[1]).toLowerCase());

  let canvas;
  let zoomer;
  let cw = $state(900);
  const W = $derived(Math.max(320, cw || 900));
  const H = $derived(Math.round(Math.min(600, W * 0.66)));
  const dpr = typeof window !== "undefined" ? window.devicePixelRatio || 1 : 1;

  let transform = $state(d3.zoomIdentity);
  let selected = $state(null);
  let hovered = $state(null);
  let query = $state("");
  let mode = $state("same");
  // Legend highlight: hover/focus previews a family, click locks it. Hover wins over the lock while it lasts.
  let legendHover = $state(null);
  let legendLock = $state(null);
  const active = $derived(legendHover ?? legendLock); // "same" = same style family, "other" = other families only

  const pts = $derived(
    G.songs.map((s, i) => ({
      i, f: s[6],
      x: PAD + s[4] * (W - 2 * PAD),
      y: PAD + s[5] * (H - 2 * PAD),
      r: 1.6 + (s[3] / 100) * 1.8,
    }))
  );
  const tree = $derived(d3.quadtree(pts, (d) => d.x, (d) => d.y));
  const familyTrees = $derived(G.families.map((_, f) => d3.quadtree(pts.filter((p) => p.f === f), (d) => d.x, (d) => d.y)));
  const nbrs = $derived(selected == null ? [] : (mode === "same" ? G.nbrs_same : G.nbrs_other)[selected].slice(0, 6));

  const R = $derived(Math.min(150, H * 0.3)); // radius of the even ring (Same style)

  // Same style: neighbours evenly around the song (clean ring).
  // Other styles: neighbours at their REAL places on the map, nudged a few px apart if they overlap.
  const ring = $derived.by(() => {
    if (selected == null) return [];
    const [cx, cy] = transform.apply([pts[selected].x, pts[selected].y]);
    if (mode === "same") {
      return nbrs.map((j, k) => {
        const a = ((-60 + k * 60) * Math.PI) / 180;
        return { j, a, cx, cy, x: cx + R * Math.cos(a), y: cy + R * Math.sin(a) };
      });
    }
    const nodes = nbrs.map((j, k) => {
      const [x, y] = transform.apply([pts[j].x, pts[j].y]);
      return { j, cx, cy, x, y, k };
    });
    const MIN = 22; // px between two neighbour dots
    for (let it = 0; it < 40; it++) {
      let moved = false;
      for (let a = 0; a < nodes.length; a++) {
        // keep clear of the selected song
        const p = nodes[a];
        let dx = p.x - cx, dy = p.y - cy, d = Math.hypot(dx, dy);
        if (d < 30) {
          if (d < 0.01) { dx = Math.cos(a); dy = Math.sin(a); d = 1; }
          p.x = cx + (dx / d) * 30; p.y = cy + (dy / d) * 30; moved = true;
        }
        for (let b = a + 1; b < nodes.length; b++) {
          const q = nodes[b];
          dx = q.x - p.x; dy = q.y - p.y; d = Math.hypot(dx, dy);
          if (d >= MIN) continue;
          if (d < 0.01) { dx = Math.cos(b * 2.1); dy = Math.sin(b * 2.1); d = 1; }
          const push = (MIN - d) / 2;
          p.x -= (dx / d) * push; p.y -= (dy / d) * push;
          q.x += (dx / d) * push; q.y += (dy / d) * push;
          moved = true;
        }
      }
      if (!moved) break;
    }
    for (const n of nodes) n.a = Math.atan2(n.y - cy, n.x - cx);
    return nodes;
  });

  const matches = $derived.by(() => {
    const q = query.trim().toLowerCase();
    if (q.length < 2) return [];
    const out = [];
    for (let i = 0; i < hay.length && out.length < 6; i++) if (hay[i].includes(q)) out.push(i);
    return out;
  });

  // Two traits both songs share at the extremes, e.g. "energetic & happy"
  function why(i, j) {
    const a = G.songs[i][7], b = G.songs[j][7];
    const shared = G.features
      .map((f, k) => ({ f, side: a[k] > 0.5, s: (a[k] - 0.5) * (b[k] - 0.5) > 0 ? Math.min(Math.abs(a[k] - 0.5), Math.abs(b[k] - 0.5)) : -1 }))
      .filter((d) => d.s > 0.15)
      .sort((x, y) => y.s - x.s)
      .slice(0, 2)
      .map((d) => WORDS[d.f][d.side ? 0 : 1]);
    return shared.length ? "both " + shared.join(" & ") : "a similar overall mix";
  }

  function select(i) {
    selected = i;
    hovered = null;
    query = "";
    fit(i);
  }

  // zoom so the selected song and its 6 neighbours all fit, with room for their labels
  function fit(i) {
    if (mode === "same") {
      const p = pts[i];
      const k = Math.max(transform.k, 1.8);
      const t = d3.zoomIdentity.translate(W / 2 - p.x * k, H / 2 - p.y * k).scale(k);
      d3.select(canvas).transition().duration(800).call(zoomer.transform, t);
      return;
    }
    const list = (mode === "same" ? G.nbrs_same : G.nbrs_other)[i].slice(0, 6);
    const xs = [i, ...list].map((j) => pts[j].x), ys = [i, ...list].map((j) => pts[j].y);
    const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
    const k = Math.max(1, Math.min(8, (W * 0.55) / Math.max(x1 - x0, 30), (H * 0.6) / Math.max(y1 - y0, 30)));
    const mx = (x0 + x1) / 2, my = (y0 + y1) / 2;
    const t = d3.zoomIdentity.translate(W / 2 - mx * k, H / 2 - my * k).scale(k);
    d3.select(canvas).transition().duration(800).call(zoomer.transform, t);
  }

  function setMode(m) {
    mode = m;
    if (selected != null) fit(selected);
  }

  function reset() {
    selected = null;
    hovered = null;
    d3.select(canvas).transition().duration(700).call(zoomer.transform, d3.zoomIdentity);
  }

  const short = (s, n = 24) => (s.length > n ? s.slice(0, n - 1) + "…" : s);

  function text(ctx, str, x, y, font, color = "#fff", align = "center") {
    ctx.font = font;
    ctx.textAlign = align;
    ctx.lineJoin = "round";
    ctx.lineWidth = 4;
    ctx.strokeStyle = "rgba(11,11,11,0.9)";
    ctx.strokeText(str, x, y);
    ctx.fillStyle = color;
    ctx.fillText(str, x, y);
  }

  function pill(ctx, str, x, y, color) {
    ctx.font = "600 12px system-ui, sans-serif";
    const w = ctx.measureText(str).width + 18, h = 22;
    ctx.fillStyle = "rgba(15,15,15,0.85)";
    ctx.strokeStyle = color;
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.roundRect(x - w / 2, y - h / 2, w, h, 11);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = "#fff";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(str, x, y + 0.5);
    ctx.textBaseline = "alphabetic";
    return { x: x - w / 2, y: y - h / 2, w, h };
  }

  function draw() {
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    const t = transform, k = t.k, focus = selected != null;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, W, H);

    // 1. all songs as small round dots. With a legend highlight, the highlighted family is drawn
    //    last (on top), full opacity and slightly larger; everything else fades to 0.1.
    //    While a song is selected the map is already dimmed, so the highlight only lifts its family to 0.5.
    const base = p => p.r * Math.min(1.6, Math.sqrt(k));
    for (const pass of [0, 1]) {
      for (const p of pts) {
        const on = active != null && p.f === active;
        if ((pass === 1) !== on) continue;
        const [x, y] = t.apply([p.x, p.y]);
        if (x < -5 || y < -5 || x > W + 5 || y > H + 5) continue;
        let alpha, r = base(p);
        if (focus) alpha = on ? 0.5 : 0.1;
        else if (active != null) { alpha = on ? 1 : 0.1; if (on) r += 1; }
        else alpha = 0.7;
        if (!focus && hovered === p.i) { alpha = 1; r = p.r + 2.5; }
        ctx.globalAlpha = alpha;
        ctx.fillStyle = COLORS[p.f];
        ctx.beginPath();
        ctx.arc(x, y, r, 0, 2 * Math.PI);
        ctx.fill();
      }
    }
    ctx.globalAlpha = 1;

    // 2. style-family labels, skipping any that would overlap another
    if (!focus) {
      const placed = [];
      for (const l of G.labels) {
        const [x, y] = t.apply([PAD + l.x * (W - 2 * PAD), PAD + l.y * (H - 2 * PAD)]);
        if (x < 40 || x > W - 40 || y < 15 || y > H - 15) continue;
        ctx.font = "600 12px system-ui, sans-serif";
        const w = ctx.measureText(G.families[l.family]).width + 18;
        const box = { x: x - w / 2, y: y - 11, w, h: 22 };
        if (placed.some((b) => box.x < b.x + b.w + 6 && box.x + box.w + 6 > b.x && box.y < b.y + b.h + 4 && box.y + box.h + 4 > b.y)) continue;
        ctx.globalAlpha = active == null || active === l.family ? 1 : 0.25;
        placed.push(pill(ctx, G.families[l.family], x, y, COLORS[l.family]));
        ctx.globalAlpha = 1;
      }
    }

    // 3. the selected song and its neighbours, joined by smooth curves
    if (focus) {
      const c = ring[0] ? { x: ring[0].cx, y: ring[0].cy } : null;
      if (!c) return;
      const byAngle = [...ring].sort((p, q) => p.a - q.a);
      for (const n of ring) {
        const d = Math.hypot(n.x - c.x, n.y - c.y);
        const mx = (c.x + n.x) / 2, my = (c.y + n.y) / 2;
        // curves heading the same way get different bends so they don't stack on top of each other
        let bend = mode === "same" ? 0.22 * R : 0.18 * d;
        if (mode === "other") {
          const idx = byAngle.indexOf(n), prev = byAngle[idx - 1];
          if (prev && Math.abs(prev.a - n.a) < 0.35) bend *= -1.2;
        }
        const qx = mx + bend * Math.cos(n.a + Math.PI / 2), qy = my + bend * Math.sin(n.a + Math.PI / 2);
        ctx.strokeStyle = COLORS[G.songs[n.j][6]];
        ctx.globalAlpha = hovered == null || hovered === n.j ? 0.9 : 0.3;
        ctx.lineWidth = hovered === n.j ? 3 : 2;
        ctx.lineCap = "round";
        ctx.beginPath();
        ctx.moveTo(c.x, c.y);
        ctx.quadraticCurveTo(qx, qy, n.x, n.y);
        ctx.stroke();
      }
      ctx.globalAlpha = 1;

      const s0 = G.songs[selected];
      const centre = [short(s0[0], 30), short(s0[1].split(",")[0], 30), G.families[s0[6]]];
      const line2 = (s) => short(s[1].split(",")[0], 20) + " · " + G.families[s[6]];

      let labels;
      if (mode === "same") {
        // even ring: label each song on its outer side (as before)
        labels = ring.map((n) => {
          const cos = Math.cos(n.a), sin = Math.sin(n.a);
          const align = cos > 0.3 ? "left" : cos < -0.3 ? "right" : "center";
          return { x: n.x + cos * 16, y: n.y + sin * 16 + 4, align, l1: short(G.songs[n.j][0]), l2: line2(G.songs[n.j]) };
        });
      } else {
        // real places: search around each dot (near first, then further out) for a free spot;
        // labels placed away from their dot get a thin leader line
        const placed = [];
        const hits = (b) => placed.some((o) => b.x < o.x + o.w + 3 && b.x + b.w + 3 > o.x && b.y < o.y + o.h + 2 && b.y + b.h + 2 > o.y);
        const inside = (b) => b.x >= 4 && b.y >= 4 && b.x + b.w <= W - 4 && b.y + b.h <= H - 4;
        const dot = (x, y, r) => ({ x: x - r, y: y - r, w: 2 * r, h: 2 * r });
        ctx.font = "700 15px system-ui, sans-serif";
        const cw0 = Math.max(ctx.measureText(centre[0]).width, 90);
        placed.push(dot(c.x, c.y, 14), { x: c.x - cw0 / 2, y: c.y + 18, w: cw0, h: 52 });
        for (const n of ring) placed.push(dot(n.x, n.y, 10));

        labels = ring.map((n) => {
          const s = G.songs[n.j];
          const l1 = short(s[0]), l2 = line2(s);
          ctx.font = "600 13px system-ui, sans-serif";
          const w1 = ctx.measureText(l1).width;
          ctx.font = "12px system-ui, sans-serif";
          const w = Math.max(w1, ctx.measureText(l2).width), h = 32;
          let best = null;
          search: for (const r of [12, 24, 40, 58, 80, 105]) {
            for (let k = 0; k < 8; k++) {
              const t = n.a + (k % 2 ? 1 : -1) * Math.ceil(k / 2) * (Math.PI / 4); // outward first, then fan out
              const ax = n.x + Math.cos(t) * r, ay = n.y + Math.sin(t) * r;
              const ct = Math.cos(t), st = Math.sin(t);
              const b = {
                x: ct > 0.3 ? ax : ct < -0.3 ? ax - w : ax - w / 2,
                y: st > 0.3 ? ay : st < -0.3 ? ay - h : ay - h / 2,
                w, h, ax, ay, r,
              };
              if (inside(b) && !hits(b)) { best = b; break search; }
            }
          }
          best ??= { x: n.x + 12, y: n.y - h / 2, w, h, ax: n.x + 12, ay: n.y, r: 12 };
          placed.push(best);
          return { box: best, n, l1, l2 };
        });
        // leader lines for labels that had to move away from their dot
        ctx.strokeStyle = "rgba(255,255,255,0.35)";
        ctx.lineWidth = 1;
        for (const { box, n } of labels) {
          if (box.r <= 12) continue;
          const tx = Math.max(box.x, Math.min(n.x, box.x + box.w)), ty = Math.max(box.y, Math.min(n.y, box.y + box.h));
          ctx.beginPath();
          ctx.moveTo(n.x, n.y);
          ctx.lineTo(tx, ty);
          ctx.stroke();
        }
        labels = labels.map(({ box, l1, l2 }) => ({ x: box.x, y: box.y + 13, align: "left", l1, l2 }));
      }

      for (const n of ring) {
        const s = G.songs[n.j];
        ctx.fillStyle = COLORS[s[6]];
        ctx.strokeStyle = "#111";
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.arc(n.x, n.y, hovered === n.j ? 10 : 8, 0, 2 * Math.PI);
        ctx.fill();
        ctx.stroke();
      }
      for (const l of labels) {
        text(ctx, l.l1, l.x, l.y, "600 13px system-ui, sans-serif", "#fff", l.align);
        text(ctx, l.l2, l.x, l.y + 16, "12px system-ui, sans-serif", "#aaa", l.align);
      }

      ctx.fillStyle = "#fff";
      ctx.strokeStyle = COLORS[s0[6]];
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.arc(c.x, c.y, 11, 0, 2 * Math.PI);
      ctx.fill();
      ctx.stroke();
      text(ctx, centre[0], c.x, c.y + 32, "700 15px system-ui, sans-serif");
      text(ctx, centre[1], c.x, c.y + 50, "12px system-ui, sans-serif", "#aaa");
      text(ctx, centre[2], c.x, c.y + 66, "600 12px system-ui, sans-serif", COLORS[s0[6]]);
    }
  }

  $effect(() => {
    void [transform, selected, hovered, pts, ring, W, H, mode, active];
    draw();
  });

  onMount(() => {
    zoomer = d3.zoom().scaleExtent([1, 8]).on("zoom", (e) => (transform = e.transform));
    d3.select(canvas).call(zoomer);
  });

  function onMove(e) {
    const [mx, my] = d3.pointer(e, canvas);
    if (selected != null) {
      const n = ring.find((n) => Math.hypot(n.x - mx, n.y - my) < 16);
      hovered = n ? n.j : null;
      return;
    }
    const [x, y] = transform.invert([mx, my]);
    const p = (active == null ? tree : familyTrees[active]).find(x, y, 10 / transform.k);
    hovered = p ? p.i : null;
  }

  function onClick() {
    if (hovered != null) select(hovered);          // a dot (or ring song): show its neighbours; lock stays
    else if (legendLock != null) legendLock = null; // empty space with a locked legend: just unlock
    else if (selected != null) reset();             // empty space otherwise: back to the full map (as before)
  }

  function toggleLock(f) {
    legendLock = legendLock === f ? null : f;
  }

  const tip = $derived.by(() => {
    if (hovered == null) return null;
    if (selected != null) {
      const n = ring.find((n) => n.j === hovered);
      return n ? { x: n.x, y: n.y, s: G.songs[n.j], why: why(selected, n.j) } : null;
    }
    const [x, y] = transform.apply([pts[hovered].x, pts[hovered].y]);
    return { x, y, s: G.songs[hovered], why: null };
  });
</script>

<div class="song-map">
  <h3>🎧 Find your sound neighbours</h3>
  <p class="sub">Every dot is a song. Pick one to see its closest sound neighbours, in your style or in other styles.</p>

  <div class="bar">
    <div class="search">
      <input
        type="search"
        placeholder="Search a song or artist…"
        bind:value={query}
        onkeydown={(e) => e.key === "Enter" && matches.length && select(matches[0])}
        aria-label="Search a song or artist"
        autocomplete="off"
      />
      {#if matches.length}
        <ul class="matches">
          {#each matches as i (i)}
            <li>
              <button type="button" onclick={() => select(i)}>
                <strong>{G.songs[i][0]}</strong> <span>{G.songs[i][1]}</span>
              </button>
            </li>
          {/each}
        </ul>
      {/if}
    </div>
    <div class="toggle" role="group" aria-label="Which songs to show">
      <button type="button" class:on={mode === "same"} aria-pressed={mode === "same"} onclick={() => setMode("same")}>Same style</button>
      <button type="button" class:on={mode === "other"} aria-pressed={mode === "other"} onclick={() => setMode("other")}>Other styles</button>
    </div>
    {#if selected != null || transform.k > 1}
      <button type="button" class="reset" onclick={reset}>Back to full map</button>
    {/if}
  </div>

  <div class="frame" bind:clientWidth={cw}>
    <!-- svelte-ignore a11y_click_events_have_key_events a11y_no_noninteractive_element_interactions -->
    <canvas
      bind:this={canvas}
      width={Math.round(W * dpr)}
      height={Math.round(H * dpr)}
      style:width="{W}px"
      style:height="{H}px"
      style:cursor={hovered != null ? "pointer" : "grab"}
      role="img"
      aria-label="Map of {G.songs.length} songs arranged by how they sound"
      onpointermove={onMove}
      onpointerleave={() => (hovered = null)}
      onclick={onClick}
    ></canvas>

    {#if tip}
      <div class="tip" style:left="{tip.x}px" style:top="{tip.y}px" class:flip={tip.x > W - 230}>
        <strong>{tip.s[0]}</strong>
        <span>{tip.s[1]}</span>
        <span class="fam"><i style:background={COLORS[tip.s[6]]}></i>{G.families[tip.s[6]]}</span>
        {#if tip.why}<em>{tip.why}</em>{/if}
      </div>
    {/if}
  </div>

  <div class="legend" role="group" aria-label="Highlight a style family">
    {#each G.families as name, f}
      <button
        type="button"
        class:locked={legendLock === f}
        class:dim={active != null && active !== f}
        aria-pressed={legendLock === f}
        onmouseenter={() => (legendHover = f)}
        onmouseleave={() => (legendHover = null)}
        onfocus={() => (legendHover = f)}
        onblur={() => (legendHover = null)}
        onclick={() => toggleLock(f)}
      ><i style:background={COLORS[f]}></i>{name}</button>
    {/each}
  </div>

  {#if selected != null}
    <ol class="recs" aria-label="Songs closest to {G.songs[selected][0]}">
      {#each nbrs as j, k (j)}
        {@const s = G.songs[j]}
        <li>
          <button
            type="button"
            onclick={() => select(j)}
            onmouseenter={() => (hovered = j)}
            onmouseleave={() => (hovered = null)}
          >
            <span class="n">{k + 1}</span>
            <i style:background={COLORS[s[6]]}></i>
            <span class="t"><strong>{s[0]}</strong><span>{s[1]} · {G.families[s[6]]}</span></span>
          </button>
        </li>
      {/each}
    </ol>
  {:else}
    <p class="hint">Scroll to zoom · drag to move · click any dot</p>
  {/if}
</div>

<style>
  .song-map { margin: 2.5rem 0; }
  .sub, .hint { opacity: 0.7; font-size: 0.9rem; }
  .bar { display: flex; gap: 0.75rem; align-items: start; flex-wrap: wrap; }
  .search { position: relative; flex: 0 1 420px; z-index: 2; }
  input {
    width: 100%; box-sizing: border-box; background: #1a1a1a; color: inherit;
    border: 1px solid #333; border-radius: 999px; padding: 0.55rem 1rem; font: inherit;
  }
  input:focus { outline: 2px solid #56B4E9; outline-offset: 1px; }
  .matches {
    position: absolute; left: 0; right: 0; list-style: none; margin: 0.3rem 0 0; padding: 0.3rem;
    background: #181818; border: 1px solid #333; border-radius: 10px;
  }
  .matches button {
    width: 100%; text-align: left; background: none; color: inherit; border: none;
    padding: 0.4rem 0.6rem; border-radius: 6px; cursor: pointer; font: inherit;
  }
  .matches button:hover, .matches button:focus-visible { background: #2a2a2a; }
  .matches span { opacity: 0.6; font-size: 0.85rem; }
  .toggle { display: flex; background: #1a1a1a; border: 1px solid #333; border-radius: 999px; padding: 3px; }
  .toggle button {
    background: none; color: inherit; border: none; border-radius: 999px; padding: 0.4rem 0.9rem;
    cursor: pointer; font: inherit; opacity: 0.7; white-space: nowrap;
  }
  .toggle button.on { background: #fff; color: #111; opacity: 1; font-weight: 600; }
  .reset {
    background: #222; color: inherit; border: 1px solid #333; border-radius: 999px;
    padding: 0.5rem 0.9rem; cursor: pointer; font: inherit; white-space: nowrap;
  }
  .frame {
    position: relative; margin-top: 0.75rem; background: #0b0b0b; border-radius: 14px;
    overflow: hidden; border: 1px solid #222;
  }
  canvas { display: block; touch-action: none; }
  .tip {
    position: absolute; transform: translate(14px, -50%); pointer-events: none; z-index: 3;
    background: rgba(20, 20, 20, 0.96); border: 1px solid #333; border-radius: 8px;
    padding: 0.4rem 0.6rem; font-size: 0.8rem; white-space: nowrap;
    display: flex; flex-direction: column; gap: 0.1rem;
  }
  .tip.flip { transform: translate(calc(-100% - 14px), -50%); }
  .tip span { opacity: 0.65; }
  .tip em { color: #56B4E9; font-style: normal; }
  .recs {
    list-style: none; padding: 0; margin: 0.9rem 0 0;
    display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 0.4rem;
  }
  .recs button {
    width: 100%; display: flex; align-items: center; gap: 0.55rem; text-align: left;
    background: #161616; color: inherit; font: inherit; border: 1px solid #2a2a2a; border-radius: 10px;
    padding: 0.5rem 0.7rem; cursor: pointer;
  }
  .recs button:hover, .recs button:focus-visible { border-color: #666; background: #1d1d1d; }
  .recs .n { font-size: 0.75rem; opacity: 0.5; width: 1ch; }
  .recs i { flex: none; width: 10px; height: 10px; border-radius: 50%; }
  .recs .t { display: flex; flex-direction: column; min-width: 0; }
  .recs .t strong { font-size: 0.88rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .recs .t span { font-size: 0.78rem; opacity: 0.6; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .legend { display: flex; flex-wrap: wrap; gap: 0.35rem; margin-top: 0.6rem; }
  .legend button {
    background: none; color: inherit; font: inherit; font-size: 0.8rem; cursor: pointer;
    border: 1px solid transparent; border-radius: 999px; padding: 0.25rem 0.7rem;
    opacity: 0.85; transition: opacity 0.15s, border-color 0.15s, background 0.15s;
  }
  .legend button:hover { opacity: 1; border-color: #444; }
  .legend button.dim { opacity: 0.4; }
  .legend button.locked { opacity: 1; background: #222; border-color: #888; font-weight: 600; }
  .legend button:focus-visible { outline: 2px solid #fff; outline-offset: 2px; opacity: 1; }
  .tip .fam { opacity: 1; }
  .tip .fam i { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 5px; vertical-align: -1px; }
  .legend i { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 6px; vertical-align: -1px; }
</style>
