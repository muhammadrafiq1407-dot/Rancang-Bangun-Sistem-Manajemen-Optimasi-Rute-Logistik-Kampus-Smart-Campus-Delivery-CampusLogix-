"""Visualisasi peta graf kampus Modul B CampusLogix (Terminal ASCII & HTML/SVG Interaktif).

Seluruh visualisasi dibuat murni menggunakan Python Standard Library tanpa
membutuhkan library eksternal seperti matplotlib atau networkx.
"""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Optional

from modul_b.graph import CampusGraph

# Koordinat planar (bebas persilangan sisi / 0 edge crossings) pada kanvas 1160 x 610
NODE_POSITIONS: dict[str, tuple[int, int]] = {
    "Gerbang": (85, 330),
    "G. Dekom": (295, 120),
    "G. Fekonsos": (460, 75),
    "G. FEIS": (625, 75),
    "G. Psikolog": (785, 100),
    "Lap. Voly": (925, 165),
    "R. Hantu": (970, 295),
    "Rektor": (230, 325),
    "Perpus": (355, 315),
    "Mesjid": (480, 355),
    "Lab": (260, 490),
    "IC": (490, 525),
    "G. Tarbiyah": (730, 380),
    "G. Fashum": (910, 415),
    "Kedai Gopal": (820, 520),
    "GB FST": (1055, 490),
}

GREEN_PATH_DEFAULT: list[str] = [
    "Gerbang",
    "Rektor",
    "Perpus",
    "Mesjid",
    "G. Tarbiyah",
    "Kedai Gopal",
    "GB FST",
]


def _extract_unique_edges(graph: CampusGraph) -> list[tuple[str, str, int]]:
    """Mengambil seluruh sisi unik dari graf tak berarah sebagai daftar tuple."""
    seen: set[tuple[str, str]] = set()
    edges: list[tuple[str, str, int]] = []
    for src in graph.vertices:
        for dst, weight in graph.get_neighbors(src):
            key = (src, dst) if src <= dst else (dst, src)
            if not graph.directed and key in seen:
                continue
            seen.add(key)
            edges.append((src, dst, weight))
    return edges


def _path_edge_set(path: Optional[list[str]]) -> set[tuple[str, str]]:
    """Membentuk himpunan pasangan sisi tak berarah yang berada pada sebuah jalur."""
    if not path or len(path) < 2:
        return set()
    edge_set: set[tuple[str, str]] = set()
    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        edge_set.add((u, v) if u <= v else (v, u))
    return edge_set


def render_terminal_route_map(
    graph: CampusGraph,
    path: Optional[list[str]] = None,
    title: str = "PETA JALUR KAMPUS",
    use_color: bool = True,
) -> str:
    """Merender diagram alur jalur + ringkasan peta graf di terminal (ASCII/Unicode).

    Args:
        graph: Objek CampusGraph yang akan ditampilkan.
        path: Daftar nama gedung berurutan yang disorot (opsional).
        title: Judul kotak diagram terminal.
        use_color: Jika True, menambahkan pewarnaan ANSI untuk keterbacaan.

    Returns:
        String multi-baris siap dicetak di terminal.
    """
    reset = "\033[0m" if use_color else ""
    cyan = "\033[96m" if use_color else ""
    green = "\033[92m" if use_color else ""
    yellow = "\033[93m" if use_color else ""
    dim = "\033[90m" if use_color else ""
    bold = "\033[1m" if use_color else ""

    lines: list[str] = []
    lines.append(f"{bold}{cyan}┌{'─' * 70}┐{reset}")
    lines.append(f"{bold}{cyan}│ {title:<68} │{reset}")
    lines.append(f"{bold}{cyan}└{'─' * 70}┘{reset}")

    if not path:
        lines.append(f"{dim}  (Tidak ada jalur khusus yang disorot){reset}")
        return "\n".join(lines)

    # Tampilkan diagram langkah-demi-langkah lengkap dengan jarak setiap segmen
    total = 0
    for i, node in enumerate(path):
        is_start = i == 0
        is_goal = i == len(path) - 1
        if is_start:
            badge = f"{green}[START]{reset}"
            marker = f"{green}●{reset}"
        elif is_goal:
            badge = f"{yellow}[GOAL ]{reset}"
            marker = f"{yellow}★{reset}"
        else:
            badge = f"{cyan}[#{i:02d}  ]{reset}"
            marker = f"{cyan}◆{reset}"

        lines.append(f"  {marker} {badge} {bold}{node}{reset}")
        if not is_goal:
            next_node = path[i + 1]
            weight = graph.calculate_path_distance([node, next_node])
            total += weight
            lines.append(f"  {green}│{reset}")
            lines.append(f"  {green}▼{reset}  {dim}──({weight} m)──►{reset}")

    lines.append(
        f"\n  {bold}Ringkasan:{reset} {len(path) - 1} transit (edge) | Total jarak: {total} m"
    )
    return "\n".join(lines)


