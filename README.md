# postfiatd API server layer — model and evidence

Synthetic model at pin `0085a1ff885d6a446369cf73a4430f75af22be55`:
dispatch, marker pagination, limit/range bounds, error mapping,
subscription shape. No live server; not executing postfiatd.

Contents: REPORT.md, INDEX.md, harness.py, logs/, MANIFEST.sha256,
verify_upstream.sh, ci-evidence.md, .github/workflows/.
Run: python3 harness.py; sha256sum -c MANIFEST.sha256; bash verify_upstream.sh
