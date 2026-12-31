"""Read a single normalized lot from stdin. No file writes."""
import json
import sys
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation, localcontext


def number(value):
    if isinstance(value, (float, bool)):
        raise ValueError("请用十进制字符串或整数")
    n = Decimal(str(value))
    if not n.is_finite() or n < 0 or n > Decimal("1e16") or n.as_tuple().exponent < -10:
        raise ValueError("金额或数量超出本复算器支持范围")
    return n


def cents(value):
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def audit(data):
    with localcontext() as ctx:
        ctx.prec = 96
        scale = {"元": 1, "万元": 10000}[data["unit"]]
        if not isinstance(data["rows"], list) or not data["rows"] or not isinstance(data["totals"], dict) or not data["totals"]:
            raise ValueError("缺分项或总价来源")
        total = cents(number(data["batch"]) * scale)
        result = {}
        for row in data["rows"]:
            key = row["id"].strip().upper()
            qty = number(row["qty"])
            if not key or key in result or not row["model"].strip() or qty <= 0 or qty != int(qty):
                raise ValueError("编号重复、型号空白或台数异常")
            parts = row["parts"]
            if not isinstance(parts, list) or any(not isinstance(pair, list) or len(pair) != 2 for pair in parts):
                raise ValueError("配套项必须明确数量与单价")
            unit = cents((number(row["base"]) + sum(number(n)*number(v) for n,v in parts)) * scale)
            line = cents(qty * unit)
            delta = cents(number(row["quoted"]) * scale) - unit
            result[key] = {"model": row["model"], "unit": str(unit), "difference": str(delta), "line": str(line)}
            total += line
        return {"currency_unit":"元", "rows":result, "total":str(total),
                "differences":{k:str(cents(number(v)*scale)-total) for k,v in data["totals"].items()}}


if __name__ == "__main__":
    try:
        print(json.dumps(audit(json.load(sys.stdin, parse_float=Decimal)), ensure_ascii=False, indent=2))
    except (ValueError, KeyError, TypeError, AttributeError, InvalidOperation) as exc:
        sys.exit("待核：输入不完整或格式异常，请核对原表：" + str(exc))