def _render_static_map_ascii(
    graph: CampusGraph,
    highlight_path: Optional[list[str]] = None,
) -> str:
    """Merender skema mini peta kampus ASCII yang menandai node pada jalur aktif."""
    active_nodes = set(highlight_path or [])
    active_edges = _path_edge_set(highlight_path)

    def n(label: str) -> str:
        if highlight_path and label == highlight_path[0]:
            return f"[{label}*]"
        if highlight_path and label == highlight_path[-1]:
            return f"[{label}#]"
        if label in active_nodes:
            return f"[{label}]"
        return f" {label} "

    def e(u: str, v: str, normal: str, active: str) -> str:
        key = (u, v) if u <= v else (v, u)
        return active if key in active_edges else normal

    rows = [
        "SKEMA PETA KAMPUS (16 Gedung, 22 Jalur)  |  *=Asal  #=Tujuan  [...]=Dilalui",
        "",
        f"                  {n('G. Fekonsos')}{e('G. Fekonsos', 'G. FEIS', '---', '===')}{n('G. FEIS')}{e('G. FEIS', 'G. Psikolog', '---', '===')}{n('G. Psikolog')}",
        f"                 {e('G. Dekom', 'G. Fekonsos', '/', '#')}                                               {e('G. Psikolog', 'Lap. Voly', chr(92), '#')}",
        f"         {n('G. Dekom')}                                                  {n('Lap. Voly')}",
        f"        {e('Gerbang', 'G. Dekom', '/', '#')}    {e('G. Dekom', 'Mesjid', chr(92), '#')}                                                  {e('Lap. Voly', 'R. Hantu', '|', '#')}",
        f"  {n('Gerbang')}{e('Gerbang', 'Rektor', '---', '===')}{n('Rektor')}{e('Rektor', 'Perpus', '--', '==')}{n('Perpus')}{e('Perpus', 'Mesjid', '--', '==')}{n('Mesjid')}{e('Mesjid', 'G. Tarbiyah', '----', '====')}{n('G. Tarbiyah')}  {n('R. Hantu')}",
        f"        {e('Gerbang', 'Lab', chr(92), '#')}          {e('Mesjid', 'Lab', '/', '#')}                      {e('IC', 'G. Tarbiyah', '/', '#')}   {e('G. Tarbiyah', 'G. Fashum', chr(92), '#')}      {e('R. Hantu', 'G. Fashum', '/', '#')}",
        f"         {n('Lab')}{e('Lab', 'IC', '------', '======')}{n('IC')}                         {n('G. Fashum')}",
        f"                                                   {e('G. Tarbiyah', 'Kedai Gopal', chr(92), '#')}       {e('G. Fashum', 'GB FST', chr(92), '#')}",
        f"                                                 {n('Kedai Gopal')}{e('Kedai Gopal', 'GB FST', '---', '===')}{n('GB FST')}",
    ]
    return "\n".join(rows)


def render_ascii_campus_map(
    graph: CampusGraph,
    highlight_path: Optional[list[str]] = None,
) -> str:
    """Merender skema peta kampus ASCII dengan jalur yang disorot."""
    return _render_static_map_ascii(graph, highlight_path)


