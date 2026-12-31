const titles = {
  assign: "nav_assign",
  speed: "nav_speed",
  perf: "nav_perf",
  light: "nav_light",
  calib: "nav_calib",
  power: "nav_power",
  dock: "nav_dock",
};

const BUTTON_KEYS = {
  left: "btn_left", right: "btn_right", middle: "btn_middle",
  "dpi-down": "btn_dpi_down", "dpi-up": "btn_dpi_up", "dpi-cycle": "btn_dpi_cycle",
  "scroll-up": "btn_scroll_up", "scroll-down": "btn_scroll_down",
  back: "btn_back", forward: "btn_forward", sniper: "btn_sniper",
  mute: "btn_mute", mb8: "btn_mb8", mb9: "btn_mb9", s3: "btn_s3", s4: "btn_s4",
};
const ACTION_KEYS = {
  0x2C: "space", 0x28: "enter", 0x29: "escape", 0x2B: "tab", 0x2A: "backspace", 0x4C: "delete_key",
  0x50: "arrow_left", 0x4F: "arrow_right", 0x52: "arrow_up", 0x51: "arrow_down",
  0x01F0: "left_click", 0x01F1: "right_click", 0x01F2: "middle_click", 0x01E3: "double_click",
  0x01E4: "back", 0x01E5: "forward", 0x01E6: "dpi_cycle", 0x01F3: "dpi_up", 0x01F4: "dpi_down",
  0x01E7: "sniper", 0x01E8: "scroll_up", 0x01E9: "scroll_down", 0x01C0: "rapid_toggle", 0x01C1: "rapid_hold",
  0x00FD: "speedshift", 0x00F4: "mute", 0x00F6: "vol_up", 0x00F5: "vol_down", 0x00F0: "play_pause",
  0x00F2: "next_track", 0x00F3: "prev_track", 0x006F: "f20", 0x0071: "f22", 0x0073: "f24", 0x01FF: "disable",
};
const GROUP_KEYS = {
  Tastenfunktion: "grp_keys", Mausfunktion: "grp_mouse", Makro: "grp_macro",
  Multimedia: "grp_media", Schnellzugriff: "grp_quick",
};
const LIGHT_KEYS = {
  0x00: "static", 0x01: "breathing", 0x02: "color_cycle", 0x03: "rainbow",
  0x04: "reactive", 0x05: "comet", 0x06: "battery_mode", 0xF0: "light_off",
};
const POWER_OFF_KEYS = { 0: "minute", 1: "minutes", 2: "minutes", 3: "minutes", 4: "minutes", 255: "never" };
const POWER_OFF_N = { 1: 2, 2: 3, 3: 5, 4: 10 };
const DOCK_KEYS = { 0: "dock_polling", 1: "dpi", 2: "profile_word", 3: "battery_word", 4: "smart_signal", 255: "off" };
const CHARGE_KEYS = { 0: "keep_light", 1: "battery_mode", 255: "off" };

function buttonLabel(btn) {
  if (!btn) return "";
  return t(BUTTON_KEYS[btn.id] || "") || btn.label;
}

const TOP_LEFT = ["left", "dpi-up", "dpi-down", "dpi-cycle"];
const TOP_RIGHT = ["right", "scroll-up", "middle", "scroll-down"];
const SIDE_LEFT = ["forward", "mb9", "sniper"];
const SIDE_RIGHT = ["back", "mb8", "mute"];
const HOTSPOTS = {
  top: {
    left: { x: 35.4, y: 24 },
    right: { x: 66.9, y: 24 },
    middle: { x: 50.2, y: 26 },
    "dpi-up": { x: 23.46, y: 18.28 },
    "dpi-down": { x: 23.66, y: 29.7 },
    "dpi-cycle": { x: 50.1, y: 42 },
    "scroll-up": { x: 50.2, y: 19.4 },
    "scroll-down": { x: 50.2, y: 32.6 },
  },
  side: {
    back: { x: 67.68, y: 29.64 },
    forward: { x: 54.17, y: 33.68 },
    sniper: { x: 50.27, y: 65.81 },
    mute: { x: 63.60, y: 70.41 },
    mb8: { x: 67.98, y: 51.58 },
    mb9: { x: 58.51, y: 50.62 },
  },
};
const POLL = [125, 250, 500, 1000];
const DEBOUNCE = [0, 4, 8, 12, 16, 20, 24, 28, 32];
const EFFECT_ICONS = {
  0x00: "●",
  0x01: "◐",
  0x02: "◉",
  0x03: "☁",
  0x04: "⚡",
  0x05: "☄",
  0x06: "▮",
  0xF0: "○",
};

let state = null;
let page = "assign";
let view = "top";
let selectedButton = null;
let selectedStage = 0;
let selectedGroup = null;
let lightTab = "one";
let lightZone = 1;
let saveTimer = 0;
let applying = false;
let pendingSpeed = null;

