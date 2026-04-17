// static/app.js
// 前端：Canvas 画网格 + 调 API + 渲染路径/高亮
let STATE = null;

const canvas = document.getElementById("garageCanvas");
const ctx = canvas.getContext("2d")
const mapCanvasWrap = document.getElementById("mapCanvasWrap");
let CANVAS_CSS_W = 0;
let CANVAS_CSS_H = 0;



function resizeCanvasToWrap() {
  if (!canvas || !mapCanvasWrap) return;

  const rect = mapCanvasWrap.getBoundingClientRect();
  const w = Math.max(10, Math.floor(rect.width));
  const h = Math.max(10, Math.floor(rect.height));
  CANVAS_CSS_W = w;
  CANVAS_CSS_H = h;

  const raw = window.devicePixelRatio || 1;
  DPR = Math.max(1, Math.round(raw)); // 取整数，减少模糊

  canvas.style.width = w + "px";
  canvas.style.height = h + "px";

  canvas.width = Math.floor(w * DPR);
  canvas.height = Math.floor(h * DPR);


  // 注意：不要在这里 setTransform；统一在 drawGrid() 里做
}
window.addEventListener("resize", () => {
  resizeCanvasToWrap();
  fitViewToCanvas();
  drawGrid();
});

// static/app.js
const recommendedSpot = document.getElementById("recommendedSpot");
if (!recommendedSpot) console.warn("Missing #recommendedSpot element in HTML");


const adminBtn = document.getElementById("adminBtn");
const adminModal = document.getElementById("adminModal");
const adminCloseBtn = document.getElementById("adminCloseBtn");
const adminModalMask = document.getElementById("adminModalMask");

const photoName = document.getElementById("photoName");   // 允许手填文件名
const floorSelect = document.getElementById("floorSelect");
const refreshBtn = document.getElementById("refreshBtn");

const plateInput = document.getElementById("plateInput");
const recommendBtn = document.getElementById("recommendBtn");
const photoFile = document.getElementById("photoFile");
const parkBtn = document.getElementById("parkBtn");

const findPlate = document.getElementById("findPlate");
const findSpot = document.getElementById("findSpot");
const findBtn = document.getElementById("findBtn");

const leavePlate = document.getElementById("leavePlate");
const leaveBtn = document.getElementById("leaveBtn");

const logBox = document.getElementById("logBox");
const eventStream = document.getElementById("eventStream");
const globalSearchInput = document.getElementById("globalSearchInput");
const searchDropdown = document.getElementById("searchDropdown");


const adminMode = document.getElementById("adminMode");
const reportPanel = document.getElementById("reportPanel");
const reportRange = document.getElementById("reportRange");
const reportBtn = document.getElementById("reportBtn");
const reportBox = document.getElementById("reportBox");

const fixSpotId = document.getElementById("fixSpotId");
const fixStatus = document.getElementById("fixStatus");
const fixReason = document.getElementById("fixReason");
const fixBtn = document.getElementById("fixBtn");

const spotDetail = document.getElementById("spotDetail");
const eventList = document.getElementById("eventList");
const clearLogBtn = document.getElementById("clearLogBtn");
const agvPlate = document.getElementById("agvPlate");
const agvInboundBtn = document.getElementById("agvInBtn");
const agvOutboundBtn = document.getElementById("agvOutBtn");

console.log("[AGV]", "inboundBtn:", agvInboundBtn, "outboundBtn:", agvOutboundBtn);


const outboundPlate = document.getElementById("outboundPlate");
const outboundBtn = document.getElementById("outboundBtn");
const tasksBtn = document.getElementById("tasksBtn");
const tasksBox = document.getElementById("tasksBox");
const dropoffSelect = document.getElementById("dropoffSelect");
const appShell = document.getElementById("appShell");
const hideRightBtn = document.getElementById("hideRightBtn");
const rightPeekBtn = document.getElementById("rightPeekBtn");
const agvPreview = document.getElementById("agvPreview");
const clearEventsBtn = document.getElementById("clearEventsBtn");


// ===== KPI Elements =====
const kpiTotalSpots = document.getElementById("kpiTotalSpots");
const kpiFreeSpots  = document.getElementById("kpiFreeSpots");
const kpiOccSpots   = document.getElementById("kpiOccSpots");
const kpiOccRate    = document.getElementById("kpiOccRate");
const kpiFloor      = document.getElementById("kpiFloor");
const kpiZoneA      = document.getElementById("kpiZoneA");
const kpiZoneB      = document.getElementById("kpiZoneB");
const kpiZoneC      = document.getElementById("kpiZoneC");
const toggleRightBtn = document.getElementById("toggleRightBtn");



// ===== Pan / Zoom state =====
let viewScale = 1.0;
let viewOffsetX = 0; // px
let viewOffsetY = 0; // px
let isDragging = false;
let dragStart = {x:0, y:0, ox:0, oy:0};
let dragMoved = false; // 区分点击 vs 拖拽
let DPR = 1; // 统一使用整数 DPR，避免 1.25/1.5 导致的模糊
let AGV_STATE = { agvs: [], tasks: [] };

// 每一格在“世界坐标”下的尺寸（固定）
const CELL = 22;  // 你可以 18~28 调
console.log("[AGV] inboundBtn:", agvInboundBtn, "outboundBtn:", agvOutboundBtn);
const adminToggleBtn = document.getElementById("adminToggleBtn");
let ADMIN_ON = false;



if (toggleRightBtn) {
  toggleRightBtn.addEventListener("click", () => {
    const collapsed = appShell && appShell.classList.contains("hideRight");
    setRightHidden(!collapsed);
  });
}


function setAdmin(on){
  ADMIN_ON = !!on;
  const rp = document.getElementById("reportPanel");
  if (rp) rp.classList.toggle("hidden", !ADMIN_ON);
  if (adminToggleBtn) adminToggleBtn.textContent = ADMIN_ON ? "管理员模式：开" : "管理员模式：关";
}

if (adminToggleBtn){
  adminToggleBtn.addEventListener("click", () => setAdmin(!ADMIN_ON));
}

function pushEvent(type, title, payload){
  if (!eventStream) return;

  const t = new Date().toLocaleTimeString();
  const item = document.createElement("div");
  item.className = `evt evt-${type}`;

  const pre = payload ? `<pre>${escapeHtml(JSON.stringify(payload, null, 2))}</pre>` : "";
  item.innerHTML = `<div class="evtTitle">[${t}] ${title}</div>${pre}`;

  eventStream.prepend(item);
}



