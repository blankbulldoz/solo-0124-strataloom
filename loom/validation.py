class Rejection(Exception):
    def __init__(self, message, status=422):
        super().__init__(message)
        self.status = status


def number(value, low, high, label):
    if type(value) is not int or not low <= value <= high:
        raise Rejection(f"{label}应为 {low} 到 {high} 的整数")
    return value


def triple(body, name, low, high, label):
    items = body.get(name)
    if not isinstance(items, list) or len(items) != 3:
        raise Rejection(f"{label}须分别提供层、行、列三个值")
    return tuple(number(n, low, high, label) for n in items)


def choice(value, allowed, label):
    if not isinstance(value, str) or value not in allowed:
        raise Rejection(f"{label}不在可选范围内")
    return value
