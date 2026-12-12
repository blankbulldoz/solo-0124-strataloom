import { $, modes, format, bytes } from "./shared.js";
const low = [22, 55, 75],
  mid = [18, 134, 133],
  high = [246, 216, 145];
function color(value) {
  const t = value / 65535;
  const [a, b] = t < 0.5 ? [low, mid] : [mid, high];
  const f = t < 0.5 ? t * 2 : t * 2 - 1;
  return `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * f)).join(",")})`;
}
export function paint(data) {
  const c = $("image"),
    ctx = c.getContext("2d");
  const rows = data.image;
  c.height = rows.length;
  c.width = rows[0].length;
  rows.forEach((row, y) =>
    row.forEach((value, x) => {
      ctx.fillStyle = color(value);
      ctx.fillRect(x, y, 1, 1);
    }),
  );
  c.onpointermove = (e) => {
    const r = c.getBoundingClientRect();
    const x = Math.floor(((e.clientX - r.left) * c.width) / r.width),
      y = Math.floor(((e.clientY - r.top) * c.height) / r.height);
    const v = rows[y]?.[x];
    if (v !== undefined)
      $("cursor").textContent =
        `输出 [0, ${y * data.spacing[0]}, ${x * data.spacing[1]}]　值 ${format(v)}`;
  };
  c.onpointerleave = () => {
    $("cursor").textContent = "移动指针查看采样值";
  };
  $("receipt").textContent =
    `第 ${data.epoch} 代 · ${modes[data.mode]} · ${data.shape.join(" × ")}`;
  $("facts").replaceChildren();
  for (const [title, value] of [
    ["位置读", format(data.calls) + " 次"],
    ["实际取回", bytes(data.fetched)],
    ["读取用时", data.ms + " ms"],
  ]) {
    const box = document.createElement("div");
    const caption = document.createElement("small");
    caption.textContent = title;
    const n = document.createElement("b");
    n.textContent = value;
    box.append(caption, n);
    $("facts").append(box);
  }
  $("edge").textContent =
    `开头 ${data.head.join("、")}。末尾 ${data.tail.join("、")}。`;
  $("digest").textContent = data.sha256;
}
