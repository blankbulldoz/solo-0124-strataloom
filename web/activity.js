import { $, modes, names, format, bytes, call } from "./shared.js";
let snapshot,
  revision = 0;
export function token() {
  if (!snapshot) throw Error("请先刷新现场");
  return { instance: snapshot.instance, epoch: snapshot.current.epoch };
}
export async function refresh() {
  const version = ++revision;
  let next;
  try {
    next = await call("state");
  } catch (e) {
    $("online").textContent = "连接中断";
    throw e;
  }
  if (version !== revision) return;
  const now = next.current;
  const proc = next.process;
  if (
    next.instance !== snapshot?.instance ||
    now.epoch !== snapshot?.current.epoch
  ) {
    $("comparison").textContent = "试读只比较两次结果，不改变当前档位。";
    $("history").replaceChildren();
    for (const old of next.history.slice(1))
      if (old.mode !== now.mode)
        $("history").add(
          new Option(`第 ${old.epoch} 代 · ${modes[old.mode]}`, old.epoch),
        );
    if (!$("history").length)
      $("history").add(new Option("暂无可恢复设置", ""));
    $("restore").disabled = !$("history").value;
    $("mode").textContent = modes[now.mode];
    $("epoch").textContent = `第 ${now.epoch} 代`;
    if ($("candidate").value === now.mode) {
      $("candidate").value = now.mode === "row" ? "wide" : "row";
      $("candidate").dispatchEvent(new Event("change"));
    }
  }
  snapshot = next;
  $("online").textContent = "● 服务在线";
  $("pid").textContent = `进程 ${proc.pid} · ${next.instance.slice(0, 6)}`;
  $("resources").textContent =
    `已接 ${format(next.total)} 次　失败 ${next.failed} 次　峰值内存 ${bytes(proc.peak_kib * 1024)}　运行 ${Math.floor(next.uptime)} 秒`;
  $("live").textContent = next.active.length
    ? "在途　" +
      next.active
        .map((t) => `#${t.seq} 第 ${t.epoch} 代 ${t.elapsed_ms} ms`)
        .join("　")
    : "当前没有在途请求";
  $("recent").replaceChildren();
  for (const rec of next.recent.slice(0, 10)) {
    const tr = document.createElement("tr");
    const cells = [
      "#" + rec.seq,
      names[rec.action],
      `${rec.epoch} · ${modes[rec.mode]}`,
      rec.count.join(" × "),
      format(rec.reading.calls ?? 0),
      bytes(rec.reading.fetched ?? 0),
      rec.elapsed_ms + " ms",
      rec.ok ? "完成" : "未完成",
    ];
    for (const text of cells) {
      const td = document.createElement("td");
      td.textContent = text;
      tr.append(td);
    }
    $("recent").append(tr);
  }
}