function setRightHidden(hidden){
  if (!rightPanel || !openRightFab) return;
  rightPanel.classList.toggle("hidden", hidden);
  openRightFab.classList.toggle("hidden", !hidden);
}

if (hideRightBtn) hideRightBtn.addEventListener("click", () => setRightHidden(true));
if (openRightFab) openRightFab.addEventListener("click", () => setRightHidden(false));
if (clearEventsBtn) clearEventsBtn.addEventListener("click", () => { if(eventList) eventList.innerHTML = ""; });




function escapeHtml(s){
  return String(s).replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
}
function setSpotDetail({spot_id, status, floor, r, c}){
  if (!spotDetail) return;
  spotDetail.innerHTML = `
    <div><b>车位：</b>${spot_id}</div>
    <div><b>状态：</b>${status}</div>
    <div><b>位置：</b>F${floor} · (${r}, ${c})</div>
    <div class="muted" style="margin-top:8px;">提示：右侧详情面板是后台系统常见交互（点击地图联动详情）。</div>
  `;
}


// ===== AGV Frontend FSM =====
const AgvFSM = {
  state: "IDLE",          // IDLE | WAITING | MOVING | DONE | ERROR
  mode: null,             // "inbound" | "outbound"
  task: null,             // 后端返回的 task（可选）
  ticker: null,
  lastStepAt: 0,

  set(next, payload) {
    this.state = next;
    if (payload !== undefined) this.task = payload;
    pushEvent("task", `AGV 状态 → ${next}`, payload || null);
    updateAgvUi();
  },

  reset() {
    this.mode = null;
    this.task = null;
    this.stopTicker();
    this.set("IDLE");
  },

  stopTicker() {
    if (this.ticker) {
      clearInterval(this.ticker);
      this.ticker = null;
    }
  },

  startTicker() {
    if (this.ticker) return;
    this.ticker = setInterval(() => this.tickOnce(), 350);
  },

  async tickOnce() {
    // MOVING/WAITING 才允许 tick
    if (!(this.state === "WAITING" || this.state === "MOVING")) return;

    try {
      const r = await fetch("/api/agv/tick", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: "{}"
      });
      const j = await r.json();

      if (!j.ok) {
        this.set("ERROR", { msg: j.msg || "tick 失败" });
        this.reset();
        return;
      }

      // tick 成功：刷新地图/状态
      await refreshState();

      // busy 逻辑（按你后端返回结构微调）
      if (j.busy === true && this.state === "WAITING") {
        this.set("MOVING", this.task);
      }

      if (j.busy === false && this.state === "MOVING") {
        this.set("DONE", this.task);
        this.stopTicker();
        setTimeout(() => this.reset(), 1200);
      }
    } catch (e) {
      this.set("ERROR", { msg: String(e) });
      this.reset();
    }
  }
};

function updateAgvUi() {
  // 这里负责：按钮文字/禁用、提示条等
  const busy = (AgvFSM.state === "WAITING" || AgvFSM.state === "MOVING");
  if (agvInboundBtn) agvInboundBtn.disabled = busy;
  if (agvOutboundBtn) agvOutboundBtn.disabled = busy;

  if (agvInboundBtn) agvInboundBtn.textContent = busy && AgvFSM.mode === "inbound" ? "执行中…" : "AGV 入库";
  if (agvOutboundBtn) agvOutboundBtn.textContent = busy && AgvFSM.mode === "outbound" ? "执行中…" : "AGV 出库";
}


function clamp(v, lo, hi){ return Math.max(lo, Math.min(hi, v)); }

// 屏幕坐标 -> 世界坐标（未缩放的网格坐标系）
function screenToWorld(x, y){
  return {
    x: (x - viewOffsetX) / viewScale,
    y: (y - viewOffsetY) / viewScale
  };
}

// KPI：统计全场与当前楼层分区空位
function updateKPI(){
  if (!STATE) return;

  const floor = parseInt(floorSelect.value, 10);
  const spotStatus = STATE.spot_status || {};

  let total = 0, free = 0, occ = 0;
  let zoneFree = {A:0, B:0, C:0};

  // spot_status key like "2:F2-A-014"
  for (const key of Object.keys(spotStatus)){
    const st = spotStatus[key];
    total += 1;
    if (st === "FREE") free += 1;
    else if (st === "OCCUPIED") occ += 1;

    const parts = key.split(":");
    const f = parseInt(parts[0], 10);
    const sid = parts.slice(1).join(":");
    if (f === floor && st === "FREE"){
      const m = sid.match(/^F\d+-([ABC])-/);
      if (m) zoneFree[m[1]] += 1;
    }
  }

  const rate = total > 0 ? (occ / total) : 0;

  if (kpiTotalSpots) kpiTotalSpots.textContent = String(total);
  if (kpiFreeSpots)  kpiFreeSpots.textContent  = String(free);
  if (kpiOccSpots)   kpiOccSpots.textContent   = String(occ);
  if (kpiOccRate)    kpiOccRate.textContent    = (rate*100).toFixed(1) + "%";
  if (kpiFloor)      kpiFloor.textContent      = "F" + floor;
  if (kpiZoneA)      kpiZoneA.textContent      = String(zoneFree.A);
  if (kpiZoneB)      kpiZoneB.textContent      = String(zoneFree.B);
  if (kpiZoneC)      kpiZoneC.textContent      = String(zoneFree.C);
}

let overlayPath = null;     //  [[floor,r,c], ...] 
let overlayHighlight = null; // {floor, coord:[r,c], spot_id}
let overlayHover = null;   // {floor, coord:[r,c], spot_id, status, plate}
let mouseWorld = null;    // 当前鼠标世界坐标

let agvRun = null;        // { task_id, path, i, timer }
let agvPos = null;        // { floor, r, c }

function log(msg){
  const t = new Date().toLocaleTimeString();
  if (logBox) logBox.textContent = `[${t}] ${msg}\n` + logBox.textContent;
  pushEvent("log", msg);
}


async function apiGet(url) {
  const res = await fetch(url);
  const ct = (res.headers.get("content-type") || "").toLowerCase();

  let data = null;
  if (ct.includes("application/json")) {
    data = await res.json();
  } else {
    const text = await res.text();
    data = { ok: false, msg: text.slice(0, 300) };
  }

  if (!res.ok) console.warn("API GET ERROR:", url, data);
  return data;
}

