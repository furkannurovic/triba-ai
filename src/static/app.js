// The page keeps the game and asks the server about every move; it checks no rules itself.

const MARGIN = 36;
const MAX_CELL = 96;
const REPLY_DELAY = 300;  // ms before the computer answers a human move
const WATCH_DELAY = 700;  // ms between moves when the computer plays both sides
const DRAW_TIME = 450;    // ms to draw a new triangle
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
let resultTimer = null;
let rejected = null;      // triangle of the last refused move
let rejectedPoint = null; // removed or used point the player clicked
let errorText = "";
let noteText = "";
let drawStart = null;     // when the newest triangle started to appear
let drawFrame = 0;
let menuOpen = false;
let started = false;      // a game was shown at least once
let playingBack = false;  // a finished game is shown again move by move
let playbackTimer = null;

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

// Bosnian word form after a number: 1 potez, 2 poteza, 5 poteza.
function plural(n, one, few, many) {
  const last = n % 10;
  const lastTwo = n % 100;
  if (last === 1 && lastTwo !== 11) {
    return one;
  }
  if (last >= 2 && last <= 4 && (lastTwo < 12 || lastTwo > 14)) {
    return few;
  }
  return many;
}

function validSize(n) {
  return Number.isInteger(n) && n >= 2 && n <= 20;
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
  return !menuOpen && !editing && !replaying() && !state.game_over && pending === null && !computerPlays(state.to_move);
}

// Why a point cannot be a corner, or "" if it can. Used points come from the server's answer.
function pointProblem(point) {
  if (game.removed.some((p) => samePoint(p, point))) {
    return "Izbačena tačka ne može biti vrh trougla.";
  }
  if (state.blocked.some((p) => samePoint(p, point))) {
    return "Tačka leži na stranici postojećeg trougla i više se ne može koristiti.";
  }
  return "";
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
  stopPlayback();
  clearTimeout(computerTimer);
  if (pending === "ai") {
    requestNo += 1;
    pending = null;
  }
}

function clearMessages() {
  rejected = null;
  rejectedPoint = null;
  errorText = "";
  noteText = "";
}

function showError(text) {
  rejected = null;
  rejectedPoint = null;
  errorText = text;
  if (menuOpen) {
    setMenuMessage(text);
  }
  render();
}

// The start menu and the game share the sheet; only one is shown.
function setMenuOpen(open) {
  menuOpen = open;
  document.getElementById("menu").hidden = !open;
  document.getElementById("plan").hidden = open;
  document.getElementById("menu-back").hidden = !started;
  setMenuMessage("");
  if (open) {
    // no one is on the move in the menu: plain scales
    document.documentElement.style.setProperty("--turn", PAPER);
    for (const scale of document.querySelectorAll(".scale")) {
      scale.style.removeProperty("--seg");
      scale.style.removeProperty("--offset");
    }
  }
}

function setMenuMessage(text) {
  const line = document.getElementById("menu-message");
  line.textContent = text;
  line.hidden = text === "";
}

async function load(nextGame) {
  stopPlayback();
  const answer = await send("load", "/api/state", nextGame);
  if (answer === null) {
    return false;
  }
  if (!answer.ok) {
    showError(answer.reason);
    // the old game goes on; its computer move was dropped by the new request
    planComputerMove();
    return false;
  }
  game = nextGame;
  state = answer;
  shown = game.moves.length;
  selected = [];
  editing = false;
  started = true;
  drawStart = null;
  clearMessages();
  hideResult();
  widthInput.value = game.width;
  heightInput.value = game.height;
  setMenuOpen(false);
  resize();
  planComputerMove();
  return true;
}

// Shows the board after the first count moves of the game. Returns false if that did not happen.
async function showMoves(count) {
  shown = count;
  selected = [];
  drawStart = null;
  clearMessages();
  hideResult();
  const answer = await send("step", "/api/state", { ...game, moves: game.moves.slice(0, count) });
  if (answer === null) {
    return false;
  }
  if (!answer.ok) {
    showError(answer.reason);
    return false;
  }
  state = answer;
  render();
  planComputerMove();
  return true;
}

// Plays the finished game again from move 0; the game itself does not change.
function startPlayback() {
  stopComputer();
  hideResult();
  playingBack = true;
  playbackStep(0);
}

async function playbackStep(count) {
  const ok = await showMoves(count);
  if (!ok) {
    // a newer request or an error ended the playback
    stopPlayback();
    render();
    return;
  }
  if (!playingBack) {
    return;
  }
  if (count > 0) {
    startDrawing();
  }
  if (count < game.moves.length) {
    playbackTimer = setTimeout(() => playbackStep(count + 1), WATCH_DELAY);
    return;
  }
  // the result card comes back after the last triangle is drawn
  playingBack = false;
  render();
  resultTimer = setTimeout(showResult, DRAW_TIME + 350);
}

