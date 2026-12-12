import { $, format, bytes } from "./shared.js";
const labels = {
  sheet: "横片",
  wall: "立片",
  comb: "梳片",
  needle: "针点",
  bulk: "厚片",
  corner: "卷角",
};
const cols = ["start", "count", "step"];
export function request() {
  let body = { volume: $("volume").value, order: $("order").value };
  for (const key of cols)
    body[key] = [0, 1, 2].map((i) => $(key + i).valueAsNumber);
  return body;
}
export function setup(catalog, dirty) {
  const axes = { z: "层", y: "行", x: "列" };
  for (const key of catalog.orders)
    $("order").add(new Option([...key].map((x) => axes[x]).join("·"), key));
  for (const [i, axis] of Object.values(axes).entries()) {
    const label = document.createElement("b");
    label.textContent = axis;
    $("coords").append(label);
    for (const [j, key] of cols.entries()) {
      const el = document.createElement("input");
      el.id = key + i;
      el.type = "number";
      el.min = key === "start" ? 0 : 1;
      el.max = 512;
      el.setAttribute("aria-label", axis + ["起点", "点数", "步距"][j]);
      $("coords").append(el);
    }
  }
  function update(active) {
    const w = request();
    const n = w.count.reduce((a, b) => a * b, 1);
    $("windowSize").textContent =
      Number.isInteger(n) && n > 0
        ? `${format(n)} 点　·　${bytes(2 * n)}`
        : "请核对点数";
    const vol = catalog.volumes[w.volume];
    $("source").textContent =
      `${vol.shape.join(" × ")}　·　${bytes(vol.bytes)}　·　卷标 ${vol.sha256.slice(0, 10)}`;
    for (const btn of $("cases").children)
      btn.classList.toggle("selected", btn.id === active);
    dirty();
  }
  for (const [key, spec] of Object.entries(catalog.presets)) {
    const btn = document.createElement("button");
    btn.textContent = labels[key];
    btn.id = key;
    btn.onclick = () => {
      for (const col of cols)
        spec[col].forEach((v, i) => ($(col + i).value = v));
      update(key);
    };
    $("cases").append(btn);
  }
  document.querySelector(".inputs").oninput = () => update(null);
  $("comb").click();
}
