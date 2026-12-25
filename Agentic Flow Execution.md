# Agentic Flow Execution

Dec 24, 2026 · @rkeskar

## 🎯 Test summary

**Objective:** Run the end-to-end registration flow: fetch data from MySQL, register and log in through the API, then record the user in Excel.

**Result:** ✅ 1 of 1 test passed. Two errors occurred along the way, and the agents recovered from both.

## 📈 Key findings

1. **Login order:** ✅ Login was sent after registration returned, and both got status 200.
2. **Excel save:** ✅ A new newdata.xlsx was created, and the row was written and read back.
3. **SQL error:** ⚠️ The first query failed because id\_number was ambiguous. The retry succeeded.
4. **Excel range error:** ⚠️ The first write used 9 columns for 8 values. The retry succeeded.
5. **Phone format:** ⚠️ Excel holds 111-222-3333, but 1112223333 was the value registered.

## 📋 Execution log

| Step | Agent | Action | Observed | Status |
| --- | --- | --- | --- | --- |
| 1 | DatabaseAgent | Queried a random record | Ambiguous column error | ⚠️ |
| 2 | DatabaseAgent | Retried the query | USER004, Alice Brown | ✅ |
| 3 | APIAgent | Sent the registration request | 200, Registered Successfully | ✅ |
| 4 | APIAgent | Sent the login request | 200, Login Successfully | ✅ |
| 5 | ExcelAgent | Read the sheet | 8 headers found | ✅ |
| 6 | ExcelAgent | Wrote to range A2:I2 | Rejected: 8 values for 9 columns | ⚠️ |
| 7 | ExcelAgent | Wrote to range A2:H2 | Values written | ✅ |
| 8 | ExcelAgent | Read the row back | Row matched what was written | ✅ |
| 9 | ExcelAgent | Reported completion | REGISTRATION PROCESS COMPLETE | ✅ |

## Final status

**Overall:** ✅ Passed

## 🔧 Technical details

- **Framework:** AutoGen agents (DatabaseAgent, APIAgent, ExcelAgent), run with pytest
- **Tools:** MySQL MCP, REST API MCP, Excel MCP
- **Test type:** End-to-end test
- **API:** [rahulshettyacademy.com](https://rahulshettyacademy.com/)
- **Test run time:** 32.62 seconds
- **Exit code:** 0