async function apiPost(url, body) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type":"application/json" },
    body: JSON.stringify(body)
  });

  const ct = (res.headers.get("content-type") || "").toLowerCase();

  // 优先按 content-type 解析，避免 HTML 被当 JSON
  let data = null;
  if (ct.includes("application/json")) {
    data = await res.json();
  } else {
    const text = await res.text();
    // 统一包装成可读结构，方便 log
    data = { ok: false, msg: text.slice(0, 300) };
  }

  if (!res.ok) {
    console.warn("API ERROR:", url, body, data);
  }
  return data;
}



let agvTicker = null;

function startAgvTicker(){
  if (agvTicker) return;
  agvTicker = setInterval(async () => {
    try{
      const r = await fetch("/api/agv/tick", { method:"POST", headers:{ "Content-Type":"application/json" }, body:"{}" });
      const j = await r.json();
      if (j && j.ok) {
        await refreshState(); // 让画面动起来
        if (j.busy === false) {
          clearInterval(agvTicker);
          agvTicker = null;
          pushEvent("ok","AGV 空闲");
        }
      }
    } catch(e){
      // tick 失败就停，避免刷屏
      clearInterval(agvTicker);
      agvTicker = null;
      pushEvent("error","AGV tick 失败", { err: String(e) });
    }
  }, 350);
}




// ===== Drop-offs (交接区) =====
// 后端接口：GET /api/dropoffs?floor=1
// 返回：{ ok:true, items:[ {id,floor,coord:[r,c],title}, ... ] }
let DROPOFFS = [];           // 当前楼层的交接区列表
let SELECTED_DROPOFF = null; // {id,floor,coord}

async function loadDropoffs(){
  if (!dropoffSelect) return;

  let floor = parseInt(floorSelect.value, 10);
  if (Number.isNaN(floor)) floor = 1;

  const data = await apiGet(`/api/dropoffs?floor=${floor}`);
  if (!data || !data.ok) {
    dropoffSelect.innerHTML = `<option value="">交接区加载失败</option>`;
    DROPOFFS = [];
    SELECTED_DROPOFF = null;
    return;
  }

  DROPOFFS = Array.isArray(data.items) ? data.items : [];

  if (DROPOFFS.length === 0){
    dropoffSelect.innerHTML = `<option value="">本层无交接区</option>`;
    SELECTED_DROPOFF = null;
    return;
  }

  dropoffSelect.innerHTML = DROPOFFS.map(d => {
    const label = d.title || d.id;
    return `<option value="${d.id}">${label}</option>`;
  }).join("");

  if (agvPreview && dropoffSelect && dropoffSelect.value) {
    agvPreview.textContent = `即将执行：从 ${dropoffSelect.value} 开始（输入车牌后点入库/出库）`;
  }

  // 默认选中第一项
  const first = DROPOFFS[0];
  SELECTED_DROPOFF = { id: first.id, floor: first.floor, coord: first.coord };
}

if (dropoffSelect){
  dropoffSelect.addEventListener("change", () => {
    const id = dropoffSelect.value;
    const d = DROPOFFS.find(x => x.id === id);
    if (!d || !Array.isArray(d.coord) || d.coord.length < 2) return;

    // 切到对应楼层 + 高亮交接区格子
    floorSelect.value = String(d.floor);
    overlayHighlight = {
      floor: d.floor,
      coord: [d.coord[0], d.coord[1]],
      spot_id: d.id
    };
    overlayPath = null;

    drawGrid();
    updateKPI();
    log(`已选择交接区：${d.id}`);
  });
}

function setAdminModalOpen(open){
  if (!adminModal) return;
  adminModal.classList.toggle("hidden", !open);
}

if (adminBtn) adminBtn.addEventListener("click", () => setAdminModalOpen(true));
if (adminCloseBtn) {
  adminCloseBtn.addEventListener("click", () => {
    setAdminModalOpen(false);
  });
}
if (adminModalMask) adminModalMask.addEventListener("click", () => setAdminModalOpen(false));



let searchItems = [];
let searchTimer = null;

function hideDropdown(){
  if (!searchDropdown) return;
  searchDropdown.style.display = "none";
  searchDropdown.innerHTML = "";
  searchItems = [];
}

function showDropdown(items){
  if (!searchDropdown) return;
  searchItems = items || [];
  if (searchItems.length === 0){
    hideDropdown();
    return;
  }

  searchDropdown.innerHTML = searchItems.map((it, idx) => {
    const tag = it.type === "plate" ? "车牌" : "车位";
    return `
      <div class="searchItem" data-idx="${idx}">
        <div>
          <div class="searchTitle">${it.title}</div>
          <div class="searchSub">${it.subtitle || ""}</div>
        </div>
        <div class="searchTag">${tag}</div>
      </div>
    `;
  }).join("");

  searchDropdown.style.display = "block";

  // 点击某一项
  for (const el of searchDropdown.querySelectorAll(".searchItem")){
    el.addEventListener("click", () => {
      const i = parseInt(el.dataset.idx, 10);
      const chosen = searchItems[i];
      if (chosen) selectSearchItem(chosen);
      hideDropdown();
    });
  }
}


async function selectSearchItem(item){
  // item 已包含 floor/coord/spot_id/plate
  const floor = item.floor;
  const coord = item.coord;
  const spot_id = item.spot_id;

  // 切楼层 + 高亮
  floorSelect.value = String(floor);
  overlayHighlight = { floor, coord, spot_id };

  // 如果是车牌，顺便把 findPlate 填上（符合管理员习惯）
  if (item.type === "plate" && item.plate){
    findPlate.value = item.plate;
    findSpot.value = "";
  } else if (item.type === "spot" && item.spot_id){
    findSpot.value = item.spot_id;
    // 如果绑定了车牌，也顺便显示
    if (item.plate) findPlate.value = item.plate;
  }

  // 可选：自动画"电梯到车位"的路径（调用你现成 /api/find）
  // 车牌优先用 plate 找；否则用 spot_id 找
  let path = null;
  try{
    const data = await apiPost("/api/find", { plate: item.plate || "", spot_id: item.spot_id || "" });
    if (data && data.ok) path = data.path;
  }catch(e){}

  overlayPath = path;
  drawGrid();
  updateKPI();
  log(`定位：${item.title} -> ${spot_id}`);
}