const $ = (id) => document.getElementById(id);

function banner(text, ok = false) {
  const el = $("banner");
  el.hidden = !text;
  el.textContent = text || "";
  el.classList.toggle("ok", ok);
}

function hex(color) {
  return "#" + color.map((n) => n.toString(16).padStart(2, "0")).join("");
}

function rgb(value) {
  return [1, 3, 5].map((i) => parseInt(value.slice(i, i + 2), 16));
}

function fillSelect(select, options, current) {
  select.innerHTML = "";
  for (const opt of options) {
    const el = document.createElement("option");
    el.value = String(opt.value);
    el.textContent = opt.label;
    select.appendChild(el);
  }
  select.value = String(current);
}

function allButtons() {
  return [...(state.buttons || []), ...(state.extra_buttons || [])];
}

function buttonById(id) {
  return allButtons().find((btn) => btn.id === id);
}

function callHtml(btn) {
  if (!btn) return "";
  return `<button type="button" class="call${selectedButton === btn.id ? " active" : ""}" data-btn="${btn.id}" aria-pressed="${selectedButton === btn.id}">
    <small>${btn.short}</small><strong>${actionLabel(btn.action)}</strong>
  </button>`;
}

function hotspotHtml(id) {
  const pos = (HOTSPOTS[view] || {})[id];
  const btn = buttonById(id);
  if (!pos || !btn) return "";
  const active = selectedButton === id ? " active" : "";
  return `<button type="button" class="hotspot${active}" data-btn="${id}" data-x="${pos.x}" data-y="${pos.y}" style="left:${pos.x}%;top:${pos.y}%" aria-label="${btn.short} ${buttonLabel(btn)}" aria-pressed="${selectedButton === id}"></button>`;
}

function placeHotspots(board) {
  const stage = board.querySelector(".mouse-stage");
  const img = stage && stage.querySelector("img");
  if (!stage || !img) return;
  const stageBox = stage.getBoundingClientRect();
  const imgBox = img.getBoundingClientRect();
  if (imgBox.width < 8 || imgBox.height < 8) return;
  stage.querySelectorAll(".hotspot[data-btn]").forEach((spot) => {
    const x = imgBox.left - stageBox.left + (imgBox.width * Number(spot.dataset.x)) / 100;
    const y = imgBox.top - stageBox.top + (imgBox.height * Number(spot.dataset.y)) / 100;
    spot.style.left = `${x}px`;
    spot.style.top = `${y}px`;
  });
}

function syncBoard(board) {
  placeHotspots(board);
  drawLeaders(board);
}

function drawLeaders(board) {
  const svg = board.querySelector(".leaders");
  if (!svg) return;
  const box = board.getBoundingClientRect();
  if (box.width < 8 || box.height < 8) return;
  svg.setAttribute("viewBox", `0 0 ${box.width} ${box.height}`);
  const parts = [];
  board.querySelectorAll(".call[data-btn]").forEach((call) => {
    const spot = board.querySelector(`.hotspot[data-btn="${call.dataset.btn}"]`);
    if (!spot) return;
    const callBox = call.getBoundingClientRect();
    const spotBox = spot.getBoundingClientRect();
    const leftSide = !!call.closest(".call-col.left");
    const x1 = (leftSide ? callBox.right : callBox.left) - box.left;
    const y1 = callBox.top + callBox.height / 2 - box.top;
    const x2 = spotBox.left + spotBox.width / 2 - box.left;
    const y2 = spotBox.top + spotBox.height / 2 - box.top;
    const mid = leftSide ? Math.min(x2 - 10, x1 + 28) : Math.max(x2 + 10, x1 - 28);
    const active = selectedButton === call.dataset.btn ? " active" : "";
    parts.push(`<path class="leader${active}" d="M${x1.toFixed(1)} ${y1.toFixed(1)} H${mid.toFixed(1)} L${x2.toFixed(1)} ${y2.toFixed(1)}"></path>`);
    parts.push(`<circle class="leader-dot${active}" cx="${x2.toFixed(1)}" cy="${y2.toFixed(1)}" r="${active ? 4.5 : 3}"></circle>`);
  });
  svg.innerHTML = parts.join("");
}