def export_interactive_html(
    graph: CampusGraph,
    output_path: str | Path,
    default_start: str = "Gerbang",
    default_goal: str = "GB FST",
    green_path: Optional[list[str]] = None,
) -> Path:
    """Membuat file HTML/SVG interaktif untuk memvisualisasikan graf dan jalur kampus.

    File HTML bersifat mandiri (self-contained, tanpa CDN/internet) dan menampilkan:
    - Seluruh 16 vertex & 22 edge dengan bobot jarak (meter)
    - Sorotan jalur BFS, DFS, Jalur Hijau Manual, dan tombol bandingkan
    - Pemilihan gedung asal & tujuan secara interaktif langsung di browser

    Args:
        graph: Objek CampusGraph yang akan divisualisasikan.
        output_path: Lokasi file HTML keluaran.
        default_start: Nama gedung awal default.
        default_goal: Nama gedung tujuan default.
        green_path: Jalur referensi manual (default: jalur hijau UIN Suska).

    Returns:
        Path absolut ke file HTML yang berhasil dibuat.
    """
    manual_path = list(green_path) if green_path is not None else list(GREEN_PATH_DEFAULT)
    edges = _extract_unique_edges(graph)

    nodes_payload = []
    for name in graph.vertices:
        x, y = NODE_POSITIONS.get(name, (580, 305))
        nodes_payload.append({"id": name, "x": x, "y": y})

    edges_payload = [
        {"src": src, "dst": dst, "weight": weight} for src, dst, weight in edges
    ]

    # Precompute hasil Python sebagai acuan awal saat halaman dibuka
    bfs_res = graph.bfs_shortest_hops(default_start, default_goal)
    dfs_res = graph.dfs_find_path(default_start, default_goal)
    manual_dist = graph.calculate_path_distance(manual_path) if manual_path else 0

    data_json = json.dumps(
        {
            "nodes": nodes_payload,
            "edges": edges_payload,
            "defaultStart": default_start,
            "defaultGoal": default_goal,
            "manualPath": manual_path,
            "manualDistance": manual_dist,
            "initialBfs": bfs_res,
            "initialDfs": dfs_res,
        },
        ensure_ascii=False,
    )

    page_title = html.escape("CampusLogix Modul B - Visualisasi Graf & Jalur Kampus")

    html_content = f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{page_title}</title>
