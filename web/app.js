import { $, bind, call, notice, modes, bytes, format } from "./shared.js";
import { diagnostics, clearRanges } from "./diagnostics.js";
import { setup, request } from "./window.js";
import { paint } from "./plane.js";
import { refresh, token } from "./activity.js";
let selection = 0;
function dirty() {
  selection++;
  clearRanges();
  $("receipt").textContent = "选区已改，图中仍为上次读取";
  $("detail").textContent = "";
  $("comparison").textContent = "可比较当前档位与候选档位。";
}
async function show() {
  const version = selection;
  const data = await call("preview", request());
  if (version === selection) paint(data);
  await refresh();
}
async function detail(action, extra, describe) {
  const version = selection;
  const data = await call(action, { ...request(), ...extra });
  if (version === selection) $("detail").textContent = describe(data);
  await refresh();
}
function hint() {
  clearRanges();
  $("hint").textContent = {
    exact: "只取连续选点，适合控制额外读取。",
    row: "每个选中的行读取首末点之间的区间。",
    wide: "合并相邻范围，单次跨度最多 128 KiB。",
  }[$("candidate").value];
  $("comparison").textContent = "可比较当前档位与候选档位。";
}
async function install(action) {
  const current = token();
  const change =
    action === "restore"
      ? { origin: Number($("history").value) }
      : { mode: $("candidate").value };
  const data = await call(action, { ...current, ...change });
  notice(
    `第 ${data.epoch} 代已启用${modes[data.mode]}，切换时在途 ${data.active.length} 次。`,
    true,
  );
  await refresh();
}
async function boot() {
  const catalog = await call("catalog");
  setup(catalog, dirty);
  diagnostics();
  hint();
  $("candidate").onchange = hint;
  bind("refresh", refresh);
  bind("preview", show);
  bind("switch", () => install("switch"));
  bind("restore", () => install("restore"));
  bind("download", async () => {
    const r = await call("raw", request());
    const url = URL.createObjectURL(await r.blob());
    const link = document.createElement("a");
    link.href = url;
    link.download = r.headers.get("Content-Disposition").split('"')[1];
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 5000);
    await refresh();
  });
  bind("distribution", () =>
    detail(
      "distribution",
      {},
      (d) =>
        `${format(d.points)} 点　最小 ${d.minimum}　最大 ${d.maximum}　均值 ${d.mean}`,
    ),
  );
  bind("locate", () =>
    detail(
      "locate",
      { index: $("index").valueAsNumber },
      (d) =>
        `原坐标 [${d.coordinate.join(", ")}]　偏移 ${format(d.offset)} 字节　点值 ${d.value}`,
    ),
  );
  bind("plan", async () => {
    const v = selection;
    const d = await call("plan", request());
    if (v === selection)
      $("comparison").textContent = Object.entries(d.plans)
        .map(
          ([m, x]) => `${modes[m]}　${format(x.calls)} 次　${bytes(x.fetched)}`,
        )
        .join("\n");
  });
  bind("compare", async () => {
    const v = selection;
    const mode = $("candidate").value;
    const d = await call("compare", { ...request(), mode });
    if (
      v === selection &&
      mode === $("candidate").value &&
      d.epoch === token().epoch
    )
      $("comparison").textContent = [
        d.equal ? "两次字节一致" : "两次结果不同",
        ...[d.base, d.candidate].map(
          (x) => `${modes[x.mode]}　${x.ms} ms　${bytes(x.fetched)}`,
        ),
      ].join("\n");
    await refresh();
  });
  await show();
  setInterval(() => {
    if ($("auto").checked) refresh().catch((e) => notice(e.message));
  }, 2000);
}
boot().catch((e) => notice(e.message));
