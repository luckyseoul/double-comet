"""Re-run orders 21..43 on wider intervals, without any balanced-product tests."""
from pathlib import Path

src = Path(__file__).with_name("verify.py").read_text(encoding="utf-8")
for old, new in [
        ("if u*P[a//2]", "if False and u*P[a//2]"),
        ("if not any((b", "if False and not any((b"),
        ("if not survives(s, v, Y):", "if False:"),
        ("F//256", "F//64"),
        ("range(21, 200)", "range(21, 44)"),
        ("PASS 21..199", "STRESS PASS 21..43")]:
    if src.count(old) != 1:
        raise RuntimeError("unexpected verifier version")
    src = src.replace(old, new)
exec(compile(src, "wider_intervals.py", "exec"), {"__name__": "__main__"})