function stopPlayback() {
  clearTimeout(playbackTimer);
  playingBack = false;
}

function addMove(triangle, newState) {
  game.moves.push(triangle);
  shown = game.moves.length;
  state = newState;
  startDrawing();
  if (state.game_over) {
    // the result card waits until the last triangle is drawn
    clearTimeout(resultTimer);
    resultTimer = setTimeout(showResult, DRAW_TIME + 350);
  }
}

async function tryMove(triangle) {
  const answer = await send("move", "/api/move", { ...game, triangle });
  if (answer === null) {
    return;
  }
  if (answer.ok) {
    selected = [];
    addMove(triangle, answer.state);
  } else {
    // only the last point is dropped, so the player can try another third point
    selected = triangle.slice(0, 2);
    rejected = triangle;
    errorText = answer.reason;
  }
  render();
  planComputerMove();
}

async function computerMove() {
  const timeLimit = Number(chosen("time"));
  // a new seed for every move, so games against the computer are not all the same
  const seed = Math.floor(Math.random() * 1000000000);
  const answer = await send("ai", "/api/ai-move", { ...game, time_limit: timeLimit, seed });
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
  if (menuOpen || editing || replaying() || state.game_over || pending !== null || !computerPlays(state.to_move)) {
    return;
  }
  const watching = chosen("mode") === "ai-ai";
  if (watching && paused) {
    return;
  }
  computerTimer = setTimeout(computerMove, watching ? WATCH_DELAY : REPLY_DELAY);
}

function showResult() {
  const winner = state.winner;
  const count = game.moves.length;
  let title = "Pobijedio je " + PLAYERS[winner].name;
  if (chosen("mode") === "human-ai") {
    title = computerPlays(winner) ? "Računar je pobijedio" : "Pobijedio si";
  }
  const name = document.getElementById("result-name");
  name.textContent = title;
  name.style.color = PLAYERS[winner].color;
  drawMark(document.getElementById("result-mark"), "p" + winner);
  document.getElementById("result-about").textContent =
    `${PLAYERS[state.to_move].name} nema dozvoljenog poteza. ` +
    `Partija je trajala ${count} ${plural(count, "potez", "poteza", "poteza")}.`;
  document.getElementById("result").hidden = false;
  document.getElementById("again").focus();
}

function hideResult() {
  clearTimeout(resultTimer);
  document.getElementById("result").hidden = true;
}

function startDrawing() {
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    return;
  }
  cancelAnimationFrame(drawFrame);
  drawStart = performance.now();
  drawFrame = requestAnimationFrame(drawStep);
}

function drawStep() {
  if (drawStart === null) {
    return;
  }
  if (performance.now() - drawStart >= DRAW_TIME) {
    drawStart = null;
  }
  drawBoard();
  if (drawStart !== null) {
    drawFrame = requestAnimationFrame(drawStep);
  }
}

function resize() {
  if (menuOpen) {
    return;
  }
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
  drawBoard();
  updatePanel();
  if (!menuOpen) {
    alignScales();
  }
}

function drawBoard() {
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
  if (rejectedPoint !== null) {
    const [x, y] = toPixel(rejectedPoint);
    drawCloud(ctx, [[x, y - 8], [x + 7, y + 4], [x - 7, y + 4]]);
  }
}

