from .geometry import AXES


def select_rows(data, span, window):
    if not span.rows:
        return data
    stride = 2 * window.step[2]
    width = (window.count[2] - 1) * stride + 2
    if stride == 2 and len(span.rows) == 1:
        return data
    output = bytearray()
    for start in span.rows:
        row = data[start : start + width]
        if stride == 2:
            output.extend(row)
        else:
            chosen = bytearray(2 * window.count[2])
            chosen[::2] = row[::stride]
            chosen[1::2] = row[1::stride]
            output.extend(chosen)
    return output


def permute(data, window):
    if window.order == AXES:
        return bytes(data)
    # 以本机字为搬运单位，原样保留两个字节的相对位置。
    source = memoryview(data).cast("H")
    result = bytearray(len(data))
    target = memoryview(result).cast("H")
    _, ny, nx = window.count
    strides = dict(z=nx * ny, y=nx, x=1)
    a, b, c = (strides[k] for k in window.order)
    outer, middle, inner = window.shape
    dest = 0
    for i in range(outer):
        for j in range(middle):
            head = i * a + j * b
            target[dest : dest + inner] = source[head : head + inner * c : c]
            dest += inner
    return bytes(result)