<style>
  :root {{
    --bg: #0f172a;
    --panel: #111c34;
    --card: #16223d;
    --border: #263554;
    --text: #e2e8f0;
    --muted: #94a3b8;
    --bfs: #38bdf8;
    --dfs: #f59e0b;
    --manual: #22c55e;
    --start: #10b981;
    --goal: #f43f5e;
    --edge-base: #334155;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
    background: radial-gradient(circle at top right, #1e293b 0%, var(--bg) 55%);
    color: var(--text);
    min-height: 100vh;
    padding: 20px;
  }}
  .container {{
    max-width: 1280px;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }}
  header {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 16px 20px;
  }}
  header h1 {{
    margin: 0;
    font-size: 20px;
    letter-spacing: 0.2px;
  }}
  header p {{
    margin: 4px 0 0;
    color: var(--muted);
    font-size: 13px;
  }}
  .stats {{
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
  }}
  .pill {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 999px;
    padding: 6px 12px;
    font-size: 12px;
    color: var(--text);
  }}
  .controls {{
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 14px 18px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }}
  .mode-group, .selector-group {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 8px;
  }}
  button {{
    border: 1px solid var(--border);
    background: var(--card);
    color: var(--text);
    padding: 8px 14px;
    border-radius: 9px;
    cursor: pointer;
    font-size: 13px;
    font-weight: 600;
    transition: all 0.15s ease;
  }}
  button:hover {{
    border-color: #64748b;
    transform: translateY(-1px);
  }}
  button.active[data-mode="bfs"] {{
    background: rgba(56, 189, 248, 0.2);
    border-color: var(--bfs);
    color: #bae6fd;
  }}
  button.active[data-mode="dfs"] {{
    background: rgba(245, 158, 11, 0.2);
    border-color: var(--dfs);
    color: #fde68a;
  }}
  button.active[data-mode="manual"] {{
    background: rgba(34, 197, 94, 0.2);
    border-color: var(--manual);
    color: #bbf7d0;
  }}
  button.active[data-mode="all"] {{
    background: rgba(148, 163, 184, 0.2);
    border-color: #cbd5e1;
    color: #f8fafc;
  }}
  button.active[data-mode="compare"] {{
    background: rgba(168, 85, 247, 0.22);
    border-color: #a855f7;
    color: #e9d5ff;
  }}
  label {{
    font-size: 12px;
    color: var(--muted);
  }}
  select {{
    background: var(--card);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 7px 10px;
    font-size: 13px;
  }}
  .map-card {{
    background: #0b1222;
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 12px;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.35);
    overflow-x: auto;
  }}
  svg {{
    width: 100%;
    height: auto;
    min-width: 900px;
    display: block;
    border-radius: 10px;
    background:
      linear-gradient(rgba(30, 41, 59, 0.35) 1px, transparent 1px),
      linear-gradient(90deg, rgba(30, 41, 59, 0.35) 1px, transparent 1px),
      #091020;
    background-size: 40px 40px;
  }}
  .info-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(290px, 1fr));
    gap: 12px;
  }}
  .info-card {{
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 14px 16px;
  }}
  .info-card h3 {{
    margin: 0 0 8px;
    font-size: 14px;
    display: flex;
    align-items: center;
    gap: 8px;
  }}
  .dot {{
    width: 10px;
    height: 10px;
    border-radius: 999px;
    display: inline-block;
  }}
  .route-text {{
    font-size: 13px;
    line-height: 1.6;
    color: var(--text);
    word-break: break-word;
  }}
  .metric {{
    margin-top: 8px;
    font-size: 12px;
    color: var(--muted);
  }}
  .legend {{
    display: flex;
    flex-wrap: wrap;
    gap: 16px;
    font-size: 12px;
    color: var(--muted);
    padding: 0 4px;
  }}
  .legend span {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }}
  .edge-line {{
    transition: opacity 0.2s ease, stroke-width 0.2s ease;
  }}
  .node-group {{
    cursor: pointer;
    transition: transform 0.15s ease;
  }}
