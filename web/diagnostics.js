import { $, bind, call, names, modes, format, bytes } from "./shared.js";
import { request } from "./window.js";
import { token } from "./activity.js";
let version = 0,
  skip = null;
export function clearRanges() {
  version++;
  skip = null;
  $("more").hidden = true;
  $("rangeData").textContent = "";
}
async function ranges(first) {
  const stamp = ++version;
  const page = await call("ranges", {
    ...request(),
    mode: $("candidate").value,
    skip: first ? 0 : skip,
    limit: 5,
  });
  if (stamp !== version) return;
  skip = page.next;
  $("more").hidden = skip === null;
  $("rangeData").textContent = page.ranges
    .map(
      (r) =>
        `#${r.index} [${r.offset}, ${r.end})\n${r.points} 点，额外 ${bytes(r.extra)}`,
    )
    .join("\n");
}
async function latency() {
  const epoch = $("queryEpoch").value
    ? $("queryEpoch").valueAsNumber
    : token().epoch;
  const result = await call("latency", {
    epoch,
    action: $("queryAction").value,
  });
  const meta = `第 ${epoch} 代 ${names[result.action]}，成功 ${result.samples} 次，失败 ${result.failures} 次。`;
  const distribution = result.samples
    ? `中位 ${result.p50} ms，P95 ${result.p95} ms，P99 ${result.p99} ms，合计读取 ${bytes(result.fetched)}。`
    : "最近 256 次完成记录中没有对应的成功样本。";
  $("latencyData").textContent = meta + distribution;
}
async function receipt() {
  const identity = token();
  const seq = $("querySeq").valueAsNumber;
  const r = await call("receipt", { instance: identity.instance, seq });
  const labels = { active: "在途", done: "完成", failed: "未完成" };
  const t = r.ticket;
  const region = `起点 [${t.start}]，点数 [${t.count}]，步距 [${t.step}]`;
  const reading = t.reading?.calls
    ? `取回 ${bytes(t.reading.fetched)}，位置读 ${format(t.reading.calls)} 次。`
    : "";
  $("receiptData").textContent =
    `#${seq} ${names[t.action]}，第 ${t.epoch} 代${modes[t.mode]}，${labels[r.status]}。${region}。${reading}${t.reading?.sha256 ?? ""}`;
}
export function diagnostics() {
  for (const [key, name] of Object.entries(names))
    $("queryAction").add(new Option(name, key));
  bind("ranges", () => ranges(true));
  bind("more", () => ranges(false));
  bind("latency", latency);
  bind("receiptLookup", receipt);
}