if (globalSearchInput){
  globalSearchInput.addEventListener("input", () => {
    const q = globalSearchInput.value.trim().toUpperCase();

    // 防抖：200ms
    if (searchTimer) clearTimeout(searchTimer);
    searchTimer = setTimeout(async () => {
      if (!q){
        hideDropdown();
        return;
      }
      const data = await apiGet(`/api/search?q=${encodeURIComponent(q)}`);
      if (!data.ok) { hideDropdown(); return; }
      showDropdown(data.items || []);
    }, 200);
  });

  // 回车直接选第一条
  globalSearchInput.addEventListener("keydown", (ev) => {
    if (ev.key === "Enter"){
      if (searchItems && searchItems.length > 0){
        selectSearchItem(searchItems[0]);
        hideDropdown();
      }
    }
    if (ev.key === "Escape"){
      hideDropdown();
    }
  });

  // 点击页面其它地方，关闭下拉
  document.addEventListener("click", (ev) => {
    if (!searchDropdown) return;
    const t = ev.target;
    if (t === globalSearchInput || searchDropdown.contains(t)) return;
    hideDropdown();
  });
}


function cellColor(cell) {
  if (cell === 1) return "#2d3440";          // 墙
  if (cell === 0) return "#111827";          // 车道（深蓝灰）
  if (cell === 2) return "#1f6f3b";          // 空位
  if (cell === 3) return "#8a2f2f";          // 占用
  if (cell === 6) return "#b45309";          // 坡道
  if (cell === 8) return "#2563eb";          // 入口
  if (cell === 9) return "#7c3aed";          // 电梯
  if (cell === 10 || cell === 11 || cell === 12 || cell === 13)
    return "#0b2239";                        // 单行道
  return "#020617";
}


function fitViewToCanvas(){
  if (!STATE) return;

  const rows = STATE.rows, cols = STATE.cols;

  // 世界尺寸（以“世界坐标”CELL为单位）
  const worldW = cols * CELL;
  const worldH = rows * CELL;

  // 关键：canvas.width/height 是“设备像素”，需要除以 dpr 变成“CSS像素”
  const dpr = window.devicePixelRatio || 1;
  const viewW = canvas.width / dpr;
  const viewH = canvas.height / dpr;

  // 让地图完整落入画布（留边）
  const sx = viewW / worldW;
  const sy = viewH / worldH;
  viewScale = Math.min(sx, sy) * 0.95;

  // 居中
  viewOffsetX = (viewW - worldW * viewScale) / 2;
  viewOffsetY = (viewH - worldH * viewScale) / 2;

  viewOffsetX = Math.round(viewOffsetX);
  viewOffsetY = Math.round(viewOffsetY);

}