function renderBoard(target, interactive, mode = "assign") {
  const el = $(target);
  const idsLeft = view === "side" ? SIDE_LEFT : TOP_LEFT;
  const idsRight = view === "side" ? SIDE_RIGHT : TOP_RIGHT;
  const ids = [...idsLeft, ...idsRight];
  const img = view === "side" ? "/img/mouse-side.png?v=profile" : "/img/mouse-light.svg";
  const current = buttonById(selectedButton);
  const pick = current && ids.includes(current.id)
    ? `${current.short} · ${buttonLabel(current)}`
    : t("pick_button");
  el.innerHTML = `
    <svg class="leaders" aria-hidden="true"></svg>
    <div class="call-col left">${idsLeft.map((id) => callHtml(buttonById(id))).join("")}</div>
    <div class="mouse-center">
      <div class="mouse-stage ${view}">
        <img src="${img}" alt="ROG Spatha X 65K">
        ${ids.map((id) => hotspotHtml(id)).join("")}
      </div>
      <button type="button" class="view-switch">${view === "side" ? t("view_top") : t("view_side")}</button>
      <p class="mouse-pick">${pick}</p>
    </div>
    <div class="call-col right">${idsRight.map((id) => callHtml(buttonById(id))).join("")}</div>`;
  const redraw = () => syncBoard(el);
  el.querySelector("img").addEventListener("load", redraw);
  requestAnimationFrame(redraw);
  el.querySelector(".view-switch").addEventListener("click", () => {
    view = view === "side" ? "top" : "side";
    render();
  });
  if (!interactive) return;
  el.querySelectorAll("[data-btn]").forEach((node) => {
    node.addEventListener("click", () => {
      if (mode === "speed") {
        pendingSpeed = node.dataset.btn;
        selectedButton = pendingSpeed;
      } else {
        selectedButton = node.dataset.btn;
      }
      render();
    });
  });
}

function currentButton() {
  return buttonById(selectedButton);
}

function renderFunctions() {
  const panels = $("assign-panels");
  panels.hidden = !selectedButton;
  const groups = $("fn-groups");
  groups.innerHTML = "";
  const current = currentButton();
  for (const group of state.actions) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.textContent = t(GROUP_KEYS[group.group] || "") || group.group;
    btn.disabled = !current || current.readonly;
    btn.classList.toggle("active", selectedGroup === group.group);
    btn.addEventListener("click", () => {
      selectedGroup = group.group;
      renderFunctions();
    });
    groups.appendChild(btn);
  }
  const disable = document.createElement("button");
  disable.type = "button";
  disable.textContent = t("disable");
  disable.disabled = !current || current.readonly;
  disable.addEventListener("click", () => assignAction(0x01FF));
  groups.appendChild(disable);

  const detail = $("fn-detail");
  if (!current) {
    detail.className = "fn-detail";
    detail.textContent = t("pick_button_edit");
    return;
  }
  detail.className = "fn-detail ready";
  if (current.readonly) {
    detail.innerHTML = `<strong>${buttonLabel(current)}</strong><p>${actionLabel(current.action)}</p><p>${t("readonly_button")}</p>`;
    return;
  }
  const group = state.actions.find((item) => item.group === selectedGroup);
  if (!group) {
    detail.innerHTML = `<strong>${current.short} · ${buttonLabel(current)}</strong><p>${t("current", { label: actionLabel(current.action) })}</p>`;
    return;
  }
  if (group.group === "Makro") {
    renderMacroDetail(detail, current);
    return;
  }
  if (!group.items.length) {
    detail.innerHTML = `<strong>${t(GROUP_KEYS[group.group] || "") || group.group}</strong><p>${t("no_items")}</p>`;
    return;
  }
  const select = document.createElement("select");
  for (const item of group.items) {
    const opt = document.createElement("option");
    opt.value = String(item.code);
    opt.textContent = actionLabel(item.code);
    select.appendChild(opt);
  }
  select.value = String(current.action);
  select.addEventListener("change", () => assignAction(Number(select.value)));
  detail.innerHTML = `<strong>${current.short} · ${buttonLabel(current)}</strong><p>${t("current", { label: actionLabel(current.action) })}</p>`;
  detail.appendChild(select);
}

function renderMacroDetail(detail, current) {
  const macros = state.macros || [];
  detail.innerHTML = "";
  const head = document.createElement("strong");
  head.textContent = `${current.short} · ${buttonLabel(current)}`;
  const now = document.createElement("p");
  now.textContent = t("current", { label: actionLabel(current.action) });
  const hint = document.createElement("p");
  hint.className = "hint";
  hint.textContent = t("macro_hint");
  detail.append(head, now, hint);

  if (macros.length) {
    const select = document.createElement("select");
    const empty = document.createElement("option");
    empty.value = "";
    empty.textContent = t("macro_pick");
    select.appendChild(empty);
    for (const macro of macros) {
      const opt = document.createElement("option");
      opt.value = String(macro.code);
      opt.textContent = macro.name;
      select.appendChild(opt);
    }
    if (macros.some((macro) => macro.code === current.action)) select.value = String(current.action);
    select.addEventListener("change", () => {
      if (select.value) assignAction(Number(select.value));
    });
    detail.appendChild(select);
  }

  const list = document.createElement("div");
  list.className = "macro-list";
  macros.forEach((macro, index) => {
    const row = document.createElement("div");
    row.className = "macro-card";
    const name = document.createElement("input");
    name.value = macro.name;
    name.maxLength = 40;
    const lines = document.createElement("textarea");
    lines.rows = 4;
    lines.value = (macro.lines || []).join("\n");
    const save = document.createElement("button");
    save.type = "button";
    save.textContent = t("save");
    save.addEventListener("click", () => {
      const next = macros.map((item, itemIndex) => itemIndex === index ? {
        name: name.value,
        lines: lines.value.split("\n"),
      } : { name: item.name, lines: item.lines });
      saveMacros(next);
    });
    const assign = document.createElement("button");
    assign.type = "button";
    assign.textContent = t("assign_this");
    assign.addEventListener("click", () => assignAction(macro.code));
    const remove = document.createElement("button");
    remove.type = "button";
    remove.textContent = t("delete");
    remove.addEventListener("click", () => {
      saveMacros(macros.filter((_, itemIndex) => itemIndex !== index).map((item) => ({
        name: item.name,
        lines: item.lines,
      })));
    });
    row.append(name, lines, save, assign, remove);
    list.appendChild(row);
  });
  detail.appendChild(list);

  const add = document.createElement("button");
  add.type = "button";
  add.textContent = t("macro_add");
  add.disabled = macros.length >= 6;
  add.addEventListener("click", () => {
    saveMacros([
      ...macros.map((item) => ({ name: item.name, lines: item.lines })),
      { name: t("macro_name", { n: macros.length + 1 }), lines: ["ctrl+c"] },
    ]);
  });
  detail.appendChild(add);
}

