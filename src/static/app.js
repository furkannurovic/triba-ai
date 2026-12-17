// The page keeps the game and asks the server about every move; it checks no rules itself.

const PLAYERS = {
  1: { name: "Plavi", color: "#2456c9" },
  2: { name: "Narandžasti", color: "#e06a0e" },
};
const INK = "#1b2a41";
const FADED = "#b3bdcb";
const GAME_OVER_COLOR = "#c6cfdb";
const MARGIN = 24;
const MAX_CELL = 56;

const canvas = document.getElementById("board");
const ctx = canvas.getContext("2d");

let game = { width: 6, height: 6, removed: [], moves: [] };
let state = null;    // the server's last answer about the game
let selected = [];   // points picked for the next move
let hover = null;    // point under the mouse
let cell = MAX_CELL; // distance between two neighbouring points, in CSS pixels
let busy = false;    // waiting for the server

function samePoint(a, b) {
  return a !== null && b !== null && a[0] === b[0] && a[1] === b[1];
}

function pointKey(p) {
  return p[0] + "," + p[1];
}

function toPixel(p) {
  return [MARGIN + p[0] * cell, MARGIN + p[1] * cell];
}

function playerColor() {
  return PLAYERS[state.to_move].color;
}

async function ask(url, body) {
  try {
    const response = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    return await response.json();
  } catch (error) {
    return { ok: false, reason: "Server ne odgovara. Da li je pokrenut?" };
  }
}

async function load(nextGame) {
  busy = true;
  const answer = await ask("/api/state", nextGame);
  busy = false;
  if (!answer.ok) {
    showMessage(answer.reason);
    return;
  }
  game = nextGame;
  state = answer;
  selected = [];
  showMessage("");
  resize();
}

async function tryMove(triangle) {
  busy = true;
  const answer = await ask("/api/move", { ...game, triangle });
  busy = false;
  selected = [];
  if (answer.ok) {
    game.moves.push(triangle);
    state = answer.state;
    showMessage("");
  } else {
    showMessage(answer.reason);
  }
  render();
}

function showMessage(text) {
  document.getElementById("message").textContent = text;
}

function showStatus() {
  const status = document.getElementById("status");
  let color = GAME_OVER_COLOR;
  if (state.game_over) {
    const loser = PLAYERS[state.to_move].name;
    const winner = PLAYERS[state.winner].name;
    status.textContent = `Kraj partije. ${loser} nema dozvoljenog poteza, pobijedio je ${winner}.`;
  } else {
    color = playerColor();
    status.innerHTML = `Na potezu: <span style="color: ${color}">${PLAYERS[state.to_move].name}</span>`;
  }
  document.documentElement.style.setProperty("--turn", color);
  document.getElementById("undo").disabled = game.moves.length === 0;
}

function resize() {
  const frame = document.getElementById("frame");
  const roomX = frame.clientWidth - 2 * MARGIN;
  const roomY = window.innerHeight * 0.7 - 2 * MARGIN;
  cell = Math.min(MAX_CELL, roomX / (game.width - 1), roomY / (game.height - 1));

  // Draw at the screen's real pixel density, so lines stay sharp.
  const ratio = window.devicePixelRatio || 1;
  const cssWidth = 2 * MARGIN + cell * (game.width - 1);
  const cssHeight = 2 * MARGIN + cell * (game.height - 1);
  canvas.style.width = cssWidth + "px";
  canvas.style.height = cssHeight + "px";
  canvas.width = Math.round(cssWidth * ratio);
  canvas.height = Math.round(cssHeight * ratio);
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
  render();
}

function render() {
  if (state === null) {
    return;
  }
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  drawTriangles();
  drawPoints();
  if (!state.game_over) {
    drawSelection();
  }
  showStatus();
}

function tracePath(points, closed) {
  ctx.beginPath();
  points.forEach((p, i) => {
    const [x, y] = toPixel(p);
    if (i === 0) {
      ctx.moveTo(x, y);
    } else {
      ctx.lineTo(x, y);
    }
  });
  if (closed) {
    ctx.closePath();
  }
}