</style>
</head>
<body>
<div class="container">
  <header>
    <div>
      <h1>CampusLogix — Visualisasi Graf &amp; Jalur Kampus</h1>
      <p>Graf Tak Berarah &amp; Berbobot (Adjacency List) &bull; Klik tombol mode untuk melihat perbedaan jalur BFS, DFS, dan Jalur Hijau Manual</p>
    </div>
    <div class="stats">
      <div class="pill" id="stat-v">16 Gedung (V)</div>
      <div class="pill" id="stat-e">22 Jalur (E)</div>
      <div class="pill">Kepadatan: 18.3% (Sparse)</div>
    </div>
  </header>

  <div class="controls">
    <div class="mode-group">
      <button class="active" data-mode="bfs">BFS (Transit Minimum)</button>
      <button data-mode="dfs">DFS (Find Path)</button>
      <button data-mode="manual">Jalur Hijau Manual</button>
      <button data-mode="compare">Bandingkan Semua</button>
      <button data-mode="all">Tampilkan Semua Sisi</button>
    </div>
    <div class="selector-group">
      <label for="start-select">Asal:</label>
      <select id="start-select"></select>
      <label for="goal-select">Tujuan:</label>
      <select id="goal-select"></select>
    </div>
  </div>

  <div class="map-card">
    <svg id="graph-svg" viewBox="0 0 1160 610" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <filter id="glow-bfs" x="-40%" y="-40%" width="180%" height="180%">
          <feGaussianBlur stdDeviation="4" result="blur" />
          <feMerge><feMergeNode in="blur" /><feMergeNode in="SourceGraphic" /></feMerge>
        </filter>
        <filter id="glow-dfs" x="-40%" y="-40%" width="180%" height="180%">
          <feGaussianBlur stdDeviation="4" result="blur" />
          <feMerge><feMergeNode in="blur" /><feMergeNode in="SourceGraphic" /></feMerge>
        </filter>
        <filter id="glow-manual" x="-40%" y="-40%" width="180%" height="180%">
          <feGaussianBlur stdDeviation="4" result="blur" />
          <feMerge><feMergeNode in="blur" /><feMergeNode in="SourceGraphic" /></feMerge>
        </filter>
        <marker id="arrow-bfs" markerWidth="9" markerHeight="9" refX="7" refY="3.5" orient="auto">
          <path d="M0,0 L8,3.5 L0,7 z" fill="#38bdf8" />
        </marker>
        <marker id="arrow-dfs" markerWidth="9" markerHeight="9" refX="7" refY="3.5" orient="auto">
          <path d="M0,0 L8,3.5 L0,7 z" fill="#f59e0b" />
        </marker>
        <marker id="arrow-manual" markerWidth="9" markerHeight="9" refX="7" refY="3.5" orient="auto">
          <path d="M0,0 L8,3.5 L0,7 z" fill="#22c55e" />
        </marker>
      </defs>
      <g id="layer-base-edges"></g>
      <g id="layer-highlight-edges"></g>
      <g id="layer-weights"></g>
      <g id="layer-nodes"></g>
    </svg>
  </div>

  <div class="legend">
    <span><i class="dot" style="background: var(--start)"></i> Titik Awal (Start)</span>
    <span><i class="dot" style="background: var(--goal)"></i> Titik Tujuan (Goal)</span>
    <span><i class="dot" style="background: var(--bfs)"></i> Jalur BFS (Hop Minimum)</span>
    <span><i class="dot" style="background: var(--dfs)"></i> Jalur DFS (Find Path)</span>
    <span><i class="dot" style="background: var(--manual)"></i> Jalur Hijau Manual (Gerbang &rarr; GB FST)</span>
  </div>

  <div class="info-grid" id="info-grid"></div>
</div>

<script>
const GRAPH_DATA = {data_json};

const SVG_NS = "http://www.w3.org/2000/svg";
const nodeMap = new Map(GRAPH_DATA.nodes.map(n => [n.id, n]));
const adj = new Map(GRAPH_DATA.nodes.map(n => [n.id, []]));

for (const e of GRAPH_DATA.edges) {{
  adj.get(e.src).push({{ to: e.dst, weight: e.weight }});
  adj.get(e.dst).push({{ to: e.src, weight: e.weight }});
}}

let currentMode = "bfs";
let startNode = GRAPH_DATA.defaultStart;
let goalNode = GRAPH_DATA.defaultGoal;

const startSelect = document.getElementById("start-select");
const goalSelect = document.getElementById("goal-select");
for (const n of GRAPH_DATA.nodes) {{
  const o1 = document.createElement("option");
  o1.value = n.id; o1.textContent = n.id;
  if (n.id === startNode) o1.selected = true;
  startSelect.appendChild(o1);

  const o2 = document.createElement("option");
  o2.value = n.id; o2.textContent = n.id;
  if (n.id === goalNode) o2.selected = true;
  goalSelect.appendChild(o2);
}}

document.getElementById("stat-v").textContent = `${{GRAPH_DATA.nodes.length}} Gedung (V)`;
document.getElementById("stat-e").textContent = `${{GRAPH_DATA.edges.length}} Jalur (E)`;

function pathDistance(path) {{
  let total = 0;
  for (let i = 0; i < path.length - 1; i++) {{
    const edge = adj.get(path[i]).find(x => x.to === path[i + 1]);
    if (edge) total += edge.weight;
  }}
  return total;
}}

