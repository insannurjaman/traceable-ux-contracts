---
name: submit-retry
description: Assess pending submission, duplicate actions, recoverable failure and retry from a redacted interaction trace.
---
# Pending and retry state
A slow or failing request should not produce duplicate writes or strand the user. Agree on the intended action idempotency contract with the backend owner.
- Record an initial submission followed by a rapid duplicate activation. For this example contract, both activations produce exactly one dispatched request while pending.
- After a simulated failure, show an intelligible recoverable error and enable a deliberate retry. Retain valid entered data; record preservation as a boolean rather than collecting contents.
- One retry should dispatch exactly one additional request. A successful completion should resolve pending state and provide feedback.
- This trace contract is a client-side regression check. It does not prove server-side idempotency, transaction isolation or production reliability; verify those separately.