function drawGrid() {
  ctx.setTransform(DPR, 0, 0, DPR, 0, 0); // 统一用整数 DPR

  // 关闭平滑，防止网格/小方块发糊
  ctx.imageSmoothingEnabled = false;

  ctx.clearRect(0, 0, CANVAS_CSS_W, CANVAS_CSS_H);

  if (!canvas || !ctx) return;
  if (!STATE) return;

  // 让视角偏移取整：居中更稳 + 更清晰
  const ox = Math.round(viewOffsetX);
  const oy = Math.round(viewOffsetY);

  //  明确 scale 定义（防止未定义）
  const scale = window.devicePixelRatio || 1;

  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.scale(scale, scale);
  if (!STATE) return;
  let floor = parseInt(floorSelect.value, 10);
  if (Number.isNaN(floor)) floor = 1;
  if (Number.isNaN(floor)) {
    // 兜底：默认第一层
    floor = 1;
    if (floorSelect) floorSelect.value = "1";
  }

  const grid = STATE.floors[String(floor)];
  if (!grid) {
    ctx.setTransform(1,0,0,1,0,0);
    ctx.clearRect(0,0,canvas.width,canvas.height);
    log(`⚠️ drawGrid: 找不到楼层 F${floor} 的 grid（STATE.floors 缺这个 key）`);
    return;
  }

  const rows = STATE.rows, cols = STATE.cols;

  // 先清空（屏幕坐标）
  ctx.setTransform(1,0,0,1,0,0);
  ctx.clearRect(0,0,canvas.width,canvas.height);

  // ===== 世界层：所有"地图相关"都在这里画（跟随缩放/拖拽）=====
  ctx.save();
  ctx.setTransform(viewScale, 0, 0, viewScale, viewOffsetX, viewOffsetY);

  const cw = CELL;
  const ch = CELL;

  // ===== 1) 先画格子（底图）=====
  for (let r=0; r<rows; r++) {
    for (let c=0; c<cols; c++) {
      const cell = grid[r][c];
      const x = c * cw;
      const y = r * ch;

      ctx.fillStyle = cellColor(cell);
      ctx.fillRect(x, y, cw, ch);

      // 网格线
      ctx.strokeStyle = "rgba(255,255,255,0.06)";
      ctx.strokeRect(x, y, cw, ch);

      if (cell === 0) {
        ctx.strokeStyle = "rgba(255,255,255,0.06)";
        ctx.setLineDash([6, 6]);
        ctx.beginPath();
        ctx.moveTo(x + cw*0.5, y + ch*0.15);
        ctx.lineTo(x + cw*0.5, y + ch*0.85);
        ctx.stroke();
        ctx.setLineDash([]);
      }


      // 车位：边框+停车线+车位号（放大到一定程度才画号）
      if (cell === 2 || cell === 3) {
        // 边框
        ctx.strokeStyle = "rgba(255,255,255,0.22)";
        ctx.lineWidth = 1.5;
        ctx.strokeRect(x + cw*0.10, y + ch*0.12, cw*0.80, ch*0.76);

        // 顶部停车线
        ctx.strokeStyle = "rgba(255,255,255,0.12)";
        ctx.beginPath();
        ctx.moveTo(x + cw*0.22, y + ch*0.22);
        ctx.lineTo(x + cw*0.78, y + ch*0.22);
        ctx.stroke();
        ctx.lineWidth = 1;

        // 车位号：只在"屏幕像素足够大"才画，避免挤成一团
        const pixelCell = CELL * viewScale;
        if (pixelCell >= 28) {
          const key = `${floor},${r},${c}`;
          const sid = STATE.coord_to_spot ? STATE.coord_to_spot[key] : null;
          if (sid) {
            const shortId = sid.replace(/^F\d+-/, ""); // F2-A-014 -> A-014
            ctx.fillStyle = (cell === 3) ? "rgba(232,238,246,0.55)" : "rgba(232,238,246,0.90)";
            ctx.font = `${Math.max(10, CELL*0.45)}px system-ui`;
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.fillText(shortId, x + cw*0.5, y + ch*0.5);
          }
        }
      }
    }
  }

  // ===== 2) 分区覆盖层（必须在格子之后画，才看得见）=====
  const c1 = Math.floor(cols / 3);
  const c2 = Math.floor((2 * cols) / 3);

  ctx.save();
  // 让颜色更"融合"而不是贴一层雾
  ctx.globalCompositeOperation = "multiply";

  // A
  ctx.fillStyle = "rgba(58,160,255,0.35)";
  ctx.fillRect(0, 0, c1 * cw, rows * ch);

  // B
  ctx.fillStyle = "rgba(88,255,160,0.30)";
  ctx.fillRect(c1 * cw, 0, (c2 - c1) * cw, rows * ch);

  // C
  ctx.fillStyle = "rgba(255,180,80,0.30)";
  ctx.fillRect(c2 * cw, 0, (cols - c2) * cw, rows * ch);

  ctx.restore();

  // ===== 3) 分区分界线（世界层）=====
  ctx.strokeStyle = "rgba(255,255,255,0.35)";
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.moveTo(c1 * cw, 0); ctx.lineTo(c1 * cw, rows * ch);
  ctx.moveTo(c2 * cw, 0); ctx.lineTo(c2 * cw, rows * ch);
  ctx.stroke();
  ctx.lineWidth = 1;

  // ===== 4) A/B/C 大字（世界层）=====
  ctx.fillStyle = "rgba(255,255,255,0.14)";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.font = `bold ${CELL * 3.2}px system-ui`;
  ctx.fillText("A", (c1 * cw) * 0.5, (rows * ch) * 0.14);
  ctx.fillText("B", (c1 * cw) + ((c2 - c1) * cw) * 0.5, (rows * ch) * 0.14);
  ctx.fillText("C", (c2 * cw) + ((cols - c2) * cw) * 0.5, (rows * ch) * 0.14);

  // ===== 5) 图标层：入口/电梯/坡道/箭头（世界层）=====
  for (let r=0; r<rows; r++) {
    for (let c=0; c<cols; c++) {
      const cell = grid[r][c];
      const x = c * cw;
      const y = r * ch;

      if (cell === 8) { // 入口
        ctx.fillStyle = "rgba(0,0,0,0.35)";
        ctx.fillRect(x + cw*0.10, y + ch*0.18, cw*0.80, ch*0.64);
        ctx.fillStyle = "rgba(232,238,246,0.95)";
        ctx.font = `bold ${Math.max(12, CELL*0.6)}px system-ui`;
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText("IN", x + cw*0.5, y + ch*0.50);
      }

      if (cell === 9) { // 电梯
        ctx.fillStyle = "rgba(0,0,0,0.35)";
        ctx.fillRect(x + cw*0.12, y + ch*0.12, cw*0.76, ch*0.76);
        ctx.fillStyle = "rgba(232,238,246,0.95)";
        ctx.font = `bold ${Math.max(12, CELL*0.55)}px system-ui`;
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText("LIFT", x + cw*0.5, y + ch*0.52);
      }

      if (cell === 6) { // 坡道
        ctx.fillStyle = "rgba(0,0,0,0.35)";
        ctx.fillRect(x + cw*0.18, y + ch*0.18, cw*0.64, ch*0.64);
        ctx.fillStyle = "rgba(232,238,246,0.95)";
        ctx.font = `bold ${Math.max(12, CELL*0.55)}px system-ui`;
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText("RAMP", x + cw*0.5, y + ch*0.50);
      }

      if (cell === 10 || cell === 11 || cell === 12 || cell === 13) {
        const arrow = cell === 10 ? "→" : cell === 11 ? "←" : cell === 12 ? "↑" : "↓";
        ctx.fillStyle = "rgba(0,0,0,0.22)";
        ctx.fillRect(x + cw*0.18, y + ch*0.18, cw*0.64, ch*0.64);
        ctx.fillStyle = "rgba(232,238,246,0.92)";
        ctx.font = `bold ${Math.max(14, CELL*0.9)}px system-ui`;
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(arrow, x + cw*0.5, y + ch*0.52);
      }
    }
  }

  // --- Hover 高亮（世界层，淡）---
  if (overlayHover && overlayHover.floor === floor) {
    const [r,c] = overlayHover.coord;
    const x = c * cw;
    const y = r * ch;
    ctx.fillStyle = "rgba(255,255,255,0.18)";
    ctx.fillRect(x + cw*0.12, y + ch*0.12, cw*0.76, ch*0.76);
  }


  // ===== 6) 高亮（世界层）=====
  if (overlayHighlight && overlayHighlight.floor === floor) {
    const [r,c] = overlayHighlight.coord;
    const x = c * cw;
    const y = r * ch;
    ctx.fillStyle = "rgba(42,212,197,0.65)";
    ctx.fillRect(x + cw*0.08, y + ch*0.08, cw*0.84, ch*0.84);
  }

  // --- 7) 画 AGV（世界层）---
  if (agvPos && agvPos.floor === floor) {
    const x = agvPos.c * cw;
    const y = agvPos.r * ch;

    ctx.fillStyle = "rgba(255,255,255,0.92)";
    ctx.fillRect(x + cw*0.22, y + ch*0.22, cw*0.56, ch*0.56);

    ctx.fillStyle = "rgba(0,0,0,0.55)";
    ctx.font = `${Math.max(10, CELL*0.45)}px system-ui`;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("AGV", x + cw*0.5, y + ch*0.52);
  }

  // === Hover 提示（车位信息）===
  if (overlayHover && overlayHover.floor === floor) {
    const [rr, cc] = overlayHover.coord;
    const x = cc * CELL, y = rr * CELL;

    ctx.save();
    ctx.setTransform(viewScale, 0, 0, viewScale, viewOffsetX, viewOffsetY);


    // 高亮框
    ctx.lineWidth = 2 / viewScale;
    ctx.strokeStyle = "rgba(255,255,255,.85)";
    ctx.strokeRect(x+0.5, y+0.5, CELL-1, CELL-1);

    // 文本背景
    const text = `${overlayHover.spot_id} | ${overlayHover.status}${overlayHover.plate ? " | " + overlayHover.plate : ""}`;
    ctx.font = `${12/scale}px ui-sans-serif`;
    const pad = 6/scale;
    const tw = ctx.measureText(text).width;
    const bx = x + CELL + 6;
    const by = y - 16;

    ctx.fillStyle = "rgba(0,0,0,.70)";
    ctx.fillRect(bx, by, tw + pad*2, 18/scale);

    ctx.fillStyle = "rgba(255,255,255,.92)";
    ctx.fillText(text, bx + pad, by + 13/scale);

    ctx.restore();
  }


  ctx.restore(); // 世界层结束

  // ===== 屏幕层 HUD（固定不动）=====
  if (overlayHighlight && overlayHighlight.floor === floor) {
    ctx.setTransform(1,0,0,1,0,0);
    ctx.fillStyle = "rgba(0,0,0,0.55)";
    ctx.fillRect(12, 12, 260, 30);
    ctx.fillStyle = "#e8eef6";
    ctx.font = "14px system-ui";
    ctx.textAlign = "left";
    ctx.textBaseline = "middle";
    ctx.fillText(`定位：${overlayHighlight.spot_id}`, 22, 27);
  }

  // --- Hover Tooltip（屏幕层）---
  if (overlayHover && mouseWorld) {
    ctx.setTransform(1,0,0,1,0,0);

    const textLines = [
      `车位：${overlayHover.spot_id}`,
      `状态：${overlayHover.status === "FREE" ? "空闲" : "占用"}`,
    ];

    if (overlayHover.plate) {
      textLines.push(`车牌：${overlayHover.plate}`);
    }

    ctx.font = "12px system-ui";
    const padding = 8;
    const lineH = 16;
    const boxW = 160;
    const boxH = padding*2 + textLines.length * lineH;

    const rect = canvas.getBoundingClientRect();
    const sx = (mouseWorld.x * viewScale) + viewOffsetX + 12;
    const sy = (mouseWorld.y * viewScale) + viewOffsetY + 12;

    ctx.fillStyle = "rgba(0,0,0,0.72)";
    ctx.fillRect(sx, sy, boxW, boxH);

    ctx.fillStyle = "#e8eef6";
    textLines.forEach((t, i) => {
      ctx.fillText(t, sx + padding, sy + padding + (i+1)*lineH - 4);
    });
  }

} 




