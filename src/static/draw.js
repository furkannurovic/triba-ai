// Survey symbols. Every function gets a canvas context and positions in CSS pixels.

const PAPER = "#eef3f7";
const FAINT = "rgba(238, 243, 247, 0.45)";
const GROUND = "#1d4f8c";
const YELLOW = "#f2c14e";
const YELLOW_WASH = "rgba(255, 214, 96, 0.8)";
const HATCH_GAP = 7;

const PLAYERS = {
  1: { name: "Bijeli", color: PAPER },
  2: { name: "Žuti", color: YELLOW },
};

// Sizes a canvas for the screen's pixel density and returns its context.
function setupCanvas(target, width, height) {
  const ratio = window.devicePixelRatio || 1;
  target.style.width = width + "px";
  target.style.height = height + "px";
  target.width = Math.round(width * ratio);
  target.height = Math.round(height * ratio);
  const c = target.getContext("2d");
  c.setTransform(ratio, 0, 0, ratio, 0, 0);
  return c;
}

function tracePath(c, corners, closed) {
  c.beginPath();
  corners.forEach(([x, y], i) => {
    if (i === 0) {
      c.moveTo(x, y);
    } else {
      c.lineTo(x, y);
    }
  });
  if (closed) {
    c.closePath();
  }
}

function circle(c, x, y, radius) {
  c.beginPath();
  c.arc(x, y, radius, 0, 2 * Math.PI);
}

function drawHatch(c, corners) {
  const xs = corners.map((p) => p[0]);
  const ys = corners.map((p) => p[1]);
  const top = Math.min(...ys);
  const bottom = Math.max(...ys);
  const height = bottom - top;
  c.beginPath();
  for (let x = Math.min(...xs) - height; x < Math.max(...xs); x += HATCH_GAP) {
    c.moveTo(x, bottom);
    c.lineTo(x + height, top);
  }
  c.lineWidth = 1;
  c.strokeStyle = "rgba(238, 243, 247, 0.6)";
  c.stroke();
}

// Bijeli: section hatching at 45 degrees. Žuti: translucent yellow wash.
// progress below 1 draws a new triangle part of the way: the outline grows, the inside fades in.
function drawTriangleShape(c, corners, player, lineWidth, progress) {
  const part = progress === undefined ? 1 : progress;
  c.save();
  c.globalAlpha = part;
  tracePath(c, corners, true);
  if (player === 1) {
    c.clip();
    drawHatch(c, corners);
  } else {
    c.fillStyle = YELLOW_WASH;
    c.fill();
  }
  c.restore();
  tracePath(c, corners, true);
  if (part < 1) {
    let length = 0;
    for (let i = 0; i < 3; i++) {
      const [ax, ay] = corners[i];
      const [bx, by] = corners[(i + 1) % 3];
      length += Math.hypot(bx - ax, by - ay);
    }
    c.setLineDash([length * part, length]);
  }
  c.lineWidth = lineWidth || 2;
  c.lineJoin = "round";
  c.strokeStyle = PLAYERS[player].color;
  c.stroke();
  c.setLineDash([]);
}

// Free station: a ring with a centre point, knocked out so it shows on yellow too.
function drawStation(c, x, y) {
  circle(c, x, y, 5);
  c.lineWidth = 4;
  c.strokeStyle = GROUND;
  c.stroke();
  c.lineWidth = 1.5;
  c.strokeStyle = PAPER;
  c.stroke();
  circle(c, x, y, 1.7);
  c.fillStyle = PAPER;
  c.fill();
}

// Used station: a small empty bead on the line that crossed it.
function drawSpent(c, x, y) {
  circle(c, x, y, 2.6);
  c.fillStyle = GROUND;
  c.fill();
  c.lineWidth = 1;
  c.strokeStyle = FAINT;
  c.stroke();
}