async function saveMacros(macros) {
  try {
    const res = await fetch("/api/macros", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ macros }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || t("macro_save_fail"));
    state.macros = data.macros;
    const group = state.actions.find((item) => item.group === "Makro");
    if (group) group.items = data.macros.map((macro) => ({ code: macro.code, label: macro.name }));
    renderFunctions();
    banner(t("macro_saved"), true);
  } catch (err) {
    banner(String(err));
  }
}

function assignAction(code) {
  const current = currentButton();
  if (!current || current.readonly) return;
  current.action = code;
  current.action_label = actionLabel(code);
  render();
  queueSave();
}

function actionLabel(code) {
  if (ACTION_KEYS[code]) return t(ACTION_KEYS[code]);
  if (!state) return `0x${Number(code).toString(16)}`;
  for (const group of state.actions) {
    for (const item of group.items) {
      if (item.code === code) return item.label;
    }
  }
  return `0x${Number(code).toString(16)}`;
}

function renderDpi() {
  const cards = $("dpi-cards");
  cards.innerHTML = "";
  state.dpi_x.forEach((dpi, i) => {
    const card = document.createElement("button");
    card.type = "button";
    card.className = "dpi-card" + (selectedStage === i ? " active" : "");
    card.innerHTML = `<strong>DPI ${i + 1}</strong>
      <div class="xy"><span>X</span><b>${state.dpi_x[i]}</b></div>
      <div class="xy"><span>Y</span><b>${state.dpi_y[i]}</b></div>
      <i style="background:${hex(state.dpi_colors[i])}"></i>`;
    card.addEventListener("click", () => {
      selectedStage = i;
      renderDpi();
    });
    cards.appendChild(card);
  });
  $("dpi-x").value = state.dpi_x[selectedStage];
  $("dpi-x-num").value = state.dpi_x[selectedStage];
  $("dpi-y").value = state.dpi_y[selectedStage];
  $("dpi-y-num").value = state.dpi_y[selectedStage];
  $("dpi-legend").innerHTML = state.dpi_x.map((dpi, i) =>
    `<div class="dpi-card${state.active_stage === i ? " active" : ""}">DPI ${i + 1}: ${dpi}</div>`
  ).join("");
}

function currentLight() {
  const zone = lightTab === "multi" ? 0 : lightZone;
  return state.lighting[zone];
}

function renderLight() {
  const current = currentLight();
  const list = $("effect-list");
  const multi = lightTab === "multi";
  list.hidden = multi;
  $("partition-box").hidden = !multi;
  $("effect-select-row").hidden = !multi;
  $("effect-modify").hidden = multi;
  list.innerHTML = "";
  const select = $("light-effect-select");
  select.innerHTML = "";
  for (const mode of state.light_modes) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.innerHTML = `<i>${EFFECT_ICONS[mode.value] || "●"}</i>${t(LIGHT_KEYS[mode.value] || "") || mode.label}`;
    btn.classList.toggle("active", mode.value === current.mode);
    btn.addEventListener("click", () => applyLight({ mode: mode.value }));
    list.appendChild(btn);
    const opt = document.createElement("option");
    opt.value = String(mode.value);
    opt.textContent = t(LIGHT_KEYS[mode.value] || "") || mode.label;
    select.appendChild(opt);
  }
  select.value = String(current.mode);
  $("light-effect-name").hidden = multi;
  $("light-effect-name").textContent = t(LIGHT_KEYS[current.mode] || "") || ((state.light_modes.find((m) => m.value === current.mode) || {}).label || "");
  $("brightness").value = current.brightness;
  $("brightness-val").textContent = `${current.brightness}%`;
  $("light-color").value = hex(current.color);
  $("light-speed").value = current.speed || 1;
  $("speed-val").textContent = String(current.speed || 1);
  $("color-row").hidden = [0x02, 0x03, 0x06, 0xF0].includes(current.mode);
  $("speed-row").hidden = current.mode !== 0x03;
  document.querySelectorAll("[data-zonepick]").forEach((btn) => {
    btn.classList.toggle("active", !multi && Number(btn.dataset.zonepick) === lightZone);
    btn.disabled = multi;
  });
  const paint = (id, zoneIndex) => {
    const item = state.lighting[zoneIndex];
    const el = $(id);
    el.style.background = hex(item.color[0] || item.color[1] || item.color[2] ? item.color : [255, 0, 0]);
    el.style.opacity = item.mode === 0xF0 ? "0.1" : String(Math.max(0.25, item.brightness / 100));
  };
  paint("glow-logo", 0);
  paint("glow-wheel", 1);
  paint("glow-side", 2);
}