function ensureFloorSelectOptions() {
  if (!floorSelect) return;
  if (!STATE || !STATE.floors) return;

  // 如果已经有选项了就不重复填
  if (floorSelect.options && floorSelect.options.length > 0) {
    // value 为空也补一个默认值
    const v = parseInt(floorSelect.value, 10);
    if (Number.isNaN(v)) {
      const keys = Object.keys(STATE.floors).sort((a,b)=>parseInt(a,10)-parseInt(b,10));
      if (keys.length) floorSelect.value = keys[0];
    }
    return;
  }

  const keys = Object.keys(STATE.floors).sort((a,b)=>parseInt(a,10)-parseInt(b,10));
  floorSelect.innerHTML = keys.map(k => `<option value="${k}">F${k}</option>`).join("");

  // 默认选第一层
  if (keys.length) floorSelect.value = keys[0];
}



async function refreshState() {
  STATE = await apiGet("/api/state");

  ensureFloorSelectOptions(); //  关键：填充楼层下拉，避免 floor=NaN

  overlayPath = null;
  overlayHighlight = null;
  fitViewToCanvas();

  await loadDropoffs();       // 这里 loadDropoffs 内部你已经做了 NaN -> 1 的兜底
  fitViewToCanvas();
  drawGrid();
  updateKPI();
  log("已刷新车库状态");
}





async function refreshTasks(){
  const data = await apiGet("/api/tasks");
  if (!data.ok) return;

  reportBox.textContent = data.tasks.map(t =>
    `[${t.task_id}] ${t.type} ${t.plate} → ${t.spot_id || ""} (${t.status})`
  ).join("\n");
}

async function refreshAgvState(){
  const data = await apiGet("/api/agv/state");
  if (!data.ok) return;
  AGV_STATE.agvs = data.agvs || [];
  AGV_STATE.tasks = data.tasks || [];
  drawGrid(); // 更新AGV位置
}


if (agvInboundBtn){
  agvInboundBtn.addEventListener("click", async () => {
    const plate = (agvPlate?.value || "").trim().toUpperCase();
    const dropoff_id = (dropoffSelect?.value || "").trim().toUpperCase();

    if (!plate) { pushEvent("error","AGV 入库：缺车牌"); return; }
    if (!dropoff_id) { pushEvent("error","AGV 入库：缺交接区"); return; }

    AgvFSM.mode = "inbound";
    AgvFSM.set("WAITING", { plate, dropoff_id });

    // 你当前后端接口是哪一个就用哪一个（这句按你项目对齐）
    const data = await apiPost("/api/agv/park_request", { plate, dropoff_id });

    if (!data.ok) {
      AgvFSM.set("ERROR", { msg: data.msg || "创建任务失败" });
      AgvFSM.reset();
      return;
    }

    AgvFSM.task = data.task || data;
    pushEvent("task", "AGV 入库任务创建成功", AgvFSM.task);

    await refreshState();
    AgvFSM.startTicker();
  });

}


if (agvOutboundBtn){
  agvOutboundBtn.addEventListener("click", async () => {
    const plate = (agvPlate?.value || "").trim().toUpperCase();
    const dropoff_id = (dropoffSelect?.value || "").trim().toUpperCase();

    if (!plate) { pushEvent("error","AGV 出库：缺车牌"); return; }
    if (!dropoff_id) { pushEvent("error","AGV 出库：缺交接区"); return; }

    AgvFSM.mode = "outbound";
    AgvFSM.set("WAITING", { plate, dropoff_id });

    const data = await apiPost("/api/agv/retrieve_request", { plate, dropoff_id });

    if (!data.ok) {
      AgvFSM.set("ERROR", { msg: data.msg || "创建任务失败" });
      AgvFSM.reset();
      return;
    }

    AgvFSM.task = data.task || data;
    pushEvent("task", "AGV 出库任务创建成功", AgvFSM.task);

    await refreshState();
    AgvFSM.startTicker();
  });

}



async function refreshTasks(){
  const data = await apiGet("/api/agv/tasks");
  if (!data.ok) return;
  if (tasksBox) tasksBox.textContent = JSON.stringify(data.tasks, null, 2);
}

