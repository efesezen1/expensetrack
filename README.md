# Offline Income & Expense Tracker

A simple Python-based terminal application for tracking incomes and expenses offline. Items are stored in a JSON file (`expenses.json` for backward compatibility) with the following structure for each entry: `{id, date, type, category, amount, note}` (where `type` is 'income' or 'expense').

## Features
- **Add**: Add a new income or expense (amounts always positive; use `--type income` for incomes). For expenses, checks budget and shows WARNING if exceeded (with overage amount).
- **List**: Display all items in a table **with row coloring**: green rows for incomes, red rows for expenses. Supports `--category <name>` filter (e.g., `list --category Food` shows only Food items, with filtered summaries). Omit filter to show all.
- **Summary**: Comprehensive overview including net totals, per-month/type/category breakdowns (with appropriate colors) + budget status (warnings for overages per category).
- **set-budget**: Set budget for a category (expenses only; e.g., `set-budget --category Food --amount 400`).
- **graph**: Generate ASCII bar charts: `--category` for cat totals (net), `--time month` for monthly exp+inc (no external libs).
- **insights**: Shows extremes as strings: most/least expensive category (% of total), highest/lowest single expense (e.g., "Most expensive category: Food --40% total").
- **Delete**: Remove any item (income or expense) by ID
- **Backward compat**: Old expense-only data auto-migrated to `type: expense` (red)

## Setup
1. Ensure Python 3 is installed (use `python3` as `python` may not be available in some environments).
2. Make the script executable: `chmod +x expenseTrack.py`
3. Data files: `expenses.json` (transactions + mock), `budgets.json` (per-category budgets; auto-created on set).

**Note on colors**: 
- Rows/items colored by type: **incomes green** (`\033[32m`), **expenses red** (`\033[31m`) for easy distinction in table/per-type sections.
- Category colors (hash-based) still used in summaries for grouping.
- ANSI codes work in most terminals; may not render in non-TTY/logs (colors don't affect layout).

Budgets: Only for expenses (incomes ignored); warnings show overage $ when exceeded (in add/summary).

## Usage
Use the following commands (note: use `python3` as `python` may not be available):

### Add an income or expense
```
# Example for expense (red row, default)
python3 expenseTrack.py add --amount 2 --category Finance --note "2 adet cumhuriyet altini"

# Example for income (green row)
python3 expenseTrack.py add --amount 100 --category Salary --note "Monthly pay" --type income
```
Amounts are always positive; type determines sign in nets/colors.

### List all items
```
python3 expenseTrack.py list
```
Shows updated table with `Type` column; rows colored by type (**incomes green**, **expenses red**) for visual distinction. Followed by enhanced summaries (net totals etc.).

### List by category filter
```
python3 expenseTrack.py list --category Food
```
Filters to matching items only (e.g., Food from mock data); table + summaries reflect the subset (no matches shows message). Case-sensitive exact match.

### List by date range filter
```
python3 expenseTrack.py list --daterange 01-01-2026 12-31-2026
```
Filters items with dates in range (MM-DD-YYYY inclusive); combines with --category. See test-cases.md for more.

### Set budget for category
```
python3 expenseTrack.py set-budget --category Food --amount 400
```
Determines budget (expenses only); auto-checks on add/summary.

### Graph charts (ASCII bars)
```
# By category (net totals)
python3 expenseTrack.py graph --category

# By time (monthly exp + inc)
python3 expenseTrack.py graph --time month
```
Simple text bars (# positive/net, - for exp); scales to data. See test-cases.md for examples.

### Insights extremes
```
python3 expenseTrack.py insights
```
String outputs for extremes: most/least expensive category (% total), highest/lowest single expense. See test-cases.md.

### Show summary
```
python3 expenseTrack.py summary
```
Provides net total (income - expenses), per-month/type/category breakdowns, average (with type colors where relevant) + budget status (WARNING overage if exceeded). (Unfiltered; use list filters for subsets.)

### Delete item by ID
```
python3 expenseTrack.py delete --id 1
```

See [test-cases.md](test-cases.md) for full showcase commands (incl. filter combos, errors, budgets, add/delete, graphs, insights).

## Example Output (Budget Overage)
```
$ python3 expenseTrack.py set-budget --category Food --amount 300
Budget set for Food: 300 (warnings on exceed for expenses)

$ python3 expenseTrack.py add --amount 400 --category Food --note "Big shop" --type expense
Expense added successfully: ID 7
WARNING: Food expenses exceeded budget by 50.00!   # Error line with overage

$ python3 expenseTrack.py summary
...
Budget Status (for expenses):
  Food: WARNING: Food exceeded budget by 50.00!
  ...
```
(Full list without filter shows all mock data. Try date filters too.)

## Example ASCII Graph Output
```
$ python3 expenseTrack.py graph --category
Net Totals by Category (ASCII Bar Chart):
--------------------------------------------------
  Salary        : ################################################## (5000.0)
  Freelance     : ############### (1500.0)
  ...
  Food          : --- (-350.0)

$ python3 expenseTrack.py graph --time month
Income/Expense by Month (ASCII Bar Chart):
--------------------------------------------------
  2026-01 Inc   : ################################################## (5000.0)
  2026-01 Exp   : ---- (-400.0)
  ...
```
Charts scale automatically; #=positive/net, -=negative/exp.

## Example Insights Output
```
$ python3 expenseTrack.py insights
Most expensive category: Salary -- 80% of total expenses.
Least expensive category: Transport -- 2% of total expenses.
Highest single expense: 5000.0 (Salary on 2026-01-15, note: January paycheck)
Lowest single expense: 50.0 (Food on 2026-03-02, note: Dinner out)
```
String extremes as specified (focuses on expenses; % of total exp).

## Data File
Items (incomes/expenses) are persisted in `expenses.json` (with auto-migration for old expense-only data + mock test data); budgets in `budgets.json`. Manually edit or backup as needed.

## Development
The app uses standard Python libraries: `argparse`, `json`, `datetime`, `collections`. No external dependencies. Type-based row colors (green/red) use ANSI escape codes; summaries handle signed nets for income/expense + budget overages. List filters (--category, --daterange) apply to table/summaries; ASCII graphs for viz; insights for extremes. See test-cases.md for validation.

