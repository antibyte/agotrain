"""Deterministic coverage requests, never counted as generated or accepted data."""
from __future__ import annotations

from collections import Counter, defaultdict
import random

from .common import catalog, config, digest, canonical, write_jsonl, write_json, HOME

CONFUSIONS = [
    ["docker", "proxmox", "remote_control_shell"],
    ["email", "discord", "send_agodesk_chat"],
    ["filesystem", "workspace_search", "knowledge_graph", "core_memory"],
    ["home_assistant", "mqtt"],
]
VARIATIONS = ["typo", "colloquial", "keywords", "transcription", "code_switch"]
REPORTING = {
    "email": {"tool": "send_email", "selector": "", "value": ""},
    "discord": {"tool": "send_discord", "selector": "", "value": ""},
    "filesystem": {"tool": "filesystem", "selector": "operation", "value": "write_file"},
    "manage_notes": {"tool": "manage_notes", "selector": "operation", "value": "add"},
    "manage_journal": {"tool": "manage_journal", "selector": "operation", "value": "add"},
    "office_document": {"tool": "office_document", "selector": "operation", "value": "write"},
    "webdav": {"tool": "webdav", "selector": "operation", "value": "write"},
    "document_creator": {"tool": "document_creator", "selector": "operation", "value": "markdown_to_pdf"},
    "office_workbook": {"tool": "office_workbook", "selector": "operation", "value": "write"},
}


def allocation(total, weights):
    raw = {k: total * v / sum(weights.values()) for k, v in weights.items()}
    result = {k: int(v) for k, v in raw.items()}
    for k in sorted(raw, key=lambda k: (-(raw[k] - result[k]), k))[:total - sum(result.values())]:
        result[k] += 1
    return result


def _op_key(ref):
    return ref["tool"], ref.get("selector", ""), str(ref.get("value", ""))