function applyLight(partial) {
  const zone = lightTab === "multi" ? 3 : lightZone;
  const current = currentLight();
  const next = {
    zone,
    mode: partial.mode ?? current.mode,
    brightness: partial.brightness ?? current.brightness,
    color: partial.color ?? current.color,
    speed: partial.speed ?? current.speed ?? 1,
  };
  const targets = zone === 3 ? [0, 1, 2] : [zone];
  for (const i of targets) state.lighting[i] = { ...state.lighting[i], ...next, zone: i };
  renderLight();
  queueSave({ lighting: next });
}

function renderPads() {
  const calib = state && state.calibration ? state.calibration : { pads: [], material: 255, mode: 255 };
  const preset = calib.mode === 0;
  const pads = [{ value: 255, label: t("standard"), image: "" }, ...(calib.pads || [])];
  $("pad-grid").innerHTML = pads.map((pad) => {
    const active = preset && pad.value === calib.material;
    return `<button type="button" class="pad${active ? " active" : ""}" data-pad="${pad.value}" ${preset ? "" : "disabled"}>${pad.image ? `<img src="${pad.image}" alt="${pad.label}">` : pad.label}</button>`;
  }).join("");
  $("pad-grid").querySelectorAll("[data-pad]").forEach((node) => {
    node.addEventListener("click", () => {
      if (state.calibration.mode !== 0) return;
      const value = Number(node.dataset.pad);
      const pad = (state.calibration.pads || []).find((item) => item.value === value);
      state.calibration.mode = 0;
      state.calibration.material = value;
      state.calibration.k_value = pad ? pad.k_low : [0, 0, 0];
      renderPads();
      queueSave({ calibration: { mode: 0, material: value, k_value: state.calibration.k_value } });
    });
  });
  $("debounce-ticks").innerHTML = DEBOUNCE.map((n) => `<span>${n}</span>`).join("");
}

function renderCalib() {
  const calib = state.calibration;
  $("cal-preset").checked = calib.mode === 0;
  $("glass-off").checked = !calib.glass;
  $("glass-on").checked = !!calib.glass;
  $("lod-asym").checked = calib.mode === 255 && calib.lod_mode === 1;
  $("lod-manual").checked = calib.mode === 255 && calib.lod_mode === 2;
  $("lift-dist").value = String(Math.max(1, calib.lift || 1));
  $("drop-dist").value = String(Math.max(1, calib.drop || 1));
  $("lift-val").textContent = $("lift-dist").value;
  $("drop-val").textContent = $("drop-dist").value;
  $("liftoff").value = String(calib.normal_lod || 0);
  renderPads();
}

function renderPower() {
  $("power-batt").textContent = `${state.battery ?? "—"}%`;
  $("power-bar").style.width = `${state.battery ?? 0}%`;
  if (state.charging) {
    $("power-charge").textContent = t("charging");
  } else if (state.remaining_min != null && state.remaining_max != null) {
    $("power-charge").textContent = t("remaining", { min: state.remaining_min, max: state.remaining_max });
  } else {
    $("power-charge").textContent = t("remaining_unknown");
  }
  fillSelect($("power-off"), (state.power_off_options || []).map((opt) => ({
    value: opt.value,
    label: POWER_OFF_KEYS[opt.value] === "minutes"
      ? t("minutes", { n: POWER_OFF_N[opt.value] })
      : t(POWER_OFF_KEYS[opt.value] || "") || opt.label,
  })), state.power_off);
  fillSelect($("low-battery"), [10, 15, 20, 25, 30].map((n) => ({ value: n, label: `${n}%` })), state.low_battery);
  fillSelect($("charge-light"), (state.charging_lighting_options || []).map((opt) => ({
    value: opt.value,
    label: t(CHARGE_KEYS[opt.value] || "") || opt.label,
  })), state.charging_lighting);
  fillSelect($("motion-dim"), [
    { value: 0, label: t("off") },
    { value: 25, label: "25%" },
    { value: 50, label: "50%" },
    { value: 75, label: "75%" },
  ], state.motion_dim.enabled ? state.motion_dim.brightness : 0);
  $("smart-battery").classList.toggle("on", !!state.smart_battery.enabled);
  $("smart-battery").querySelector("em").textContent = state.smart_battery.enabled ? "ON" : "OFF";
  $("smart-polling").disabled = !state.smart_battery.enabled;
  $("smart-polling").value = String(state.smart_battery.polling_index || 0);
  $("full-charge").classList.toggle("on", !!state.full_charge_effect);
  $("full-charge").querySelector("em").textContent = state.full_charge_effect ? "ON" : "OFF";
}