function startAgvRun(task_id, path){
  // path: [[floor,r,c], ...]
  if (!path || path.length === 0) return;

  // 清理旧动画
  if (agvRun && agvRun.timer) clearInterval(agvRun.timer);

  agvRun = { task_id, path, i: 0, timer: null };

  // 初始位置
  const p0 = path[0];
  agvPos = { floor: p0[0], r: p0[1], c: p0[2] };
  drawGrid();

  agvRun.timer = setInterval(async () => {
    agvRun.i += 1;
    if (agvRun.i >= agvRun.path.length){
      clearInterval(agvRun.timer);
      agvRun.timer = null;

      // 到达：通知后端完成任务（释放车位 + 写事件）
      try{
        const res = await apiPost("/api/agv/complete", { task_id });
        if (res && res.ok) log(res.msg);
      }catch(e){}

      // 刷新状态和任务
      await refreshState();
      await refreshTasks();

      return;
    }

    const p = agvRun.path[agvRun.i];
    agvPos = { floor: p[0], r: p[1], c: p[2] };

    drawGrid();
  }, 60);
}



if (recommendBtn)recommendBtn.addEventListener("click", async () => {
  const plate = plateInput.value.trim().toUpperCase();
  if (!plate) { log("请输入车牌"); return; }
  const data = await apiPost("/api/recommend", { plate });

  if (!data.ok) { log(data.msg); return; }

  if (data.already_parked) {
    recommendedSpot.value = data.spot_id;
    overlayPath = null;
    overlayHighlight = { floor: data.floor, coord: data.coord, spot_id: data.spot_id };
    floorSelect.value = String(data.floor);
    drawGrid();
    updateKPI();
    log(data.msg);
    return;
  }

  recommendedSpot.value = data.spot_id;
  overlayPath = data.path; // path is [[r,c],...]
  overlayHighlight = { floor: data.floor, coord: data.coord, spot_id: data.spot_id };
  floorSelect.value = String(data.floor);
  drawGrid();
  log(data.msg);
});

if (parkBtn){
  parkBtn.addEventListener("click", async () => {
    const plate = plateInput.value.trim().toUpperCase();
    const spot_id = recommendedSpot.value.trim().toUpperCase();
    if (!plate || !spot_id) { log("请先输入车牌并获得推荐车位（或点选车位）"); return; }

    let photo_name = (photoName && photoName.value) ? photoName.value.trim() : "";
    // // ✅ 若用户选择了文件：先上传，拿回 filename
    // if (photoFile && photoFile.files && photoFile.files.length > 0) {
    //   const fd = new FormData();
    //   fd.append("file", photoFile.files[0]);

    //   const res = await fetch("/api/upload_photo", { method: "POST", body: fd });
    //   const up = await res.json();
    //   if (!up.ok) { log(up.msg || "照片上传失败"); return; }

    //   photo_name = up.filename;
    // }

    const data = await apiPost("/api/park", { plate, spot_id, photo_name });
    if (!data.ok) { log(data.msg); return; }

    // log(`${data.msg} | 任务ID: ${data.task_id}`);
    log(data.msg);
    await refreshState();
  });

}



if (findBtn)  findBtn.addEventListener("click", async () => {
  const plate = findPlate.value.trim().toUpperCase();
  const spot_id = findSpot.value.trim().toUpperCase();
  const data = await apiPost("/api/find", { plate, spot_id });

  if (!data.ok) { log(data.msg); return; }

  const rec = data.record;
  overlayHighlight = { floor: rec.floor, coord: rec.coord, spot_id: rec.spot_id };
  overlayPath = data.path; // from elevator to car
  floorSelect.value = String(rec.floor);
  drawGrid();
  log(data.msg);
});

if (leaveBtn) leaveBtn.addEventListener("click", async () => {
  const plate = leavePlate.value.trim().toUpperCase();
  if (!plate) { log("请输入车牌"); return; }
  const data = await apiPost("/api/leave", { plate });
  if (!data.ok) { log(data.msg); return; }
  log(data.msg);
  await refreshState();
});

// 点击车位：把它当作"推荐车位"（方便演示手动选位）
// ===== Pan / Zoom (拖拽平移 + 滚轮缩放) =====
canvas.addEventListener("wheel", (ev) => {
  ev.preventDefault();
  if (!STATE) return;

  const rect = canvas.getBoundingClientRect();
  const sx = ev.clientX - rect.left;
  const sy = ev.clientY - rect.top;

  const before = screenToWorld(sx, sy);

  // 更细腻的缩放：滚得多缩得多，滚得少缩得少
  const intensity = Math.min(200, Math.abs(ev.deltaY)); // 限制最大步长
  const k = 0.0015; // 缩放灵敏度（想更慢就改 0.0012）
  const zoomFactor = Math.exp((ev.deltaY < 0 ? 1 : -1) * intensity * k);

  const nextScale = clamp(viewScale * zoomFactor, 0.45, 8.0); // 范围更大


  viewOffsetX = sx - before.x * nextScale;
  viewOffsetY = sy - before.y * nextScale;
  viewScale = nextScale;

  drawGrid();
  updateKPI();
}, { passive:false });

canvas.addEventListener("mousedown", (ev) => {
  if (!STATE) return;
  isDragging = true;
  dragMoved = false;
  dragStart = { x: ev.clientX, y: ev.clientY, ox: viewOffsetX, oy: viewOffsetY };
});

canvas.addEventListener("mousemove", async (ev) => {
  if (!STATE) return;
  if (isDragging) return; // 拖拽时不触发 hover

  const rect = canvas.getBoundingClientRect();
  const sx = ev.clientX - rect.left;
  const sy = ev.clientY - rect.top;

  const w = screenToWorld(sx, sy);
  mouseWorld = w;

  //  修复点 1：floor 可能是 NaN（未初始化/空值/非数字），直接 return，避免 spot_at 400 刷屏
  const floor = parseInt(floorSelect.value, 10);
  if (isNaN(floor)) return;
  if (!w || isNaN(w.x) || isNaN(w.y)) return;

  const r = Math.floor(w.y / CELL);
  const c = Math.floor(w.x / CELL);
  if (isNaN(r) || isNaN(c)) return;

  if (r < 0 || c < 0 || r >= STATE.rows || c >= STATE.cols) {
    overlayHover = null;
    drawGrid();
    return;
  }

  // 如果已经选中这个格子，不再 hover
  if (
    overlayHighlight &&
    overlayHighlight.floor === floor &&
    overlayHighlight.coord[0] === r &&
    overlayHighlight.coord[1] === c
  ) {
    overlayHover = null;
    drawGrid();
    return;
  }

  //  修复点 2：给 spot_at 加 try/catch，避免网络/JSON 解析问题导致 Promise 报错
  let resp = null;
  try {
    resp = await apiPost("/api/spot_at", { floor, r, c });
  } catch (e) {
    overlayHover = null;
    drawGrid();
    return;
  }

  if (!resp || !resp.ok || !resp.is_spot) {
    overlayHover = null;
    drawGrid();
    return;
  }

  overlayHover = {
    floor,
    coord: [r, c],
    spot_id: resp.spot_id,
    status: resp.status,
    plate: resp.plate || null
  };

  drawGrid();
});



