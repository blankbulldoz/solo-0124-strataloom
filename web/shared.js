export const $ = (id) => document.getElementById(id);
export const modes = { exact: "精读", row: "行读", wide: "宽读" };
export const names = {
  raw: "原始切片",
  distribution: "全窗统计",
  preview: "预览",
  compare: "同窗试读",
  locate: "定位",
};
export const format = (n) => Number(n).toLocaleString("zh-CN");
export const bytes = (n) =>
  n >= 1048576
    ? `${(n / 1048576).toFixed(2)} MiB`
    : n >= 1024
      ? `${(n / 1024).toFixed(1)} KiB`
      : `${n} 字节`;
export function notice(text = "", good = false) {
  $("notice").hidden = !text;
  $("notice").classList.toggle("good", good);
  $("notice").textContent = text;
}
export async function call(operation, data = {}) {
  const r = await fetch(`/loom/${operation}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  }).catch(() => {
    throw Error("连接中断，请核对服务状态");
  });
  if (!r.ok) throw Error((await r.json()).error);
  return operation === "raw" ? r : r.json();
}
export function bind(id, run) {
  const el = $(id);
  el.onclick = async () => {
    el.disabled = true;
    notice();
    try {
      await run();
    } catch (e) {
      notice(e.message);
    } finally {
      el.disabled = false;
    }
  };
}