def build_schedule(cat=None, cfg=None):
    cat, cfg = cat or catalog(), cfg or config()
    rng = random.Random(cfg["seed"])
    manuals = [m["id"] for m in cat["manuals"]]
    operations = defaultdict(list)
    for tool in cat["tools"]:
        if tool.get("manual_id"):
            for op in tool.get("operations") or [{"selector": "", "value": ""}]:
                operations[tool["manual_id"]].append({"tool": tool["name"], **op})
    cursor = Counter()
    covered = set()  # operation keys already planned in training
    primary_counts = Counter()
    reporting = [mid for mid in manuals if mid in REPORTING]
    result = []
    other = cfg["languages"][2:]
    kinds_all = [kind for kind, count in allocation(sum(cfg["groups"].values()), cfg["kind_weights"]).items() for _ in range(count)]
    rng.shuffle(kinds_all)
    kind_position = 0
    for split, count in cfg["groups"].items():
        if count % len(other):
            raise ValueError("group count must divide evenly across secondary languages")
        per_language = count // len(other)
        if split == "train":
            # Reporting/storage manuals also receive secondary coverage; reserve
            # primary capacity for manuals that cannot appear there.
            minimum = cfg["minimum_manual_train"].get("other", 4) * len(set(manuals) - REPORTING.keys())
            starts = [kind_position + li * per_language for li in range(len(other))]
            positive_counts = [sum(k != "none" for k in kinds_all[start:start + per_language]) for start in starts]
            for li, start in enumerate(starts):
                while positive_counts[li] < minimum:
                    donor = next((di for di, n in enumerate(positive_counts) if n > minimum), None)
                    if donor is None:
                        raise ValueError("training budget cannot cover every manual in every language")
                    empty = next(i for i in range(start, start + per_language) if kinds_all[i] == "none")
                    source = next(i for i in range(starts[donor], starts[donor] + per_language) if kinds_all[i] != "none")
                    kinds_all[empty], kinds_all[source] = kinds_all[source], kinds_all[empty]
                    positive_counts[li] += 1
                    positive_counts[donor] -= 1
            # Manuals with more operations than their per-language minimum primaries
            # reach (yepapi: 108) need extra primary rows. Reserve that many positive
            # groups from the held-out splits; the global kind quotas stay exact.
            reach = cfg["minimum_manual_train"].get("other", 4) * len(other)
            extra = sum(max(0, len(operations[mid]) - reach) for mid in manuals if mid not in REPORTING)
            train_end = kind_position + len(other) * per_language
            for li, start in enumerate(starts):
                while positive_counts[li] < minimum + -(-extra // len(other)):
                    empty = next((i for i in range(start, start + per_language) if kinds_all[i] == "none"), None)
                    source = next((i for i in range(train_end, len(kinds_all)) if kinds_all[i] != "none"), None)
                    if empty is None or source is None:
                        break
                    kinds_all[empty], kinds_all[source] = kinds_all[source], kinds_all[empty]
                    positive_counts[li] += 1
        for li, language in enumerate(other):
            per_language = count // len(other)
            kinds = kinds_all[kind_position:kind_position + per_language]
            kind_position += per_language
            positive = 0
            manual_counts = Counter()
            for i, kind in enumerate(kinds):
                primary = manuals[(positive + li * 37) % len(manuals)] if kind != "none" else None
                if primary and split == "train":
                    # Connected secondary manuals also satisfy language coverage;
                    # spend the freed primary slots on uncovered operations.
                    minimum = cfg["minimum_manual_train"].get(language, 4)
                    if primary in REPORTING or manual_counts[primary] >= minimum:
                        pending = next((mid for mid in manuals if mid not in REPORTING and manual_counts[mid] < minimum), None)
                        if pending is None:
                            pending = next((mid for mid in manuals if manual_counts[mid] < minimum), None)
                        if pending:
                            primary = pending
                        else:
                            # Later languages still give every non-reporting manual its
                            # minimum primaries, and each of those covers a new operation;
                            # spend this slack only on operations they cannot reach.
                            later = (len(other) - li - 1) * minimum
                            debt = {mid: sum(_op_key(op) not in covered for op in operations[mid])
                                    - (0 if mid in REPORTING else later) for mid in manuals}
                            if max(debt.values()) > 0:
                                primary = max(manuals, key=lambda mid: (debt[mid], mid))
                            elif reporting:
                                # Nothing is left uncovered: the reporting families
                                # otherwise appear only as secondaries, so they get
                                # the remaining primary rows.
                                primary = min(reporting, key=lambda mid: (primary_counts[mid], mid))
                if primary and split == "train":
                    primary_counts[primary] += 1
                selected = []
                if primary:
                    positive += 1
                    selected = [primary]
                    if kind == "multi":
                        # Connected reporting/storage workflows avoid random,
                        # unrelated integrations being forced into one request.
                        choices = [m for m in REPORTING if m != primary]
                        selected += rng.sample(choices, 1 + (i % 7 == 0) + (i % 17 == 0))
                refs = []
                for mid in selected:
                    manual_counts[mid] += 1
                    if mid != primary and mid in REPORTING:
                        ref = REPORTING[mid]
                        if split == "train" and _op_key(ref) in covered:
                            # Secondaries far exceed the language minimum; once the storage
                            # operation is planned, let them cover the family's others once.
                            ref = next((op for op in operations[mid] if _op_key(op) not in covered), ref)
                        refs.append(ref)
                    else:
                        ops = operations[mid]
                        # Training takes the next operation no earlier group covered; a
                        # reporting manual's storage operation is covered by secondaries.
                        offset = next((k for k in range(len(ops)) if _op_key(ops[(cursor[mid] + k) % len(ops)]) not in covered), 0) if split == "train" else 0
                        refs.append(ops[(cursor[mid] + offset) % len(ops)])
                        cursor[mid] += offset + 1
                if split == "train":
                    covered.update(_op_key(ref) for ref in refs)
                result.append({"group_id": f"{split}-{language}-{i:04d}", "split": split,
                               "language": language, "kind": kind, "manual_ids": selected,
                               "confusable_manual_ids": sorted({mid for cluster in CONFUSIONS if primary in cluster for mid in cluster if mid in manuals and mid not in selected}) if kind == "confusable" else [],
                               "operation_refs": refs, "variation": VARIATIONS[(i // 3) % 5] if i % 3 == 0 else "natural",
                               "challenge": False, "seed": rng.randrange(2**31)})
            if split == "train" and any(manual_counts[mid] < cfg["minimum_manual_train"].get(language, 4) for mid in manuals):
                raise ValueError("training budget cannot cover every manual in every language")
    hard = [g for g in result if g["split"] == "test" and g["kind"] in ("multi", "confusable", "context")]
    rng.shuffle(hard)
    if len(hard) * 4 < cfg["challenge_rows"]:
        raise ValueError("insufficient challenge groups")
    for group in hard[:cfg["challenge_rows"] // 4]:
        group["challenge"] = True
    return result


def summary(groups):
    return {"groups": len(groups), "requested_rows": 4 * len(groups), "accepted_rows": 0,
            "split_groups": dict(Counter(g["split"] for g in groups)),
            "split_rows": {s: dict(Counter(lang for g in groups if g["split"] == s for lang in ["de", "de", "en", g["language"]])) for s in ("train", "validation", "test")},
            "kind_groups": dict(Counter(g["kind"] for g in groups)),
            "challenge_rows": 4 * sum(g["challenge"] for g in groups),
            "schedule_sha256": digest(canonical(groups))}


def main():
    groups = build_schedule()
    write_jsonl(HOME / "generated" / "requests.jsonl", groups)
    write_json(HOME / "schedule_manifest.json", summary(groups))
    print(canonical(summary(groups)))


if __name__ == "__main__":
    main()