function renderDock() {
  const dockOptions = (state.dock.options || []).map((opt) => ({
    value: opt.value,
    label: t(DOCK_KEYS[opt.value] || "") || opt.label,
  }));
  fillSelect($("dock-persistent"), dockOptions, state.dock.persistent);
  fillSelect($("dock-triggered"), dockOptions, state.dock.triggered);
  document.querySelectorAll("#signal-meter [data-signal]").forEach((el) => {
    el.classList.toggle("active", el.dataset.signal === state.signal);
  });
  const order = ["poor", "average", "good", "excellent"];
  const idx = Math.max(0, order.indexOf(state.signal));
  $("signal-meter").style.setProperty("--signal", `${((idx + 1) / order.length) * 100}%`);
}

function render() {
  if (!state || !state.connected) {
    $("conn").textContent = t("disconnected");
    $("batt-label").textContent = t("battery_empty");
    $("dpi-badge").textContent = "— DPI";
    banner(t("not_connected_check"));
    return;
  }
  banner("");
  $("conn").textContent = state.charging ? t("connected_charging") : t("connected_local");
  $("fw").textContent = t("firmware", { fw: state.firmware || "—" });
  $("batt-label").textContent = t("battery_pct", { pct: state.battery ?? "—" });
  $("dpi-badge").textContent = state.current_dpi ? `${state.current_dpi} DPI` : "— DPI";
  fillSelect($("profile"), [0, 1, 2, 3, 4].map((n) => ({ value: n, label: t("profile_n", { n: n + 1 }) })), state.profile);
  $("snap-off").classList.toggle("active", !state.angle_snapping);
  $("snap-on").classList.toggle("active", !!state.angle_snapping);
  $("motion").classList.toggle("on", !!state.motion_sync);
  $("motion").querySelector("em").textContent = state.motion_sync ? "ON" : "OFF";
  $("angle").value = state.angle || 0;
  $("angle-val").textContent = String(state.angle || 0);
  $("angle-now").textContent = t("angle_now", { deg: state.angle || 0 });
  $("polling").value = String(Math.max(0, POLL.indexOf(state.polling)));
  $("debounce").value = String(Math.max(0, DEBOUNCE.indexOf(state.debounce)));
  renderBoard("assign-board", true);
  renderBoard("speed-board", false);
  renderBoard("speed-modal-board", true, "speed");
  renderFunctions();
  renderDpi();
  renderLight();
  renderCalib();
  renderPower();
  renderDock();
}

function collect(extra = {}) {
  return {
    profile: Number($("profile").value),
    dpi: state.dpi_x,
    dpi_x: state.dpi_x,
    dpi_y: state.dpi_y,
    dpi_colors: state.dpi_colors,
    polling: state.polling,
    angle_snapping: state.angle_snapping,
    angle: state.angle || 0,
    debounce: state.debounce,
    motion_sync: state.motion_sync,
    power_off: Number($("power-off").value || state.power_off),
    low_battery: Number($("low-battery").value || state.low_battery),
    ...(extra.power ? {
      full_charge_effect: !!state.full_charge_effect,
      charging_lighting: Number($("charge-light").value || state.charging_lighting),
    } : {}),
    ...(extra.motion_dim ? { motion_dim: state.motion_dim } : {}),
    ...(extra.smart_battery ? { smart_battery: state.smart_battery } : {}),
    ...(extra.dock ? { dock: { persistent: state.dock.persistent, triggered: state.dock.triggered } } : {}),
    ...(extra.lighting ? { lighting: extra.lighting } : {}),
    ...(extra.calibration ? { calibration: { ...state.calibration, ...extra.calibration } } : {}),
    ...(extra.manual_calibration ? { manual_calibration: true } : {}),
    bindings: state.buttons.filter((btn) => btn.source != null).map((btn) => ({
      source: btn.source,
      action: btn.action,
    })),
  };
}

function queueSave(extra = {}) {
  clearTimeout(saveTimer);
  saveTimer = setTimeout(() => save(extra), 280);
}