function runBFS(start, goal) {{
  if (start === goal) return [start];
  const visited = new Set([start]);
  const parent = new Map();
  const q = [start];
  while (q.length) {{
    const u = q.shift();
    if (u === goal) break;
    for (const nb of adj.get(u)) {{
      if (!visited.has(nb.to)) {{
        visited.add(nb.to);
        parent.set(nb.to, u);
        q.push(nb.to);
      }}
    }}
  }}
  if (!visited.has(goal)) return [];
  const path = [];
  let cur = goal;
  while (cur !== undefined) {{
    path.push(cur);
    if (cur === start) break;
    cur = parent.get(cur);
  }}
  return path.reverse();
}}

function runDFS(start, goal) {{
  if (start === goal) return [start];
  const visited = new Set();
  const parent = new Map();
  const stack = [start];
  while (stack.length) {{
    const u = stack.pop();
    if (visited.has(u)) continue;
    visited.add(u);
    if (u === goal) break;
    const neighbors = adj.get(u).filter(nb => !visited.has(nb.to));
    for (let i = neighbors.length - 1; i >= 0; i--) {{
      const v = neighbors[i].to;
      if (!parent.has(v) && v !== start) parent.set(v, u);
      stack.push(v);
    }}
  }}
  if (!visited.has(goal)) return [];
  const path = [];
  let cur = goal;
  while (cur !== undefined) {{
    path.push(cur);
    if (cur === start) break;
    cur = parent.get(cur);
  }}
  return path.reverse();
}}

function edgeKey(u, v) {{
  return u <= v ? `${{u}}||${{v}}` : `${{v}}||${{u}}`;
}}

function el(tag, attrs = {{}}) {{
  const node = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  return node;
}}

function shortenLine(x1, y1, x2, y2, padStart = 24, padEnd = 30) {{
  const dx = x2 - x1;
  const dy = y2 - y1;
  const len = Math.hypot(dx, dy) || 1;
  const ux = dx / len;
  const uy = dy / len;
  return {{
    x1: x1 + ux * padStart,
    y1: y1 + uy * padStart,
    x2: x2 - ux * padEnd,
    y2: y2 - uy * padEnd,
    ux, uy
  }};
}}

function drawPathOverlay(layer, path, color, filterId, markerId, width = 5, offset = 0) {{
  for (let i = 0; i < path.length - 1; i++) {{
    const a = nodeMap.get(path[i]);
    const b = nodeMap.get(path[i + 1]);
    if (!a || !b) continue;
    const dx = b.x - a.x;
    const dy = b.y - a.y;
    const len = Math.hypot(dx, dy) || 1;
    const nx = (-dy / len) * offset;
    const ny = (dx / len) * offset;
    const seg = shortenLine(a.x + nx, a.y + ny, b.x + nx, b.y + ny, 20, 30);
    const line = el("line", {{
      x1: seg.x1, y1: seg.y1,
      x2: seg.x2, y2: seg.y2,
      stroke: color,
      "stroke-width": width,
      "stroke-linecap": "round",
      filter: `url(#${{filterId}})`,
      "marker-end": `url(#${{markerId}})`,
    }});
    layer.appendChild(line);
  }}
}}

