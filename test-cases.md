# Test Cases for Expense Tracker App

This file contains ready-to-run test commands compatible with the existing mock data in `expenses.json` (varied incomes/expenses, categories like Food/Salary, dates in 2026). Use these to showcase features: list/filtering, add/delete, summaries, colors, nets.

Run from terminal with `python3 expenseTrack.py <command>`. Assumes app is set up (see README.md). Mock data covers:
- Incomes (green): Salary, Freelance, Bonus
- Expenses (red): Food, Transport
- Months: 01/2026 to 03/2026
- Categories for filters.

## 1. Basic List (All Items)
Shows table with type colors (green/red rows), full summaries (net totals).
```
python3 expenseTrack.py list
```
Expected: 6 items, net ~6250, per-month/type/cat breakdowns.

## 2. List by Category Filter
e.g., Food (2 expenses, red).
```
python3 expenseTrack.py list --category Food
```
Expected: 2 items, filtered summary (net -350 for Food).

## 3. List by Date Range Filter
MM-DD-YYYY inclusive (covers all 2026 mock data).
```
python3 expenseTrack.py list --daterange 01-01-2026 12-31-2026
```
Expected: All 6 items (or subset for narrower range).

## 4. Combined Filters (Category + Date Range)
Food in early 2026.
```
python3 expenseTrack.py list --category Food --daterange 01-01-2026 03-01-2026
```
Expected: 2 Food expenses.

## 5. Date Range with No Matches
```
python3 expenseTrack.py list --daterange 01-01-2024 12-31-2025
```
Expected: "No items found in date range..."

## 6. Invalid Date Range Error Handling
```
python3 expenseTrack.py list --daterange invalid-date 03-02-2025
```
Expected: Error msg for MM-DD-YYYY format.

## 7. Summary (Full/Unaffected by List Filters)
```
python3 expenseTrack.py summary
```
Expected: Net ~6250, per-type/month/cat.

## 8. Add Income (Green) and Re-List
```
python3 expenseTrack.py add --amount 100 --category Gift --note "Test income" --type income
python3 expenseTrack.py list --category Gift
```
Expected: Added (ID auto), green row, filtered summary.

## 9. Add Expense (Red, Default) and Filter
```
python3 expenseTrack.py add --amount 25 --category Food --note "Snack"
python3 expenseTrack.py list --category Food
```
Expected: 3 Food items now, updated net.

## 10. Delete and Verify
```
python3 expenseTrack.py delete --id 2
python3 expenseTrack.py list
```
Expected: ID 2 gone, summaries recalced.

## 11. Empty List (After Deletes)
Delete all via manual json edit or repeated delete, then:
```
python3 expenseTrack.py list
```
Expected: "No incomes or expenses found."

## 12. Help/Usage
```
python3 expenseTrack.py --help
python3 expenseTrack.py list --help
```
Expected: Shows --category, --daterange options.

## 13. Set Budget for Category
```
python3 expenseTrack.py set-budget --category Food --amount 300
```
Expected: Budget set msg (budgets.json created/updated).

## 14. Add Expense Exceeding Budget + Warning
(Uses mock Food; assumes budget 300 from test 13; exceeds with running total.)
```
python3 expenseTrack.py add --amount 100 --category Food --note "Overspend" --type expense
```
Expected: Added msg + "WARNING: Food expenses exceeded budget by X!" (error line with overage).

## 15. Summary with Budget Status
```
python3 expenseTrack.py summary
```
Expected: ... + "Budget Status (for expenses):" section showing WARNING overages (e.g., for Food) or under-budget.

## 16. Budget for Income Category (Ignored)
```
python3 expenseTrack.py set-budget --category Salary --amount 1000
python3 expenseTrack.py summary
```
Expected: Budget set, but no warning (incomes ignored; status under).

## 17. Negative Budget Error
```
python3 expenseTrack.py set-budget --category Food --amount -100
```
Expected: "Error: Budget amount must be positive."

## 18. Graph by Category
```
python3 expenseTrack.py graph --category
```
Expected: ASCII bar chart "Net Totals by Category" (e.g., Salary long # bar positive, Food - bar).

## 19. Graph by Time (Month)
```
python3 expenseTrack.py graph --time month
```
Expected: ASCII bar chart "Income/Expense by Month" (e.g., "2026-01 Inc: ####", "2026-01 Exp: --").

## 20. Graph Error (Invalid Args)
```
python3 expenseTrack.py graph
```
Expected: Error msg for --category or --time month.

## 21. Graph with Filter Combo
```
python3 expenseTrack.py list --category Food --daterange 01-01-2026 12-31-2026
python3 expenseTrack.py graph --category
```
Expected: Full cat chart (Food bar negative; list for context).

## 22. Insights Extremes
```
python3 expenseTrack.py insights
```
Expected: Strings like "Most expensive category: Salary -- XX% of total expenses.", "Highest single expense: ...", "Lowest single expense: ..."

## 23. Insights No Data
(Remove expenses or use empty json)
```
python3 expenseTrack.py insights
```
Expected: "No expenses found for insights."

## Notes
- Dates in mock JSON are 2026; adjust ranges for your tests.
- Colors (ANSI green/red) visible in terminal.
- Filters case-sensitive/exact; combine freely (e.g., list --category Food --daterange ...).
- Budgets apply to expenses only (incomes ignored); warnings in add/summary.
- Graphs are simple ASCII bars (positive #, neg - for exp); scales to data.
- Insights focus on expenses (cat % , high/low single); strings as specified.
- All commands preserve income/expense logic, migration, filters, etc.
- For full showcase: run sequentially or reset json/budgets from mock. (See README for details.)

These tests validate core capabilities end-to-end.