// Removed dot: a destroyed station mark, a faint crossed ring.
function drawDestroyed(c, x, y) {
  circle(c, x, y, 6);
  const d = 4.2;
  c.moveTo(x - d, y - d);
  c.lineTo(x + d, y + d);
  c.moveTo(x + d, y - d);
  c.lineTo(x - d, y + d);
  c.lineWidth = 1.25;
  c.strokeStyle = FAINT;
  c.stroke();
}

// Trig-station symbol: a triangle around the dot.
function drawTrig(c, x, y, color, dashed) {
  const r = 15;
  const dx = r * Math.cos(Math.PI / 6);
  tracePath(c, [[x, y - r], [x + dx, y + r / 2], [x - dx, y + r / 2]], true);
  c.setLineDash(dashed ? [3, 3] : []);
  c.lineWidth = 1.75;
  c.lineJoin = "miter";
  c.strokeStyle = color;
  c.stroke();
  c.setLineDash([]);
}

// Revision triangle with the number 1, as draughtsmen mark a correction.
function drawRevisionMark(c, x, y, filled) {
  const r = 12;
  const dx = r * Math.cos(Math.PI / 6);
  tracePath(c, [[x, y - r], [x + dx, y + r / 2], [x - dx, y + r / 2]], true);
  if (filled) {
    c.fillStyle = GROUND;
    c.fill();
  }
  c.lineWidth = 1.25;
  c.lineJoin = "miter";
  c.strokeStyle = PAPER;
  c.stroke();
  c.fillStyle = PAPER;
  c.font = "11px Didot, serif";
  c.textAlign = "center";
  c.textBaseline = "middle";
  c.fillText("1", x, y + 1.5);
}

// Revision cloud: scallops around the triangle of a refused move.
function drawCloud(c, corners) {
  const cx = (corners[0][0] + corners[1][0] + corners[2][0]) / 3;
  const cy = (corners[0][1] + corners[1][1] + corners[2][1]) / 3;
  let ring = corners.map(([x, y]) => {
    const d = Math.hypot(x - cx, y - cy) || 1;
    return [x + ((x - cx) / d) * 14, y + ((y - cy) / d) * 14];
  });
  const [a, b, d] = ring;
  if ((b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]) < 0) {
    ring = [a, d, b];
  }
  c.beginPath();
  for (let i = 0; i < 3; i++) {
    const from = ring[i];
    const to = ring[(i + 1) % 3];
    const length = Math.hypot(to[0] - from[0], to[1] - from[1]);
    const bumps = Math.max(2, Math.round(length / 24));
    const angle = Math.atan2(to[1] - from[1], to[0] - from[0]);
    for (let k = 0; k < bumps; k++) {
      const t = (k + 0.5) / bumps;
      const x = from[0] + (to[0] - from[0]) * t;
      const y = from[1] + (to[1] - from[1]) * t;
      c.arc(x, y, length / bumps / 2, angle + Math.PI, angle);
    }
  }
  c.closePath();
  c.lineWidth = 1.5;
  c.strokeStyle = PAPER;
  c.stroke();
  drawRevisionMark(c, cx, cy, true);
}

// Small symbols for the legend, the status line and the revision row.
function drawMark(mark, kind) {
  const w = 36;
  const h = 28;
  const c = setupCanvas(mark, w, h);
  const x = w / 2;
  const y = h / 2;
  if (kind === "free") {
    drawStation(c, x, y);
  } else if (kind === "used") {
    tracePath(c, [[3, y], [w - 3, y]], false);
    c.lineWidth = 2;
    c.strokeStyle = PAPER;
    c.stroke();
    drawSpent(c, x, y);
  } else if (kind === "removed") {
    drawDestroyed(c, x, y);
  } else if (kind === "selected") {
    drawStation(c, x, y + 3);
    drawTrig(c, x, y + 3, PAPER, false);
  } else if (kind === "revision") {
    drawRevisionMark(c, x, y + 1, false);
  } else {
    drawTriangleShape(c, [[5, h - 4], [w - 5, h - 4], [x + 5, 4]], kind === "p1" ? 1 : 2);
  }
}
