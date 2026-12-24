# Traceable UX Contracts

An offline agent knowledge pack for reviewing modal focus, form error recovery, and pending/retry state. This is an original Lane 3 candidate for [Knolo Open-Source Challenge #294](https://github.com/HiveForensics-AI/knolo-core/issues/294).

## What this does

An agent can detect contract failures from a small redacted interaction trace and retrieve targeted remediation guidance from a pinned local Knowledge Image. Each guidance lookup produces a portable Knolo receipt: the reviewer can replay it without an API key, model, service, or source application's data. The optional Chromium lab captures actual browser events from two deliberately synthetic UI variants, rather than presenting invented browser results.

| Contract | Fixed fixture | Intentionally broken fixture |
| --- | --- | --- |
| Modal focus | Entry, both Tab directions, and restoration pass | Escape, order and restoration errors detected |
| Form error recovery | Visible/associated errors, declared focus, preservation and clearing pass | Missing error/association, incorrect focus and lost input detected |
| Pending and retry | Single pending dispatch, failure feedback, deliberate retry, completion pass | Duplicate writes at client boundary, lost draft, unavailable retry and unresolved flow detected |

The evaluator checks explicit contracts, not universal rules. A passing trace does not establish WCAG compliance, correct screen-reader announcements, backend idempotency or the absence of other defects. Fixtures are synthetic, no real user inputs or proprietary design files are included. The browser trace stores opaque IDs, counts and booleans, never the entered values. Knolo receipts establish integrity of policy-aware guidance retrieval; they **do not prove** that the guidance is correct or that the browser ran. The topic binding catches swaps under the included trusted manifest; the manifest/report itself is not cryptographically signed.

## Reproduce

Prerequisites: Node.js 20+ (tested Node 24), npm and Python 3.10+. Only initial dependency installation needs network.

```sh
npm ci --ignore-scripts --no-audit --no-fund
python3 -m unittest -v
python3 demo.py
python3 verify_report.py
```

To reproduce the browser trace, install Python Playwright and its Chromium distribution, then run:

```sh
python3 -m pip install playwright
python3 -m playwright install chromium
python3 browser_check.py
python3 verify_report.py
```

If a compatible Chromium binary is already available, set `CHROMIUM_PATH` to its path. The browser test blocks all HTTP(S) page requests. You can also open `interactions.html?mode=fixed` and `interactions.html?mode=broken` locally.

Build the Knowledge Image from the original guidance (only the three public skills are included). This replaces the previous image, so regenerate receipts immediately after rebuilding:

```sh
python3 build_pack.py
python3 demo.py
python3 verify_report.py
```

The scripts use the challenge's pinned npm versions, @knolo/box 0.1.2, @knolo/mcp 0.2.4, and @knolo/cli 6.2.11. No hub upload or model call is performed.

## Existing pinned proof

Verify and cite any included receipt directly. Example:

```sh
node node_modules/@knolo/cli/bin/knolo.mjs receipt verify evidence/dialog-focus.receipt.json --pack evidence/skills.v5
node node_modules/@knolo/cli/bin/knolo.mjs receipt cite evidence/dialog-focus.receipt.json --pack evidence/skills.v5
```

- SHA-256: `1e9a2b5f4b8512a81ee35a860f9afcb8705b08c8a8fad2b17ef49625aab30185`
- stateRoot: `sha256-6b857a42898d4c5d96a6a0e5cadf1a27ab3995e3a785581d452cf8889bbc9474`
- `evidence/verified-browser-report.json` combines the six captured contract assessments and verified guidance citations.
- The pack was verified by three real MCP searches plus portable receipt verification and citation. A one-byte modified image was rejected. All six cross-topic substitutions were rejected. Eight Python unit tests passed; all three fixed Chromium scenarios passed, and all three intentionally regressed scenarios failed as expected. Tests run on Linux only.

## Source map

- `skills/`: three original domain guidance notes.
- `qa.py`, `fixtures.json`, `test_qa.py`: deterministic contract evaluator, synthetic traces and tests.
- `interactions.html`, `browser_check.py`: browser lab and redacted trace capture.
- `build_pack.py`, `demo.py`, `verify_report.py`: image build, genuine MCP query receipts, and evidence/report verification.
- `evidence/`: image, policy, pins, portable receipts, and JSON test results.

License: Apache-2.0 (see LICENSE). This original example was authored and tested with an OpenAI AI assistant. The human entrant, Insan Nurjaman (@insannurjaman), approved its publication and submission under Apache-2.0. No claim of human-only authorship is made. Knolo package usage follows the official [pack share guide](https://github.com/HiveForensics-AI/knolo-core/blob/main/docs/guides/pack-share-mount.md) and [receipt guide](https://github.com/HiveForensics-AI/knolo-core/blob/main/docs/guides/receipt-bundle.md).