async function save(extra = {}) {
  if (!state || !state.connected || applying) return;
  applying = true;
  try {
    const res = await fetch("/api/apply", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(collect(extra)),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || t("save_fail"));
    state = data;
    render();
    banner(t("saved"), true);
  } catch (err) {
    banner(String(err));
  } finally {
    applying = false;
  }
}

async function load() {
  let last = null;
  for (let i = 0; i < 4; i += 1) {
    const res = await fetch("/api/status");
    last = await res.json();
    if (last.connected) break;
    await new Promise((resolve) => setTimeout(resolve, 400));
  }
  state = last;
  if (state && state.connected) {
    selectedStage = state.active_stage;
    lightTab = state.lighting_zoned ? "one" : "multi";
    document.querySelectorAll("[data-lighttab]").forEach((el) => {
      el.classList.toggle("active", el.dataset.lighttab === lightTab);
    });
  }
  render();
}

function showPage(name) {
  if (name === "speed") {
    $("speed-modal").hidden = false;
    page = "assign";
    name = "assign";
  } else {
    $("speed-modal").hidden = true;
  }
  page = name;
  document.querySelectorAll("aside nav button[data-page]").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.page === name || (name === "assign" && btn.dataset.page === "speed" && !$("speed-modal").hidden));
  });
  document.querySelectorAll(".page").forEach((el) => el.classList.toggle("active", el.id === `page-${name}`));
  $("title").textContent = t(titles[name] || "nav_assign");
}

document.querySelectorAll("aside nav button[data-page]").forEach((btn) => {
  btn.addEventListener("click", () => showPage(btn.dataset.page));
});

document.querySelectorAll("[data-perf]").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll("[data-perf]").forEach((el) => el.classList.toggle("active", el === btn));
    $("perf-sense").hidden = btn.dataset.perf !== "sense";
    $("perf-change").hidden = btn.dataset.perf !== "change";
  });
});

document.querySelectorAll("[data-lighttab]").forEach((btn) => {
  btn.addEventListener("click", () => {
    lightTab = btn.dataset.lighttab;
    if (lightTab === "one" && lightZone === 3) lightZone = 1;
    document.querySelectorAll("[data-lighttab]").forEach((el) => el.classList.toggle("active", el.dataset.lighttab === btn.dataset.lighttab));
    renderLight();
  });
});

document.querySelectorAll("[data-zonepick]").forEach((btn) => {
  btn.addEventListener("click", () => {
    if (lightTab === "multi") return;
    lightZone = Number(btn.dataset.zonepick);
    renderLight();
  });
});