function drawTriangles() {
  ctx.lineWidth = 2.5;
  ctx.lineJoin = "round";
  for (const triangle of state.triangles) {
    const color = PLAYERS[triangle.player].color;
    tracePath(triangle.points, true);
    ctx.globalAlpha = 0.14;
    ctx.fillStyle = color;
    ctx.fill();
    ctx.globalAlpha = 1;
    ctx.strokeStyle = color;
    ctx.stroke();
  }
}

function drawDot(p, radius, color) {
  const [x, y] = toPixel(p);
  ctx.beginPath();
  ctx.arc(x, y, radius, 0, 2 * Math.PI);
  ctx.fillStyle = color;
  ctx.fill();
}

function drawRing(p, radius, color) {
  const [x, y] = toPixel(p);
  ctx.beginPath();
  ctx.arc(x, y, radius, 0, 2 * Math.PI);
  ctx.lineWidth = 2;
  ctx.strokeStyle = color;
  ctx.stroke();
}

function drawPoints() {
  const blocked = new Set(state.blocked.map(pointKey));
  const removed = new Set(state.removed.map(pointKey));
  for (let y = 0; y < game.height; y++) {
    for (let x = 0; x < game.width; x++) {
      const p = [x, y];
      if (removed.has(pointKey(p))) {
        drawRing(p, 4, FADED);
      } else if (blocked.has(pointKey(p))) {
        drawDot(p, 2.5, FADED);
      } else {
        drawDot(p, 3.5, INK);
      }
    }
  }
}

function drawSelection() {
  const color = playerColor();
  const preview = selected.slice();
  if (hover !== null && !selected.some((p) => samePoint(p, hover)) && selected.length < 3) {
    preview.push(hover);
  }
  if (preview.length >= 2) {
    tracePath(preview, preview.length === 3);
    ctx.setLineDash([6, 5]);
    ctx.lineWidth = 2;
    ctx.strokeStyle = color;
    ctx.stroke();
    ctx.setLineDash([]);
  }
  if (hover !== null) {
    drawRing(hover, 8, FADED);
  }
  for (const p of selected) {
    drawRing(p, 8, color);
  }
}

// The nearest grid point to the mouse, or null outside the board.
function pointAt(event) {
  const box = canvas.getBoundingClientRect();
  const x = Math.round((event.clientX - box.left - MARGIN) / cell);
  const y = Math.round((event.clientY - box.top - MARGIN) / cell);
  if (x < 0 || y < 0 || x >= game.width || y >= game.height) {
    return null;
  }
  return [x, y];
}

canvas.addEventListener("click", (event) => {
  if (state === null || state.game_over || busy) {
    return;
  }
  const point = pointAt(event);
  if (point === null) {
    return;
  }
  const index = selected.findIndex((p) => samePoint(p, point));
  if (index >= 0) {
    selected.splice(index, 1);
  } else {
    selected.push(point);
  }
  render();
  if (selected.length === 3) {
    tryMove(selected.slice());
  }
});

canvas.addEventListener("mousemove", (event) => {
  const point = pointAt(event);
  if (!samePoint(point, hover)) {
    hover = point;
    render();
  }
});

canvas.addEventListener("mouseleave", () => {
  hover = null;
  render();
});

function clearSelection() {
  selected = [];
  showMessage("");
  render();
}

document.getElementById("clear").addEventListener("click", clearSelection);

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") {
    clearSelection();
  }
});

document.getElementById("undo").addEventListener("click", () => {
  if (game.moves.length > 0 && !busy) {
    load({ ...game, moves: game.moves.slice(0, -1) });
  }
});

document.getElementById("new-game").addEventListener("submit", (event) => {
  event.preventDefault();
  const width = Number(document.getElementById("width").value);
  const height = Number(document.getElementById("height").value);
  load({ width, height, removed: [], moves: [] });
});

window.addEventListener("resize", resize);

load(game);
