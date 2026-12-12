# 层梭 · Strataloom

用浏览器从两份同尺寸采样体取回一块窗口，在持续读取时比较取数代价、切换档位或恢复先前设置。适用于可信的单机隔离环境。无需外部数据、账号或第三方 Python 包。

## 运行

使用 Python 3.12 及以上版本，需支持 `os.pread`。在项目根目录执行以下命令，浏览器打开 `http://127.0.0.1:8764`。服务默认只监听本机，`LOOM_HOST` 和 `LOOM_PORT` 可覆盖监听地址和端口。结束进程会清除临时卷、档位和在途记录。

```sh
python3 -m compileall -q loom examples server.py
python3 server.py
```

也可以在 Linux 容器运行。首次构建需要本地已有基础镜像或可下载它。

```sh
docker build -t strataloom:local .
docker run --rm --name strataloom-local --cpus=2 --memory=256m -p 127.0.0.1:8764:8764 strataloom:local
```

只在可信环境运行，服务不提供访问控制。每份卷占 16 MiB，临时目录需至少 32 MiB 可用。网页预选梳片，点击同窗试读，观察两次字节是否相同。启用行读后再次读取，查看取回量和耗时。在左侧改选针点，再比较宽读。恢复设置后会得到一个新代号。

## 可复用输入

坐标按层、行、列排列，起点和输出序号从 0 算。轴序 `zyx` 表示最内层沿列推进，`xyz` 表示沿层推进。步距为 1 至 512 的整数，三轴末点分别不能超过 63、255、511。输出最多 262144 点，每点 2 字节。只要选择的点在界内，步距可以大于轴长。初卷用固定种子 834721 逐层生成，复卷的变化区域及回绕规则见 `loom/samples.py`。

| 预置 | 标识 | 起点 | 点数 | 步距 |
|---|---|---|---|---|
| 横片 | sheet | 2,0,0 | 1,128,128 | 1,1,1 |
| 立片 | wall | 0,0,17 | 64,256,1 | 1,1,1 |
| 梳片 | comb | 3,24,1 | 1,128,128 | 1,1,4 |
| 针点 | needle | 0,0,0 | 64,8,2 | 1,32,511 |
| 厚片 | bulk | 0,0,0 | 8,256,128 | 1,1,4 |
| 卷角 | corner | 61,248,500 | 3,8,12 | 1,1,1 |

## 接口

向 `/loom/` 后接下表操作名发送 POST，请求体为 JSON 对象，类型为 `application/json`，最多 16384 字节。无需参数时传 `{}`。非法范围返回 422，实例或代次冲突返回 409。以下窗口可直接作为 `raw` 等操作的请求体。

```json
{"volume":"first","start":[3,24,1],"count":[1,128,128],"step":[1,1,4],"order":"zyx"}
```

| 操作 | 输入与返回 |
|---|---|
| catalog | 两卷 `first`、`second` 的内容摘要、预置窗口、轴序和档位 |
| plan | 传窗口，估算三档的位置读次数、文件字节及额外读取 |
| ranges | 窗口加 `mode`，可传 `skip`、`limit`。按文件偏移返回左闭右开区间，`next` 为空即结束 |
| preview | 窗口首个输出平面的等距抽样、完整结果的头尾值及摘要 |
| raw | 窗口原始字节。`X-Loom-` 前缀的响应头含 Instance、Epoch、Mode、Seq、Calls、Fetched、Bytes、Ms 和 Sha256 |
| locate | 窗口加 `index`，返回原坐标、文件字节偏移和点值 |
| distribution | 窗口全部点的最小值、最大值、均值和 16 个等宽桶 |
| compare | 窗口加 `mode`，顺序执行当前档和另一档，返回完整字节相等性及两次读数，不改变当前代 |
| state | 当前实例、进程、最近 32 代、在途、最近 24 次完成记录和计数 |
| receipt | `instance` 和 `seq`，在途或最近 256 次完成记录。未接入返回 404，已淘汰返回 410 |
| latency | 可选 `epoch` 和 `action`，默认当前代的 raw。最近 256 次完成记录中按代次与操作筛选，成功耗时按最近秩统计，失败单列 |
| switch | 传 `state.instance`、`state.current.epoch` 对应的 `instance`、`epoch` 和新 `mode`，返回新代及切换时在途请求号 |
| restore | 传 `instance`、`epoch` 和历史代号 `origin`。已淘汰返回 404，与当前同档返回 409 |

`exact` 精读，`row` 行读，`wide` 宽读。档位变化只影响随后接单的请求。`calls` 为位置读次数，`fetched` 为实际取回的文件字节，可能命中系统缓存。`ms` 从取数到输出摘要完成。回执 `elapsed_ms` 从登记到响应写出或失败，包含排队后的处理，不保证对端已读完。进程资源中 `disk_bytes` 是 Linux 内核统计的进程存储读取量，不能和请求的 `fetched` 混用。

## 回放与复核

下面前三条连接正在运行的服务。指定档位及 `--cross` 都会实际切档，请使用独立实例。最后两条在随机本地端口启动短期实例，不影响正在运行的服务。

```sh
python3 -m examples.replay --mode exact --workers 2 --cases sheet comb wall needle --repeat 12
python3 -m examples.replay --mode row --workers 2 --cases corner comb --volume second --order xzy
python3 -m examples.replay --mode exact --cross
python3 -m examples.walk ranges
python3 -m examples.walk restore
```

`--cross` 在两次厚片与连续横片并发时尝试切档，再发梳片。只有 `overlap` 非空且能与实际返回的序号对应，才说明读请求跨越了切换。`records` 是每次发送到完整接收的客户端观测，`summary` 按窗口和代次分组，`timeline` 按实例、代次和档位给出峰值并发、总字节和时间跨度。每个窗口出现一次算一轮序列，`--repeat` 指序列重复次数。容器内可用 `docker exec strataloom-local python3 -m examples.replay --mode exact --cross` 在回环地址观测。比较时固定机器、并发和输入，预热后重复，尾延迟按完整响应最近秩计算。

`python3 -m examples.walk` 后可接上表任一操作名。示例用于实际取数和查看回执。基线的自动化测试暂缓。
客户端 `occupied_ms` 表示本组至少一次请求尚未收完的累计时间。两个并发请求的重叠时间只计一次。
