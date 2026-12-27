// The page keeps the game and asks the server about every move; it checks no rules itself.

const MARGIN = 36;
const MAX_CELL = 96;
const REPLY_DELAY = 300;  // ms before the computer answers a human move
const WATCH_DELAY = 700;  // ms between moves when the computer plays both sides
const EMPTY_STATE = { triangles: [], blocked: [], removed: [], to_move: 1, game_over: false, winner: null };

const canvas = document.getElementById("board");
const ctx = canvas.getContext("2d");
const widthInput = document.getElementById("width");
const heightInput = document.getElementById("height");

let game = { width: 8, height: 8, removed: [], moves: [] };
let state = EMPTY_STATE; // the server's last answer about the shown position
let selected = [];       // points picked for the next move
let hover = null;        // point under the mouse
let cell = MAX_CELL;     // distance between two neighbouring points, in CSS pixels
let shown = 0;           // moves on the board; fewer than all while replaying a game
let pending = null;      // "load", "move", "step" or "ai" while waiting for the server
let requestNo = 0;       // answers to older requests are ignored
let editing = false;
let paused = false;
let computerTimer = null;
let rejected = null;     // triangle of the last refused move
let errorText = "";
let noteText = "";

function samePoint(a, b) {
  return a !== null && b !== null && a[0] === b[0] && a[1] === b[1];
}

function pointKey(p) {
  return p[0] + "," + p[1];
}

function toPixel(p) {
  return [MARGIN + p[0] * cell, MARGIN + p[1] * cell];
}

function replaying() {
  return shown < game.moves.length;
}

function chosen(name) {
  return document.querySelector(`input[name="${name}"]:checked`).value;
}

function computerPlays(player) {
  const mode = chosen("mode");
  if (mode === "ai-ai") {
    return true;
  }
  return mode === "human-ai" && player !== Number(chosen("side"));
}

// May the human pick a move on the board right now?
function canPlay() {
  return !editing && !replaying() && !state.game_over && pending === null && !computerPlays(state.to_move);
}

async function ask(url, body) {
  let response;
  try {
    response = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
  } catch (error) {
    return { ok: false, reason: "Server ne odgovara. Da li je pokrenut?" };
  }
  try {
    return await response.json();
  } catch (error) {
    return { ok: false, reason: "Server nije poslao ispravan odgovor." };
  }
}

// Returns the answer, or null when a newer request was started meanwhile.
async function send(kind, url, body) {
  requestNo += 1;
  const number = requestNo;
  pending = kind;
  clearTimeout(computerTimer);
  render();
  const answer = await ask(url, body);
  if (number !== requestNo) {
    return null;
  }
  pending = null;
  return answer;
}

function stopComputer() {
  clearTimeout(computerTimer);
  if (pending === "ai") {
    requestNo += 1;
    pending = null;
  }
}

function clearMessages() {
  rejected = null;
  errorText = "";
  noteText = "";
}

function showError(text) {
  rejected = null;
  errorText = text;
  render();
}

async function load(nextGame) {
  const answer = await send("load", "/api/state", nextGame);
  if (answer === null) {
    return false;
  }
  if (!answer.ok) {
    showError(answer.reason);
    return false;
  }
  game = nextGame;
  state = answer;
  shown = game.moves.length;
  selected = [];
  editing = false;
  clearMessages();
  widthInput.value = game.width;
  heightInput.value = game.height;
  resize();
  planComputerMove();
  return true;
}

// Shows the board after the first count moves of the game.
async function showMoves(count) {
  shown = count;
  selected = [];
  clearMessages();
  const answer = await send("step", "/api/state", { ...game, moves: game.moves.slice(0, count) });
  if (answer === null) {
    return;
  }
  if (!answer.ok) {
    showError(answer.reason);
    return;
  }
  state = answer;
  render();
  planComputerMove();
}

function addMove(triangle, newState) {
  game.moves.push(triangle);
  shown = game.moves.length;
  state = newState;
}

async function tryMove(triangle) {
  const answer = await send("move", "/api/move", { ...game, triangle });
  if (answer === null) {
    return;
  }
  selected = [];
  if (answer.ok) {
    addMove(triangle, answer.state);
  } else {
    rejected = triangle;
    errorText = answer.reason;
  }
  render();
  planComputerMove();
}