function drawTriangles() {
  const last = state.triangles.length - 1;
  state.triangles.forEach((triangle, i) => {
    let part = 1;
    if (i === last && drawStart !== null) {
      const t = Math.min(1, (performance.now() - drawStart) / DRAW_TIME);
      part = 1 - Math.pow(1 - t, 3);
    }
    drawTriangleShape(ctx, triangle.points.map(toPixel), triangle.player, i === last ? 3.25 : 2, part);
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

// Dashed sight lines in the colour of the player to move; only free points get the preview.
function drawSelection() {
  const color = PLAYERS[state.to_move].color;
  const hovering = hover !== null && pointProblem(hover) === "" &&
    !selected.some((p) => samePoint(p, hover)) && selected.length < 3;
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
  if (playingBack) {
    return "Partija se ponavlja. Esc ili strelice zaustavljaju ponavljanje.";
  }
  if (replaying()) {
    return "Pregled partije. Igra se nastavlja od posljednjeg poteza.";
  }
  if (state.game_over) {
    const loser = PLAYERS[state.to_move].name;
    const winner = PLAYERS[state.winner].name;
    return `Kraj partije. ${loser} nema dozvoljenog poteza, pobijedio je ${winner}.`;
  }
  if (!canPlay()) {
    return noteText;
  }
  if (selected.length === 1) {
    return "Izaberi drugu tačku.";
  }
  if (selected.length === 2) {
    return "Izaberi treću tačku. Klik na izabranu tačku poništava izbor.";
  }
  if (noteText !== "") {
    return noteText;
  }
  return game.moves.length === 0 ? "Klikni tri tačke da nacrtaš prvi trougao." : "Izaberi prvu tačku.";
}

function turnNote() {
  if (editing) {
    return "uređivanje table";
  }
  if (playingBack) {
    return "ponavljanje partije";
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
  document.getElementById("clear").disabled = selected.length === 0 && rejected === null && rejectedPoint === null;
  document.getElementById("undo").disabled = game.moves.length === 0 || editing || waiting;
  document.getElementById("back").disabled = shown === 0 || editing;
  document.getElementById("forward").disabled = !replaying() || editing;
  document.getElementById("move-number").textContent = `Potez ${shown} od ${game.moves.length}`;
  document.getElementById("edit").setAttribute("aria-pressed", editing ? "true" : "false");
  document.getElementById("time-choice").disabled = mode === "human";
  const side = document.getElementById("side-choice");
  side.disabled = mode !== "human-ai";
  side.classList.toggle("gone", mode === "ai-ai");
  const pause = document.getElementById("pause");
  pause.classList.toggle("gone", mode !== "ai-ai");
  pause.textContent = paused ? "Nastavi" : "Pauza";
  pause.disabled = editing || state.game_over;

  canvas.classList.toggle("locked", !editing && !canPlay());
  canvas.classList.toggle("waiting", pending === "ai");
  canvas.classList.toggle("refused", canPlay() && hover !== null && pointProblem(hover) !== "");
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
  rejectedPoint = null;
  errorText = "";
  // a removed or used point is refused at once, and the points already picked stay
  const problem = pointProblem(point);
  if (problem !== "") {
    rejectedPoint = point;
    errorText = problem;
    render();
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
  rejected = null;
  rejectedPoint = null;
  errorText = "";
  render();
}

document.getElementById("clear").addEventListener("click", clearSelection);

// Stepping by hand also stops a playback.
function stepBack() {
  stopPlayback();
  if (shown > 0 && !editing && pending !== "load" && pending !== "move") {
    showMoves(shown - 1);
  } else {
    render();
  }
}

function stepForward() {
  stopPlayback();
  if (replaying() && !editing && pending !== "load" && pending !== "move") {
    showMoves(shown + 1);
  } else {
    render();
  }
}

document.addEventListener("keydown", (event) => {
  if (menuOpen || event.target.tagName === "INPUT") {
    return;
  }
  if (event.key === "Escape") {
    if (playingBack) {
      stopPlayback();
      render();
    } else if (document.getElementById("result").hidden) {
      clearSelection();
    } else {
      hideResult();
    }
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
// When the computer plays both sides, it goes on from the last move instead.
async function openGame(saved) {
  if (saved === null || typeof saved !== "object" || Array.isArray(saved)) {
    showError("Fajl nije sačuvana partija.");
    return;
  }
  // load() starts a new request, so a computer move asked for the old game is ignored
  const opened = await load({ width: saved.width, height: saved.height, removed: saved.removed || [], moves: saved.moves || [] });
  if (!opened) {
    return;
  }
  if (chosen("mode") !== "ai-ai") {
    showMoves(0);
  } else if (state.game_over) {
    showResult();
  } else {
    paused = false;
    render();
    planComputerMove();
  }
}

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
  openGame(saved);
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

// The editor shows an empty board; clicks remove points or bring them back.
function openEditor(width, height, removed) {
  stopComputer();
  hideResult();
  game = { width, height, removed, moves: [] };
  state = EMPTY_STATE;
  shown = 0;
  selected = [];
  editing = true;
  started = true;
  pending = null;
  requestNo += 1;
  drawStart = null;
  clearMessages();
  widthInput.value = width;
  heightInput.value = height;
  setMenuOpen(false);
  resize();
}

document.getElementById("edit").addEventListener("click", () => {
  if (editing) {
    startGame();
    return;
  }
  let width = Number(widthInput.value);
  let height = Number(heightInput.value);
  if (!validSize(width) || !validSize(height)) {
    width = game.width;
    height = game.height;
  }
  openEditor(width, height, game.removed.filter(([x, y]) => x < width && y < height));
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

document.getElementById("again").addEventListener("click", () => {
  paused = false;
  load({ width: game.width, height: game.height, removed: game.removed.slice(), moves: [] });
});

document.getElementById("result-close").addEventListener("click", hideResult);

// "Ponovi partiju" joins the result card's buttons, before "Pogledaj tablu".
const replayButton = document.createElement("button");
replayButton.type = "button";
replayButton.id = "result-replay";
replayButton.textContent = "Ponovi partiju";
document.getElementById("result-close").before(replayButton);
document.querySelector(".result-actions").style.gridTemplateColumns = "repeat(4, 1fr)";
replayButton.addEventListener("click", startPlayback);

for (const mark of document.querySelectorAll("canvas.mark[data-mark]")) {
  drawMark(mark, mark.dataset.mark);
}
window.addEventListener("resize", resize);
