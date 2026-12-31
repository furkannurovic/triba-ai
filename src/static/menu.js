// Start menu: the player picks a board and a game mode before the game starts.

const PREVIEW_SIZE = 72;  // CSS pixels of a board preview
const PREVIEW_EDGE = 6;
const FIRST_BOARD = 2;
const SETTINGS = ["mode", "time", "side"];

const customWidth = document.getElementById("custom-width");
const customHeight = document.getElementById("custom-height");

// Points where outside(x, y) is true are sent to the server as removed points.
function removedWhere(width, height, outside) {
  const removed = [];
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      if (outside(x, y)) {
        removed.push([x, y]);
      }
    }
  }
  return removed;
}

const BOARDS = [
  { name: "Mala", width: 4, height: 4, removed: [], about: "Kratka partija za upoznavanje s pravilima." },
  { name: "Srednja", width: 6, height: 6, removed: [], about: "Brza partija s malo prostora." },
  { name: "Standardna", width: 8, height: 8, removed: [], about: "Uobičajena tabla za jednu partiju." },
  { name: "Velika", width: 10, height: 10, removed: [], about: "Duga partija s mnogo prostora." },
  {
    name: "Krst", width: 8, height: 8, about: "Uglovi su izbačeni, krakovi su uski.",
    removed: removedWhere(8, 8, (x, y) => (x < 2 || x > 5) && (y < 2 || y > 5)),
  },
  {
    name: "Prsten", width: 8, height: 8, about: "Sredina je izbačena, vrhovi su uz rub.",
    removed: removedWhere(8, 8, (x, y) => x > 1 && x < 6 && y > 1 && y < 6),
  },
  {
    name: "Romb", width: 8, height: 8, about: "Uglovi su odsječeni, ostaje romb.",
    removed: removedWhere(8, 8, (x, y) => Math.abs(2 * x - 7) + Math.abs(2 * y - 7) > 8),
  },
  {
    name: "Dvije sobe", width: 10, height: 6, about: "Dva polja spojena uskim prolazom.",
    removed: removedWhere(10, 6, (x, y) => (x === 4 || x === 5) && (y < 2 || y > 3)),
  },
];

// All previews share one spacing, so the sizes can be compared at a glance.
function previewSpacing() {
  return Math.min(...BOARDS.map((b) => (PREVIEW_SIZE - 2 * PREVIEW_EDGE) / (Math.max(b.width, b.height) - 1)));
}

function drawPreview(target, width, height, removed, spacing) {
  const c = setupCanvas(target, PREVIEW_SIZE, PREVIEW_SIZE);
  const left = (PREVIEW_SIZE - spacing * (width - 1)) / 2;
  const top = (PREVIEW_SIZE - spacing * (height - 1)) / 2;
  const out = new Set(removed.map(pointKey));
  const radius = Math.min(1.8, spacing / 4);
  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const gone = out.has(pointKey([x, y]));
      circle(c, left + x * spacing, top + y * spacing, gone ? radius / 2 : radius);
      c.fillStyle = gone ? FAINT : PAPER;
      c.fill();
    }
  }
}

function sizeText(board) {
  const points = board.width * board.height - board.removed.length;
  return `${board.width} × ${board.height} · ${points} ${plural(points, "tačka", "tačke", "tačaka")}`;
}

function buildBoardCards() {
  const list = document.getElementById("boards");
  const custom = document.getElementById("custom-card");
  const spacing = previewSpacing();
  BOARDS.forEach((board, i) => {
    const card = document.createElement("label");
    card.className = "board-card";
    card.innerHTML =
      '<canvas class="preview"></canvas>' +
      '<span class="card-text">' +
      `<span class="card-head"><input type="radio" name="board" value="${i}"><span class="card-name">${board.name}</span></span>` +
      `<span class="card-size">${sizeText(board)}</span>` +
      `<span class="card-about">${board.about}</span>` +
      "</span>";
    list.insertBefore(card, custom);
    drawPreview(card.querySelector("canvas"), board.width, board.height, board.removed, spacing);
  });
  list.querySelector(`input[value="${FIRST_BOARD}"]`).checked = true;
  drawCustomPreview();
}

function drawCustomPreview() {
  const width = Number(customWidth.value);
  const height = Number(customHeight.value);
  if (!validSize(width) || !validSize(height)) {
    return;
  }
  const fit = (PREVIEW_SIZE - 2 * PREVIEW_EDGE) / (Math.max(width, height) - 1);
  drawPreview(document.getElementById("custom-preview"), width, height, [], Math.min(previewSpacing(), fit));
}

// The chosen board as width, height and removed points, or null if the custom size is wrong.
function chosenBoard() {
  const value = chosen("board");
  if (value !== "custom") {
    const board = BOARDS[Number(value)];
    return { width: board.width, height: board.height, removed: board.removed.map((p) => p.slice()) };
  }
  const width = Number(customWidth.value);
  const height = Number(customHeight.value);
  if (!validSize(width) || !validSize(height)) {
    setMenuMessage("Širina i visina table moraju biti od 2 do 20.");
    return null;
  }
  return { width, height, removed: [] };
}

function copyChoice(from, to) {
  document.querySelector(`input[name="${to}"][value="${chosen(from)}"]`).checked = true;
}

// The menu's settings become the game's settings.
function useMenuSettings() {
  for (const name of SETTINGS) {
    copyChoice("menu-" + name, name);
  }
}

function menuModeChanged() {
  const mode = chosen("menu-mode");
  document.getElementById("menu-time").disabled = mode === "human";
  document.getElementById("menu-side").disabled = mode !== "human-ai";
}

function showMenu() {
  stopComputer();
  hideResult();
  requestNo += 1;
  pending = null;
  selected = [];
  for (const name of SETTINGS) {
    copyChoice(name, "menu-" + name);
  }
  menuModeChanged();
  setMenuOpen(true);
  window.scrollTo(0, 0);
  document.querySelector('input[name="board"]:checked').focus();
}

document.getElementById("menu-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const board = chosenBoard();
  if (board === null) {
    return;
  }
  useMenuSettings();
  paused = false;
  load({ ...board, moves: [] });
});

document.getElementById("menu-edit").addEventListener("click", () => {
  const board = chosenBoard();
  if (board === null) {
    return;
  }
  useMenuSettings();
  paused = false;
  openEditor(board.width, board.height, board.removed);
});

document.getElementById("menu-open").addEventListener("click", () => {
  useMenuSettings();
  document.getElementById("open-file").click();
});

// Back to the same game; the position is asked again in case a request was cut off.
document.getElementById("menu-back").addEventListener("click", () => {
  useMenuSettings();
  setMenuOpen(false);
  resize();
  if (!editing) {
    showMoves(shown);
  }
});

for (const input of [customWidth, customHeight]) {
  input.addEventListener("focus", () => {
    document.querySelector('input[name="board"][value="custom"]').checked = true;
  });
  input.addEventListener("input", drawCustomPreview);
}

for (const input of document.querySelectorAll('input[name="menu-mode"]')) {
  input.addEventListener("change", menuModeChanged);
}

document.getElementById("to-menu").addEventListener("click", showMenu);
document.getElementById("result-menu").addEventListener("click", showMenu);

buildBoardCards();
menuModeChanged();
setMenuOpen(true);