canvas.addEventListener("mouseleave", () => {
  overlayHover = null;
  drawGrid();
});



window.addEventListener("mousemove", (ev) => {
  if (!isDragging) return;
  const dx = ev.clientX - dragStart.x;
  const dy = ev.clientY - dragStart.y;
  if (Math.abs(dx) + Math.abs(dy) > 5) dragMoved = true;

  viewOffsetX = dragStart.ox + dx;
  viewOffsetY = dragStart.oy + dy;
  drawGrid();
});

window.addEventListener("mouseup", async (ev) => {
  if (!isDragging) return;
  isDragging = false;

  // 如果发生了拖拽，就不当作点击
  if (dragMoved) return;

  // ===== 轻点：执行"点车位自动填车位号" =====
  const rect = canvas.getBoundingClientRect();
  const sx = ev.clientX - rect.left;
  const sy = ev.clientY - rect.top;

  const w = screenToWorld(sx, sy);

  const floor = parseInt(floorSelect.value, 10);
  const rows = STATE.rows, cols = STATE.cols;

  const cw = CELL;
  const ch = CELL;

  const c = Math.floor(w.x / cw);
  const r = Math.floor(w.y / ch);


  if (r < 0 || c < 0 || r >= rows || c >= cols) return;

  let resp;
  try {
    resp = await apiPost("/api/spot_at", { floor, r, c });
  } catch (e) {
    overlayHover = null;
    drawGrid();
    return;
  }

  if (!resp.ok) {
    log(resp.msg || "查询车位失败");
    return;
  }
  if (!resp.is_spot) {
    log(`(${r},${c}) 不是车位`);
    return;
  }

  const spotId = resp.spot_id;
  const status = resp.status;

  overlayHighlight = { floor: floor, coord: [r, c], spot_id: spotId };
  openRightPanel();

  if (status === "FREE") {
    recommendedSpot.value = spotId;
    log(`已选中空车位：${spotId}（自动填入"推荐车位"）`);
  } else {
    log(`该车位已占用：${spotId}`);
  }

  // ===== 同步右侧详情面板 + 事件流 =====
  setSpotDetail({ spot_id: spotId, status, floor, r, c });
  pushEvent("点击车位", `${spotId} · ${status}`);


  drawGrid();
  updateKPI();
});


if (floorSelect) floorSelect.addEventListener("change", async () => {
  overlayPath = null;
  overlayHighlight = null;
  await loadDropoffs();   // 切楼层刷新交接区
  drawGrid();
  updateKPI();
});



if (refreshBtn){
  refreshBtn.addEventListener("click", async ()=>{
    // 刷新前先清空并重置 DB（demo 需求）
    const ok = confirm("确定要【清空数据库并重置】吗？\n（会删除 parking.db，所有记录清空）");
    if (!ok) return;

    try{
      const r = await fetch("/api/reset_db", { method:"POST" });
      const j = await r.json();
      if (!j.ok){
        log(j.msg || "重置数据库失败");
        return;
      }
      log(j.msg || "数据库已清空并重置");
      await refreshState();
    }catch(e){
      console.error(e);
      log("重置数据库请求失败");
    }
  });
}



if (reportBtn) reportBtn.addEventListener("click", async () => {
  const rng = reportRange.value;
  const data = await apiGet(`/api/report?range=${rng}`);
  if (!data.ok) { log("报表获取失败"); return; }
  reportBox.textContent = JSON.stringify(data.kpi, null, 2) + "\n\nhour_hist:\n" + JSON.stringify(data.hour_hist, null, 2);
  log("报表已刷新");
});

// static/app.js
if (fixBtn) fixBtn.addEventListener("click", async () => {
  let spot_id = fixSpotId.value.trim().toUpperCase();
  const status = (fixStatus.value || "").trim().toUpperCase();
  const reason = fixReason.value.trim();

  if (!spot_id) { log("请输入车位号"); return; }

  //  允许用户只输入 A-001 / B-023 这种，自动补 F{当前楼层}-
  const floor = parseInt(floorSelect.value, 10) || 1;
  if (!spot_id.startsWith("F")) {
    // 如果像 "A-001"
    if (/^[ABC]-\d{3}$/.test(spot_id)) {
      spot_id = `F${floor}-` + spot_id;
    }
  }

  const data = await apiPost("/api/admin/fix_spot", { spot_id, status, reason, floor });
  if (!data.ok) { log(data.msg); return; }
  log(data.msg);
  await refreshState();
});





function setRightCollapsed(collapsed){
  const layoutEl = document.querySelector(".layout");
  if (!layoutEl) return;

  layoutEl.classList.toggle("right-collapsed", !!collapsed);

  if (openRightFab) {
    openRightFab.classList.toggle("hidden", !collapsed);
  }
}


function openRightPanel(){
  setRightCollapsed(false);
}
function closeRightPanel(){
  setRightCollapsed(true);
}


// 顶部/右侧的“隐藏/展开”按钮
if (toggleRightBtn){
  toggleRightBtn.addEventListener("click", () => {
    const collapsed = layout && layout.classList.contains("right-collapsed");
    setRightCollapsed(!collapsed);
  });
}

// 右侧标题栏的“隐藏”按钮（你 UI 里那个）
if (hideRightBtn){
  hideRightBtn.addEventListener("click", () => setRightCollapsed(true));
}

// 浮动按钮：展开
if (openRightFab){
  openRightFab.addEventListener("click", () => setRightCollapsed(false));
}


// init
refreshState();
// setInterval(refreshAgvState, 150);