function render() {{
  const baseLayer = document.getElementById("layer-base-edges");
  const hiLayer = document.getElementById("layer-highlight-edges");
  const weightLayer = document.getElementById("layer-weights");
  const nodeLayer = document.getElementById("layer-nodes");
  baseLayer.innerHTML = "";
  hiLayer.innerHTML = "";
  weightLayer.innerHTML = "";
  nodeLayer.innerHTML = "";

  const bfsPath = runBFS(startNode, goalNode);
  const dfsPath = runDFS(startNode, goalNode);
  const manualPath = GRAPH_DATA.manualPath;

  const activeEdges = new Set();
  const activeNodes = new Set();
  const addPathToSets = (p) => {{
    p.forEach(n => activeNodes.add(n));
    for (let i = 0; i < p.length - 1; i++) activeEdges.add(edgeKey(p[i], p[i + 1]));
  }};

  if (currentMode === "bfs") addPathToSets(bfsPath);
  else if (currentMode === "dfs") addPathToSets(dfsPath);
  else if (currentMode === "manual") addPathToSets(manualPath);
  else if (currentMode === "compare") {{
    addPathToSets(bfsPath);
    addPathToSets(dfsPath);
    addPathToSets(manualPath);
  }}

  // Base edges
  for (const e of GRAPH_DATA.edges) {{
    const a = nodeMap.get(e.src);
    const b = nodeMap.get(e.dst);
    const isHighlighted = activeEdges.has(edgeKey(e.src, e.dst));
    const faded = currentMode !== "all" && !isHighlighted;
    baseLayer.appendChild(el("line", {{
      x1: a.x, y1: a.y, x2: b.x, y2: b.y,
      stroke: currentMode === "all" ? "#64748b" : "#334155",
      "stroke-width": currentMode === "all" ? 2.5 : 2,
      "stroke-dasharray": faded ? "5 5" : "",
      opacity: faded ? 0.45 : 0.9,
      class: "edge-line"
    }}));

    // Weight pill label
    const mx = (a.x + b.x) / 2;
    const my = (a.y + b.y) / 2;
    const labelText = `${{e.weight}}m`;
    const pillW = Math.max(34, labelText.length * 7 + 8);
    const g = el("g", {{ opacity: faded ? 0.5 : 1 }});
    g.appendChild(el("rect", {{
      x: mx - pillW / 2, y: my - 9,
      width: pillW, height: 18, rx: 6,
      fill: isHighlighted ? "#0f172a" : "#0b1326",
      stroke: isHighlighted ? "#64748b" : "#1e293b",
      "stroke-width": 1
    }}));
    const txt = el("text", {{
      x: mx, y: my + 4,
      "text-anchor": "middle",
      "font-size": 10.5,
      "font-weight": isHighlighted ? "700" : "500",
      fill: isHighlighted ? "#f8fafc" : "#94a3b8"
    }});
    txt.textContent = labelText;
    g.appendChild(txt);
    weightLayer.appendChild(g);
  }}

  // Highlighted route layers
  if (currentMode === "bfs") {{
    drawPathOverlay(hiLayer, bfsPath, "#38bdf8", "glow-bfs", "arrow-bfs", 5.5, 0);
  }} else if (currentMode === "dfs") {{
    drawPathOverlay(hiLayer, dfsPath, "#f59e0b", "glow-dfs", "arrow-dfs", 5.5, 0);
  }} else if (currentMode === "manual") {{
    drawPathOverlay(hiLayer, manualPath, "#22c55e", "glow-manual", "arrow-manual", 5.5, 0);
  }} else if (currentMode === "compare") {{
    drawPathOverlay(hiLayer, manualPath, "#22c55e", "glow-manual", "arrow-manual", 4, -7);
    drawPathOverlay(hiLayer, bfsPath, "#38bdf8", "glow-bfs", "arrow-bfs", 4, 0);
    drawPathOverlay(hiLayer, dfsPath, "#f59e0b", "glow-dfs", "arrow-dfs", 4, 7);
  }}

  // Nodes
  for (const n of GRAPH_DATA.nodes) {{
    const isStart = (currentMode === "manual" ? manualPath[0] : startNode) === n.id;
    const isGoal = (currentMode === "manual" ? manualPath[manualPath.length - 1] : goalNode) === n.id;
    const onPath = currentMode === "all" || activeNodes.has(n.id);

    let strokeColor = "#475569";
    let fillColor = "#1e293b";
    let radius = 21;

    if (isStart) {{
      strokeColor = "#10b981"; fillColor = "#064e3b"; radius = 24;
    }} else if (isGoal) {{
      strokeColor = "#f43f5e"; fillColor = "#881337"; radius = 24;
    }} else if (onPath && currentMode !== "all") {{
      if (currentMode === "bfs") strokeColor = "#38bdf8";
      else if (currentMode === "dfs") strokeColor = "#f59e0b";
      else if (currentMode === "manual") strokeColor = "#22c55e";
      else strokeColor = "#cbd5e1";
      fillColor = "#172554";
    }}

    const g = el("g", {{ class: "node-group", opacity: onPath ? 1 : 0.65 }});
    g.appendChild(el("circle", {{
      cx: n.x, cy: n.y, r: radius,
      fill: fillColor, stroke: strokeColor, "stroke-width": isStart || isGoal ? 3.5 : 2.5
    }}));

    // Step badge for single-path modes
    let stepIndex = -1;
    if (currentMode === "bfs") stepIndex = bfsPath.indexOf(n.id);
    else if (currentMode === "dfs") stepIndex = dfsPath.indexOf(n.id);
    else if (currentMode === "manual") stepIndex = manualPath.indexOf(n.id);

    const iconText = el("text", {{
      x: n.x, y: n.y + 4,
      "text-anchor": "middle",
      "font-size": 11,
      "font-weight": "700",
      fill: "#f8fafc"
    }});
    if (isStart) iconText.textContent = "S";
    else if (isGoal) iconText.textContent = "G";
    else if (stepIndex > 0) iconText.textContent = stepIndex;
    else iconText.textContent = "•";
    g.appendChild(iconText);

    // Label below node
    const labelW = Math.max(66, n.id.length * 7.2 + 12);
    const labelY = n.y + radius + 14;
    g.appendChild(el("rect", {{
      x: n.x - labelW / 2, y: labelY - 12,
      width: labelW, height: 18, rx: 5,
      fill: "rgba(9, 16, 32, 0.92)",
      stroke: isStart || isGoal ? strokeColor : "#1e293b",
      "stroke-width": 1
    }}));
    const lbl = el("text", {{
      x: n.x, y: labelY + 1,
      "text-anchor": "middle",
      "font-size": 11.2,
      "font-weight": onPath ? "700" : "500",
      fill: onPath ? "#f8fafc" : "#94a3b8"
    }});
    lbl.textContent = n.id;
    g.appendChild(lbl);

    nodeLayer.appendChild(g);
  }}

  renderInfoCards(bfsPath, dfsPath, manualPath);
}}

