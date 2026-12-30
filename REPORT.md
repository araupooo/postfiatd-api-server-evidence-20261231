# API server layer in postfiatd — technical report

Pinned commit `0085a1ff885d6a446369cf73a4430f75af22be55`.
Synthetic model only; no live server, does not execute postfiatd.
Clio is an external read-API server; in-tree surface at the pin is
the RPC/websocket handler layer plus the gRPC proto definitions.

## Source map at the pin

- `src/xrpld/rpc/detail/Handler.cpp:93-99` — dispatch table maps
  method names to handlers (e.g. account_tx -> doAccountTx,
  account_info -> doAccountInfo, ledger -> doLedger).
- `src/xrpld/rpc/handlers/account/AccountTx.cpp` — account_tx
  handler (ledger range + marker pagination parameters).
- `src/xrpld/rpc/handlers/ledger/LedgerData.cpp` — ledger_data
  handler (marker-based pagination over ledger objects).
- `src/xrpld/rpc/handlers/ledger/Ledger.cpp` — ledger handler.
- `include/xrpl/proto/org/xrpl/rpc/v1/get_ledger_data.proto:6-8` —
  Clio-style GetLedgerData request with limit + marker fields;
  related protos under include/xrpl/proto/ define the gRPC read API
  consumed by Clio-style servers.

## Claims modelled

1. Dispatch: known methods route to named handlers; unknown, empty,
   and wrong-case methods map to an unknown-command error.
2. Marker pagination: marker encode/decode round-trips incl.
   max-uint32 ledger; pages chunk in order, next marker present
   until last page, exact-fit and empty pages have no marker.
3. Limit handling model: default when absent, non-positive invalid,
   clamped to a maximum.
4. Ledger-range validity: equal bounds valid, inverted/missing not.
5. Error mapping model for malformed account / bad ledger / unknown.
6. Subscription message shape (type + 64-hex ledger hash).

Evidence: logs/, MANIFEST.sha256, INDEX.md, ci-evidence.md,
bash verify_upstream.sh, CI incl. expected-failure tamper workflow.
