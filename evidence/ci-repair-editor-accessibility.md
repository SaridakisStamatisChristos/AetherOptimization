# Browser acceptance repair

Revision 66b18ed151501e4a5ad152b3b39d8d3bfabd8393, run 47502788001. Ubuntu and Windows 3.11 passed. Both 3.12 lanes failed at tests/browser_smoke.py:182, exact label lookup for Sense in the blank-model LP construction. Earlier gallery and relaxation checks completed.

Independent local reproduction on Chromium: a nested <label>Sense<select><option>min</option><option>max</option></select></label> yields zero exact Playwright get_by_label("Sense") matches. Adding aria-label="Sense" yields one exact combobox role/name match and successful selection of max. This is a label/interaction contract issue, not a solver defect.

Repair: explicit accessible names for dynamically generated variable and model controls, wait for the blank model validation completion, reject stale validation responses if the model changed during the request, use role/name selection and assert the resulting form-built model coefficients/bounds before solving. No acceptance assertions removed, no tolerance or CSP changes.

Local reproduction is limited to the label behavior, not an installed full repository browser run. Exact repaired revision native qualification is required.