function renderInfoCards(bfsPath, dfsPath, manualPath) {{
  const grid = document.getElementById("info-grid");
  const makeCard = (title, color, path, note) => `
    <div class="info-card">
      <h3><span class="dot" style="background:${{color}}"></span>${{title}}</h3>
      <div class="route-text">${{path.length ? path.join(" &rarr; ") : "Rute tidak ditemukan"}}</div>
      <div class="metric">
        ${{path.length ? `Transit: <b>${{path.length - 1}} edge</b> &nbsp;|&nbsp; Total Jarak: <b>${{pathDistance(path)}} m</b>` : ""}}
        ${{note ? `<br/><span>${{note}}</span>` : ""}}
      </div>
    </div>
  `;

  grid.innerHTML = [
    makeCard(
      `BFS (${{startNode}} &rarr; ${{goalNode}})`,
      "var(--bfs)",
      bfsPath,
      "Meminimalkan jumlah transit (edge), bukan selalu jarak meter terkecil."
    ),
    makeCard(
      `DFS (${{startNode}} &rarr; ${{goalNode}})`,
      "var(--dfs)",
      dfsPath,
      "Menelusuri satu cabang terdalam terlebih dahulu."
    ),
    makeCard(
      "Jalur Hijau Manual (Gerbang &rarr; GB FST)",
      "var(--manual)",
      manualPath,
      "Rute referensi manual pada peta kampus."
    ),
  ].join("");
}}

document.querySelectorAll("button[data-mode]").forEach(btn => {{
  btn.addEventListener("click", () => {{
    document.querySelectorAll("button[data-mode]").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    currentMode = btn.dataset.mode;
    render();
  }});
}});

startSelect.addEventListener("change", (e) => {{
  startNode = e.target.value;
  render();
}});
goalSelect.addEventListener("change", (e) => {{
  goalNode = e.target.value;
  render();
}});

render();
</script>
</body>
</html>
"""

    target = Path(output_path).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html_content, encoding="utf-8")
    return target
