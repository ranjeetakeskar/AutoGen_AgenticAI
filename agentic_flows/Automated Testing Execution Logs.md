# Automated Testing Execution Logs

Dec 23, 2026 · @rkeskar

## 🎯 Test summary

**Objective:** Smoke test the GreenKart shopping flow against recent bugs in the CRD Jira project.

**Result:** ✅ 2 of 2 checks passed. Console errors were logged but not reviewed.

## 📈 Key findings

1. **CRD-4, search returns nothing (To Do):** ❌ Not reproduced. Searching “Brocolli” returned Brocolli - 1 Kg.
2. **CRD-3, coupon code invalid (Done):** ✅ Fix verified. The code applied with a 10% discount, taking ₹120 to ₹108.

## 🔁 End-to-end execution sequence

This is how the current script works. Steps 6 to 8 (Jira posting) are not part of the execution log below.

Team coordination: A RoundRobinGroupChat runs BugAnalyst and AutomationAgent in turn.
Bug retrieval: BugAnalyst retrieves the 5 most recent CRD bugs from Jira.
Test design: BugAnalyst identifies the affected features and writes a numbered smoke test.
Execution: AutomationAgent runs the test in the browser using Playwright MCP.
Validation: AutomationAgent compares the page with the expected results and reports PASS or FAIL.
Approval: The script asks Post these results to Jira? (y/n).
Reporting: On y, JiraReporter adds results to the related tickets.
Completion: JiraReporter lists the changed tickets and the script closes.

## 📋 Execution log

| Step | Agent | Action | Observed | Status |
| --- | --- | --- | --- | --- |
| 1 | BugAnalyst | Searched Jira for the 5 latest CRD bugs | 2 returned: CRD-4, CRD-3 | ✅ |
| 2 | BugAnalyst | Designed the smoke test and handed off | 2 flows: search, coupon | ✅ |
| 3 | AutomationAgent | Opened GreenKart | Page loaded, 1 console error | ⚠️ |
| 4 | AutomationAgent | Searched “Brocolli” | Brocolli - 1 Kg shown | ✅ |
| 5 | AutomationAgent | Added to cart | 1 item, ₹120 | ✅ |
| 6 | AutomationAgent | Opened cart and proceeded to checkout | Cart page loaded, 2 console errors in total | ⚠️ |
| 7 | AutomationAgent | Applied code rahulshettyacademy | “Code applied ..!” | ✅ |
| 8 | AutomationAgent | Checked totals | 10% discount, total ₹108 | ✅ |
| 9 | AutomationAgent | Took a screenshot | 1 image, after the coupon step only | ⚠️ |

## Final status

**Overall:** ✅ Both tested flows passed

**Verified:**

1. ✅ Homepage navigation
2. ✅ Product search
3. ✅ Add to cart
4. ✅ Checkout page access
5. ✅ Coupon application
6. ✅ Discount calculation

**Still open:**

- Review the 2 console errors.
- Capture a separate screenshot of the search results. The agent’s report cites the coupon-step image for it.

## 🔧 Technical details

- **Framework:** AutoGen agents (BugAnalyst, AutomationAgent)
- **Tools:** Atlassian MCP, Playwright MCP
- **Test type:** End-to-end smoke test
- **Site:** [GreenKart](https://rahulshettyacademy.com/seleniumPractise/#/)
- **Browser run time:** about 25 seconds, from page load to screenshot
- **Exit code:** 0
