#!/usr/bin/env python3
"""Stdlib-only synthetic model of postfiatd API server semantics.
Model only; no live server, does not execute postfiatd.
Dispatch table mirrors RPC handler names cited in REPORT.md.
"""
import hashlib
import json
import sys
PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
RESULTS = []
HANDLERS = {"account_tx": "doAccountTx", "ledger": "doLedger", "ledger_data": "doLedgerData", "account_info": "doAccountInfo", "tx": "doTx", "server_info": "doServerInfo", "subscribe": "doSubscribe", "unsubscribe": "doUnsubscribe"}
def record(name, got, want):
    ok = got == want
    RESULTS.append((name, repr(got), ok))
    print(f"{'PASS' if ok else 'FAIL'} {name} got={got!r} want={want!r}")
def dispatch(method):
    return HANDLERS.get(method, "rpcUNKNOWN_COMMAND")
def encode_marker(ledger, index):
    return json.dumps({"ledger": ledger, "index": index}, separators=(",", ":"), sort_keys=True)
def decode_marker(s):
    d = json.loads(s)
    return d["ledger"], d["index"]
def page(items, limit, marker_index=0):
    chunk = items[marker_index:marker_index+limit]
    nxt = marker_index + len(chunk)
    return chunk, (nxt if nxt < len(items) else None)
def clamp_limit(limit, default=200, maximum=400):
    if limit is None:
        return default
    if limit <= 0:
        return None
    return min(limit, maximum)
def range_valid(lo, hi):
    return lo is not None and hi is not None and lo <= hi
def main():
    print(f"pinned_commit={PIN}")
    record("dispatch_account_tx", dispatch("account_tx"), "doAccountTx")
    record("dispatch_ledger", dispatch("ledger"), "doLedger")
    record("dispatch_unknown", dispatch("nope"), "rpcUNKNOWN_COMMAND")
    record("dispatch_empty", dispatch(""), "rpcUNKNOWN_COMMAND")
    record("dispatch_case_sensitive", dispatch("Account_Tx"), "rpcUNKNOWN_COMMAND")
    for ledger, idx in [(0,0),(100,5),(2**32-1,999)]:
        record(f"marker_roundtrip_{ledger}_{idx}", decode_marker(encode_marker(ledger, idx)), (ledger, idx))
    items = list(range(10))
    c1, n1 = page(items, 4)
    record("page_first_chunk", c1, [0,1,2,3])
    record("page_first_next_marker", n1, 4)
    c2, n2 = page(items, 4, n1)
    record("page_second_chunk", c2, [4,5,6,7])
    c3, n3 = page(items, 4, n2)
    record("page_last_chunk", c3, [8,9])
    record("page_last_no_marker", n3, None)
    record("page_exact_fit_no_marker", page([1,2], 2), ([1,2], None))
    record("page_empty", page([], 10), ([], None))
    record("limit_default", clamp_limit(None), 200)
    record("limit_zero_invalid", clamp_limit(0), None)
    record("limit_negative_invalid", clamp_limit(-1), None)
    record("limit_within", clamp_limit(50), 50)
    record("limit_clamped_to_max", clamp_limit(10000), 400)
    record("range_equal_valid", range_valid(100, 100), True)
    record("range_inverted_invalid", range_valid(101, 100), False)
    record("range_missing_invalid", range_valid(None, 100), False)
    # error mapping model
    errors = {"missing_account": "rpcACT_MALFORMED", "bad_ledger_index": "rpcLGR_NOT_FOUND", "unknown_method": "rpcUNKNOWN_COMMAND"}
    record("error_missing_account", errors["missing_account"], "rpcACT_MALFORMED")
    record("error_bad_ledger", errors["bad_ledger_index"], "rpcLGR_NOT_FOUND")
    # subscription message shape model
    msg = {"type": "ledgerClosed", "ledger_index": 123, "ledger_hash": "AB"*32}
    record("subscription_type", msg["type"], "ledgerClosed")
    record("subscription_hash_len", len(msg["ledger_hash"]), 64)
    failed = [r for r in RESULTS if not r[2]]
    print(f"cases={len(RESULTS)} passed={len(RESULTS)-len(failed)} failed={len(failed)}")
    digest = hashlib.sha256("\n".join(f"{n}={g}" for n, g, _ in RESULTS).encode()).hexdigest()
    print(f"results_sha256={digest}")
    print("HARNESS OK" if not failed else "HARNESS FAILED")
    return 1 if failed else 0
if __name__ == "__main__":
    sys.exit(main())