$("dpi-x").addEventListener("input", () => {
  const value = Number($("dpi-x").value);
  $("dpi-x-num").value = value;
  state.dpi_x[selectedStage] = value;
  if ($("dpi-link").checked) {
    state.dpi_y[selectedStage] = value;
    $("dpi-y").value = value;
    $("dpi-y-num").value = value;
  }
  renderDpi();
  queueSave();
});
$("dpi-y").addEventListener("input", () => {
  const value = Number($("dpi-y").value);
  $("dpi-y-num").value = value;
  state.dpi_y[selectedStage] = value;
  if ($("dpi-link").checked) {
    state.dpi_x[selectedStage] = value;
    $("dpi-x").value = value;
    $("dpi-x-num").value = value;
  }
  renderDpi();
  queueSave();
});
$("dpi-x-num").addEventListener("change", () => {
  $("dpi-x").value = $("dpi-x-num").value;
  $("dpi-x").dispatchEvent(new Event("input"));
});
$("dpi-y-num").addEventListener("change", () => {
  $("dpi-y").value = $("dpi-y-num").value;
  $("dpi-y").dispatchEvent(new Event("input"));
});
$("snap-off").addEventListener("click", () => { state.angle_snapping = false; render(); queueSave(); });
$("snap-on").addEventListener("click", () => { state.angle_snapping = true; render(); queueSave(); });
$("motion").addEventListener("click", () => {
  state.motion_sync = !state.motion_sync;
  render();
  queueSave();
});
$("polling").addEventListener("change", () => {
  state.polling = POLL[Number($("polling").value)];
  queueSave();
});
$("debounce").addEventListener("change", () => {
  state.debounce = DEBOUNCE[Number($("debounce").value)];
  queueSave();
});
$("angle").addEventListener("change", () => {
  state.angle = Number($("angle").value);
  $("angle-val").textContent = String(state.angle);
  $("angle-now").textContent = t("angle_now", { deg: state.angle });
  queueSave();
});
$("profile").addEventListener("change", () => queueSave());
$("power-off").addEventListener("change", () => queueSave());
$("low-battery").addEventListener("change", () => queueSave());
$("charge-light").addEventListener("change", () => {
  state.charging_lighting = Number($("charge-light").value);
  queueSave({ power: true });
});
$("motion-dim").addEventListener("change", () => {
  const value = Number($("motion-dim").value);
  state.motion_dim = { enabled: value > 0, brightness: value || state.motion_dim.brightness || 50 };
  queueSave({ motion_dim: true });
});
$("smart-battery").addEventListener("click", () => {
  state.smart_battery.enabled = !state.smart_battery.enabled;
  renderPower();
  queueSave({ smart_battery: true });
});
$("smart-polling").addEventListener("change", () => {
  state.smart_battery.polling_index = Number($("smart-polling").value);
  queueSave({ smart_battery: true });
});
$("full-charge").addEventListener("click", () => {
  state.full_charge_effect = !state.full_charge_effect;
  renderPower();
  queueSave({ power: true });
});
$("dock-persistent").addEventListener("change", () => {
  state.dock.persistent = Number($("dock-persistent").value);
  queueSave({ dock: true });
});
$("dock-triggered").addEventListener("change", () => {
  state.dock.triggered = Number($("dock-triggered").value);
  queueSave({ dock: true });
});
$("cal-preset").addEventListener("change", () => {
  if (!$("cal-preset").checked) return;
  state.calibration.mode = 0;
  renderCalib();
  queueSave({ calibration: { mode: 0, material: state.calibration.material, k_value: state.calibration.k_value } });
});
$("glass-off").addEventListener("change", () => {
  state.calibration.glass = false;
  queueSave({ calibration: { glass: false } });
});
$("glass-on").addEventListener("change", () => {
  state.calibration.glass = true;
  queueSave({ calibration: { glass: true } });
});
$("lod-asym").addEventListener("change", () => {
  state.calibration.mode = 255;
  state.calibration.lod_mode = 1;
  renderCalib();
  queueSave({ calibration: { mode: 255, lod_mode: 1, lift: state.calibration.lift, drop: state.calibration.drop } });
});
$("lod-manual").addEventListener("change", () => {
  state.calibration.mode = 255;
  state.calibration.lod_mode = 2;
  renderCalib();
  queueSave({ calibration: { mode: 255, lod_mode: 2 } });
});
$("lift-dist").addEventListener("change", () => {
  state.calibration.lift = Number($("lift-dist").value);
  $("lift-val").textContent = String(state.calibration.lift);
  queueSave({ calibration: { lod_mode: 1, lift: state.calibration.lift, drop: state.calibration.drop } });
});
$("drop-dist").addEventListener("change", () => {
  state.calibration.drop = Number($("drop-dist").value);
  $("drop-val").textContent = String(state.calibration.drop);
  queueSave({ calibration: { lod_mode: 1, lift: state.calibration.lift, drop: state.calibration.drop } });
});
$("liftoff").addEventListener("change", () => {
  state.calibration.normal_lod = Number($("liftoff").value);
  queueSave({ calibration: { normal_lod: state.calibration.normal_lod } });
});
$("calib-start").addEventListener("click", () => queueSave({ manual_calibration: true }));
$("calib-reset").addEventListener("click", () => load().catch((err) => banner(String(err))));
$("brightness").addEventListener("input", () => applyLight({ brightness: Number($("brightness").value) }));
$("light-color").addEventListener("input", () => applyLight({ color: rgb($("light-color").value) }));
$("light-speed").addEventListener("input", () => applyLight({ speed: Number($("light-speed").value) }));
$("light-effect-select").addEventListener("change", () => applyLight({ mode: Number($("light-effect-select").value) }));
$("reload").addEventListener("click", () => load().catch((err) => banner(String(err))));
$("adv-toggle").addEventListener("click", () => {
  const on = !$("adv-toggle").classList.contains("on");
  $("adv-toggle").classList.toggle("on", on);
  $("adv-toggle").setAttribute("aria-pressed", String(on));
  $("adv-toggle").querySelector("em").textContent = on ? "ON" : "OFF";
  document.querySelectorAll("nav button.sub, nav button[data-page='calib']").forEach((btn) => {
    btn.hidden = !on;
  });
});
$("speed-cancel").addEventListener("click", () => {
  pendingSpeed = null;
  $("speed-modal").hidden = true;
});
$("speed-ok").addEventListener("click", () => {
  if (pendingSpeed) {
    selectedButton = pendingSpeed;
    assignAction(0x00FD);
  }
  pendingSpeed = null;
  $("speed-modal").hidden = true;
});

const boardObserver = new ResizeObserver(() => {
  document.querySelectorAll(".mouse-board").forEach((board) => syncBoard(board));
});
document.querySelectorAll(".mouse-board").forEach((board) => boardObserver.observe(board));
window.addEventListener("resize", () => {
  document.querySelectorAll(".mouse-board").forEach((board) => syncBoard(board));
});

$("language").addEventListener("change", () => {
  setLanguage($("language").value).catch((err) => banner(String(err)));
});
setInterval(syncLanguage, 2000);

loadLanguage()
  .then(() => {
    showPage("assign");
    return load();
  })
  .catch((err) => banner(String(err)));
