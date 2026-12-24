---
name: dialog-focus
description: Assess modal keyboard focus entry, cycling and restoration from a redacted interaction trace.
---
# Modal keyboard focus contract
A modal keyboard focus regression risks leaving a user unable to complete or dismiss a dialog. Record the trigger, the first focused element after opening, each Tab or Shift+Tab destination during the dialog, and the focus destination after Escape. Use opaque element IDs, not labels or entered data.
- After open, focus belongs to an operable element inside the modal (or a suitable programmatically focusable heading).
- While the modal is open, tabbing must not move into the inert background. Test both directions, and demonstrate that all expected controls are reachable.
- On dismiss, restore focus to the opener if it still exists. If the opener was deleted or disabled, define and test a logical successor. Never silently focus the document body.
- The verifier's fixture contract checks a declared expected order and final target. It does not prove actual focus visibility, assistive technology behavior, or accessibility compliance. Capture a browser trace and conduct keyboard and screen reader review independently.