async function computerMove() {
  const timeLimit = Number(chosen("time"));
  const answer = await send("ai", "/api/ai-move", { ...game, time_limit: timeLimit });
  if (answer === null) {
    return;
  }
  if (!answer.ok) {
    showError(answer.reason);
    return;
  }
  addMove(answer.move, answer.state);
  noteText = searchNote(answer.info);
  render();
  planComputerMove();
}

function searchNote(info) {
  if (!info || typeof info.nodes !== "number") {
    return "";
  }
  const nodes = String(info.nodes).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  return `Računar je odigrao potez. Pregledane pozicije: ${nodes}, dubina ${info.depth}.`;
}

// Starts the computer's next move after a short pause, if it is the computer's turn.
function planComputerMove() {
  clearTimeout(computerTimer);
  if (editing || replaying() || state.game_over || pending !== null || !computerPlays(state.to_move)) {
    return;
  }
  const watching = chosen("mode") === "ai-ai";
  if (watching && paused) {
    return;
  }
  computerTimer = setTimeout(computerMove, watching ? WATCH_DELAY : REPLY_DELAY);
}

function resize() {
  const area = document.getElementById("board-area");
  const style = getComputedStyle(area);
  const roomX = area.clientWidth - parseFloat(style.paddingLeft) * 2 - 2 * MARGIN;
  const roomY = window.innerHeight - 92 - 2 * MARGIN;
  cell = Math.min(MAX_CELL, roomX / (game.width - 1), roomY / (game.height - 1));
  setupCanvas(canvas, 2 * MARGIN + cell * (game.width - 1), 2 * MARGIN + cell * (game.height - 1));
  render();
}

// The scale segments on the neatline start at the board's first row and measure half a cell.
function alignScales() {
  const top = canvas.getBoundingClientRect().top + MARGIN;
  for (const scale of document.querySelectorAll(".scale")) {
    scale.style.setProperty("--seg", cell / 2 + "px");
    scale.style.setProperty("--offset", top - scale.getBoundingClientRect().top + "px");
  }
}

function render() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  drawTriangles();
  drawPoints();
  if (canPlay()) {
    drawSelection();
  }
  if (editing && hover !== null) {
    const [x, y] = toPixel(hover);
    circle(ctx, x, y, 11);
    ctx.setLineDash([3, 3]);
    ctx.lineWidth = 1.5;
    ctx.strokeStyle = PAPER;
    ctx.stroke();
    ctx.setLineDash([]);
  }
  if (rejected !== null) {
    drawCloud(ctx, rejected.map(toPixel));
  }
  updatePanel();
  alignScales();
}

function drawTriangles() {
  const last = state.triangles.length - 1;
  state.triangles.forEach((triangle, i) => {
    drawTriangleShape(ctx, triangle.points.map(toPixel), triangle.player, i === last ? 3.25 : 2);
  });
}

function drawPoints() {
  const blocked = new Set(state.blocked.map(pointKey));
  const removed = new Set(game.removed.map(pointKey));
  for (let y = 0; y < game.height; y++) {
    for (let x = 0; x < game.width; x++) {
      const [px, py] = toPixel([x, y]);
      if (removed.has(pointKey([x, y]))) {
        drawDestroyed(ctx, px, py);
      } else if (blocked.has(pointKey([x, y]))) {
        drawSpent(ctx, px, py);
      } else {
        drawStation(ctx, px, py);
      }
    }
  }
}

// Dashed sight lines in the colour of the player to move.
function drawSelection() {
  const color = PLAYERS[state.to_move].color;
  const hovering = hover !== null && !selected.some((p) => samePoint(p, hover)) && selected.length < 3;
  const preview = hovering ? selected.concat([hover]) : selected.slice();
  if (preview.length >= 2) {
    tracePath(ctx, preview.map(toPixel), preview.length === 3);
    ctx.setLineDash([10, 6]);
    ctx.lineWidth = 1.75;
    ctx.strokeStyle = color;
    ctx.stroke();
    ctx.setLineDash([]);
  }
  if (hovering) {
    const [x, y] = toPixel(hover);
    drawTrig(ctx, x, y, color, true);
  }
  for (const p of selected) {
    const [x, y] = toPixel(p);
    drawTrig(ctx, x, y, color, false);
  }
}

