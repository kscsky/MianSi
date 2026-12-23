"""Validate all 99 chapters and verify every code_demo runs cleanly with Python stdlib."""
import io, contextlib, sys, traceback
from pathlib import Path
from importlib import import_module

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from courses import TRACK_TARGETS, DIAGRAM_TYPES


def validate_chapter(ch, track_name):
    required = [
        "id", "title", "question", "tags", "diagram",
        "intuition", "theory", "code_demo", "answer", "follow1", "follow2"
    ]
    for k in required:
        assert k in ch and ch[k], f"{ch.get('id', '?')}: missing {k}"
    cid = ch["id"]
    assert ch["diagram"] in DIAGRAM_TYPES, f"{cid}: unknown diagram {ch['diagram']}"

    # intuition
    for k in ("headline", "analogy", "speech"):
        assert ch["intuition"].get(k), f"{cid}: intuition missing {k}"
    # theory
    for k in ("headline", "points", "speech"):
        assert ch["theory"].get(k), f"{cid}: theory missing {k}"
    assert isinstance(ch["theory"]["points"], list) and len(ch["theory"]["points"]) >= 2

    # code_demo: execute line-by-line snapshots strictly!
    cd = ch["code_demo"]
    code_lines = cd["code"].strip("\n").splitlines()
    assert 4 <= len(code_lines) <= 24, f"{cid}: code_demo should be 4-24 lines, got {len(code_lines)}"
    steps = cd["steps"]
    assert len(steps) == 4, f"{cid}: code_demo needs exactly 4 steps, got {len(steps)}"

    # Execute whole code cleanly first (silence stdout)
    ns = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec("\n".join(code_lines), ns)

    # Also execute progressively up to each step's end line to capture real snapshot values
    values = []
    for idx, step in enumerate(steps):
        assert len(step) == 5, f"{cid}: step {idx} must be (start, end, label, expr, speech)"
        start, end, label, expr, speech = step
        assert 1 <= start <= end <= len(code_lines), f"{cid}: step {idx} bad lines {start}-{end} / {len(code_lines)}"
        try:
            prefix_ns = {}
            with contextlib.redirect_stdout(io.StringIO()):
                exec("\n".join(code_lines[:end]), prefix_ns)
            val = eval(expr, prefix_ns)
        except Exception as e:
            raise AssertionError(f"{cid} step {idx} ({start}-{end}, expr={expr!r}): {e}") from e
        values.append(str(val))
    # Ensure code has no obvious syntax/eval error
    # answer
    for k in ("headline", "speech", "points", "code"):
        assert ch["answer"].get(k), f"{cid}: answer missing {k}"
    assert len(ch["answer"]["points"]) >= 2
    # follow-ups
    for fk in ("follow1", "follow2"):
        for k in ("q", "a"):
            assert ch[fk].get(k), f"{cid}: {fk} missing {k}"
    return values


def validate_module(mod_name, track_name, expected):
    mod = import_module(f"courses.{mod_name}")
    items = mod.CHAPTERS
    assert len(items) == expected, f"{mod_name}: expected {expected}, got {len(items)}"
    ids = set()
    for ch in items:
        assert ch["id"] not in ids, f"duplicate id {ch['id']}"
        ids.add(ch["id"])
        vals = validate_chapter(ch, track_name)
    print(f"PASS {mod_name} ({track_name}): {len(items)} chapters validated.")


def main():
    targets = sys.argv[1:]
    if targets:
        for track_name, mod_name, expected in TRACK_TARGETS:
            if mod_name in targets:
                validate_module(mod_name, track_name, expected)
        return
    total = 0
    all_ids = set()
    for track_name, mod_name, expected in TRACK_TARGETS:
        mod = import_module(f"courses.{mod_name}")
        items = mod.CHAPTERS
        assert len(items) == expected, f"{mod_name}: expected {expected}, got {len(items)}"
        for ch in items:
            assert ch["id"] not in all_ids, f"duplicate id {ch['id']}"
            all_ids.add(ch["id"])
            validate_chapter(ch, track_name)
        total += len(items)
        print(f"PASS {mod_name}: {len(items)}")
    assert total == 99, f"Expected 99 total, got {total}"
    print(f"ALL {total} CHAPTERS VALIDATED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