function messageText() {
  if (errorText !== "") {
    return errorText;
  }
  if (pending === "ai") {
    return "Računar razmišlja…";
  }
  if (editing) {
    return "Klik na tačku je izbacuje, novi klik je vraća. Nova partija počinje igru na ovoj tabli.";
  }
  if (replaying()) {
    return "Pregled partije. Igra se nastavlja od posljednjeg poteza.";
  }
  if (state.game_over) {
    const loser = PLAYERS[state.to_move].name;
    const winner = PLAYERS[state.winner].name;
    return `Kraj partije. ${loser} nema dozvoljenog poteza, pobijedio je ${winner}.`;
  }
  if (noteText === "" && game.moves.length === 0 && canPlay()) {
    return "Klikni tri tačke da nacrtaš prvi trougao.";
  }
  return noteText;
}

function turnNote() {
  if (editing) {
    return "uređivanje table";
  }
  if (replaying()) {
    return "pregled partije";
  }
  if (state.game_over || chosen("mode") === "human") {
    return "";
  }
  if (!computerPlays(state.to_move)) {
    return "čovjek";
  }
  if (pending === "ai") {
    return "računar razmišlja";
  }
  return chosen("mode") === "ai-ai" && paused ? "računar, pauza" : "računar";
}

function updatePanel() {
  const over = state.game_over && !replaying() && !editing;
  const player = over ? state.winner : state.to_move;
  const color = PLAYERS[player].color;
  document.documentElement.style.setProperty("--turn", color);

  const name = document.getElementById("turn-name");
  name.textContent = PLAYERS[player].name;
  name.style.color = color;
  document.getElementById("turn-label").textContent = over ? "Pobjednik:" : "Na potezu:";
  document.getElementById("turn-note").textContent = turnNote();
  const mark = document.getElementById("turn-mark");
  drawMark(mark, "p" + player);
  mark.classList.toggle("thinking", pending === "ai");
  document.getElementById("move-no").textContent = over ? state.triangles.length : state.triangles.length + 1;

  document.getElementById("message").textContent = messageText();
  document.getElementById("revision").classList.toggle("error", errorText !== "");

  const mode = chosen("mode");
  const waiting = pending === "load" || pending === "move";
  document.getElementById("clear").disabled = selected.length === 0 && rejected === null;
  document.getElementById("undo").disabled = game.moves.length === 0 || editing || waiting;
  document.getElementById("back").disabled = shown === 0 || editing;
  document.getElementById("forward").disabled = !replaying() || editing;
  document.getElementById("move-number").textContent = `Potez ${shown} od ${game.moves.length}`;
  document.getElementById("edit").setAttribute("aria-pressed", editing ? "true" : "false");
  document.getElementById("time-choice").disabled = mode === "human";
  document.getElementById("side-choice").disabled = mode !== "human-ai";
  document.getElementById("side-choice").hidden = mode === "ai-ai";
  const pause = document.getElementById("pause");
  pause.hidden = mode !== "ai-ai";
  pause.textContent = paused ? "Nastavi" : "Pauza";
  pause.disabled = editing || state.game_over;

  canvas.classList.toggle("locked", !editing && !canPlay());
  canvas.classList.toggle("waiting", pending === "ai");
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

function toggleRemoved(point) {
  const index = game.removed.findIndex((p) => samePoint(p, point));
  if (index >= 0) {
    game.removed.splice(index, 1);
  } else {
    game.removed.push(point);
  }
  errorText = "";
  render();
}

canvas.addEventListener("click", (event) => {
  const point = pointAt(event);
  if (point === null) {
    return;
  }
  if (editing) {
    toggleRemoved(point);
    return;
  }
  if (!canPlay()) {
    return;
  }
  rejected = null;
  errorText = "";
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
  rejected = null;
  errorText = "";
  render();
}

document.getElementById("clear").addEventListener("click", clearSelection);

function stepBack() {
  if (shown > 0 && !editing && pending !== "load" && pending !== "move") {
    showMoves(shown - 1);
  }
}

function stepForward() {
  if (replaying() && !editing && pending !== "load" && pending !== "move") {
    showMoves(shown + 1);
  }
}

document.addEventListener("keydown", (event) => {
  if (event.target.tagName === "INPUT") {
    return;
  }
  if (event.key === "Escape") {
    clearSelection();
  } else if (event.key === "ArrowLeft") {
    stepBack();
  } else if (event.key === "ArrowRight") {
    stepForward();
  }
});

document.getElementById("back").addEventListener("click", stepBack);
document.getElementById("forward").addEventListener("click", stepForward);

document.getElementById("save").addEventListener("click", () => {
  const link = document.createElement("a");
  link.href = "data:application/json," + encodeURIComponent(JSON.stringify(game));
  link.download = "triba-partija.json";
  link.click();
});

document.getElementById("open").addEventListener("click", () => {
  document.getElementById("open-file").click();
});

// A saved game opens at its start, ready to be stepped through.
document.getElementById("open-file").addEventListener("change", async (event) => {
  const file = event.target.files[0];
  event.target.value = "";
  if (!file) {
    return;
  }
  let saved;
  try {
    saved = JSON.parse(await file.text());
  } catch (error) {
    saved = null;
  }
  if (saved === null || typeof saved !== "object" || Array.isArray(saved)) {
    showError("Fajl nije sačuvana partija.");
    return;
  }
  const opened = await load({ width: saved.width, height: saved.height, removed: saved.removed || [], moves: saved.moves || [] });
  if (opened) {
    showMoves(0);
  }
});

// Against the computer, undo goes back to the human's last turn.
document.getElementById("undo").addEventListener("click", () => {
  let moves = game.moves.slice(0, -1);
  if (chosen("mode") === "human-ai") {
    while (moves.length > 0 && computerPlays(moves.length % 2 === 0 ? 1 : 2)) {
      moves = moves.slice(0, -1);
    }
  }
  if (chosen("mode") === "ai-ai") {
    paused = true;
  }
  load({ ...game, moves });
});

// A new game keeps the removed points when the size stays the same.
function startGame() {
  const width = Number(widthInput.value);
  const height = Number(heightInput.value);
  const sameSize = width === game.width && height === game.height;
  const removed = game.removed.filter(([x, y]) => x < width && y < height);
  paused = false;
  load({ width, height, removed: sameSize ? removed : [], moves: [] });
}

document.getElementById("new-game").addEventListener("submit", (event) => {
  event.preventDefault();
  startGame();
});

function validSize(n) {
  return Number.isInteger(n) && n >= 2 && n <= 20;
}

// The editor shows an empty board; clicks remove points or bring them back.
document.getElementById("edit").addEventListener("click", () => {
  if (editing) {
    startGame();
    return;
  }
  stopComputer();
  let width = Number(widthInput.value);
  let height = Number(heightInput.value);
  if (!validSize(width) || !validSize(height)) {
    width = game.width;
    height = game.height;
  }
  const removed = game.removed.filter(([x, y]) => x < width && y < height);
  game = { width, height, removed, moves: [] };
  state = EMPTY_STATE;
  shown = 0;
  selected = [];
  editing = true;
  pending = null;
  requestNo += 1;
  clearMessages();
  widthInput.value = width;
  heightInput.value = height;
  resize();
});

function sizeChanged() {
  const width = Number(widthInput.value);
  const height = Number(heightInput.value);
  if (!editing || !validSize(width) || !validSize(height)) {
    return;
  }
  // Removed points off the board are kept: typing "20" passes through "2".
  game.width = width;
  game.height = height;
  resize();
}

widthInput.addEventListener("input", sizeChanged);
heightInput.addEventListener("input", sizeChanged);

function settingsChanged() {
  paused = false;
  stopComputer();
  render();
  planComputerMove();
}

for (const input of document.querySelectorAll('input[name="mode"], input[name="side"]')) {
  input.addEventListener("change", settingsChanged);
}

document.getElementById("pause").addEventListener("click", () => {
  paused = !paused;
  stopComputer();
  render();
  planComputerMove();
});

for (const mark of document.querySelectorAll("canvas.mark[data-mark]")) {
  drawMark(mark, mark.dataset.mark);
}
window.addEventListener("resize", resize);

load(game);
