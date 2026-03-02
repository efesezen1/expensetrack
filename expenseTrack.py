#!/usr/bin/env python3

import argparse
import json
import os
from datetime import datetime
from collections import defaultdict

# Data files relative to cwd (user's tracker data)
DATA_FILE = 'expenses.json'
BUDGET_FILE = 'budgets.json'  # Per-category budgets for expenses (incomes ignored for budgeting)

def load_expenses():
    """Load transactions from JSON file. Return empty list if file doesn't exist.
    Includes migration for backward compat: old entries (pre-income support) default to 'expense' type.
    """
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, 'r') as f:
            expenses = json.load(f)
        # Data migration: ensure 'type' field (income/expense); default to expense for old data
        # Persist migration to JSON for future loads
        updated = False
        for e in expenses:
            if 'type' not in e or e['type'] not in ('income', 'expense'):
                e['type'] = 'expense'
                updated = True
        if updated:
            save_expenses(expenses)  # Save migrated data
        return expenses
    except (json.JSONDecodeError, IOError):
        return []

def save_expenses(expenses):
    """Save expenses to JSON file."""
    try:
        with open(DATA_FILE, 'w') as f:
            json.dump(expenses, f, indent=4)
    except IOError as e:
        print(f"Error saving expenses: {e}")


def load_budgets():
    """Load budgets from JSON file (dict of category: budget_amount).
    Return empty dict if file doesn't exist. Budgets apply to expenses only.
    """
    if not os.path.exists(BUDGET_FILE):
        return {}
    try:
        with open(BUDGET_FILE, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}


def save_budgets(budgets):
    """Save budgets dict to JSON file."""
    try:
        with open(BUDGET_FILE, 'w') as f:
            json.dump(budgets, f, indent=4)
    except IOError as e:
        print(f"Error saving budgets: {e}")


def get_category_overage(category, expenses):
    """Compute overage for a category's expenses vs budget (if set).
    Returns overage amount (>0 if exceeded) or 0. Incomes ignored for budgeting.
    """
    budgets = load_budgets()
    if category not in budgets:
        return 0.0  # No budget set
    budget = budgets[category]
    # Sum only expenses (type=expense) for category
    cat_total_exp = sum(e['amount'] for e in expenses if e.get('category') == category and e.get('type') == 'expense')
    overage = cat_total_exp - budget
    return max(overage, 0.0)


def generate_id(expenses):
    """Generate next unique ID for expense."""
    if not expenses:
        return 1
    return max(e.get('id', 0) for e in expenses) + 1


def get_type_color(expense_type):
    """Assign color for row/type: green for 'income', red for 'expense'.
    Per request: incomes row green, expenses row red. Uses ANSI (stdlib only).
    """
    if expense_type == 'income':
        return '\033[32m'  # green
    return '\033[31m'  # red for expense (default)


def get_category_color(category):
    """Assign consistent ANSI color for a category using a hash-based palette.
    Used in summaries for visual grouping (kept for compatibility).
    Colors: red, green, yellow, blue, magenta, cyan.
    """
    colors = [
        '\033[31m',  # red
        '\033[32m',  # green
        '\033[33m',  # yellow
        '\033[34m',  # blue
        '\033[35m',  # magenta
        '\033[36m',  # cyan
    ]
    # Consistent color per category via hash
    idx = hash(category) % len(colors)
    return colors[idx]


def reset_color():
    """ANSI reset code."""
    return '\033[0m'


def print_ascii_bar_chart(title, data_dict, max_width=50):
    """Generate simple ASCII bar chart using stdlib (no deps).
    Scales bars to max_width; supports net values (handles negative for exp).
    Used for category/time graphs.
    """
    if not data_dict:
        print(f"No data for {title}.")
        return
    print(f"\n{title} (ASCII Bar Chart):")
    print("-" * (max_width + 20))
    # Find max abs value for scaling (handle neg)
    max_val = max(abs(v) for v in data_dict.values()) or 1
    for label, value in sorted(data_dict.items(), key=lambda x: abs(x[1]), reverse=True):
        # Bar length scaled; # for positive, - for neg
        bar_len = int((abs(value) / max_val) * max_width)
        bar = '#' * bar_len if value >= 0 else '-' * bar_len
        print(f"  {label:<15}: {bar} ({value})")
    print("-" * (max_width + 20))


def main():
    # Updated for CLI package
    parser = argparse.ArgumentParser(description='Tracker - Offline Income & Expense CLI Tool')
    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # Add command (now supports incomes/expenses)
    # Usage e.g.: ... add --amount 100 --category Salary --note "Monthly pay" --type income
    # or --type expense (default) for expenses. Budget overage checked for expenses.
    add_parser = subparsers.add_parser('add', help='Add a new income or expense')
    add_parser.add_argument('--amount', type=float, required=True, help='Amount (always positive)')
    add_parser.add_argument('--category', required=True, help='Category (e.g., Salary, Food)')
    add_parser.add_argument('--note', required=True, help='Note or description')
    add_parser.add_argument('--type', choices=['income', 'expense'], default='expense',
                            help='Type: income (green row) or expense (red row); defaults to expense')

    # Set-budget command: user determines budget per category (for expenses only)
    # e.g.: set-budget --category Food --amount 400
    # If expenses exceed, warning shown on add/summary
    budget_parser = subparsers.add_parser('set-budget', help='Set budget for a category (expenses only)')
    budget_parser.add_argument('--category', required=True, help='Category to budget (e.g., Food)')
    budget_parser.add_argument('--amount', type=float, required=True, help='Budget amount (must be positive)')

    # List command (updated for incomes/expenses + filters)
    # e.g.: list --category Food to filter (case-sensitive)
    # or list --daterange 01-01-2026 12-31-2026 (MM-DD-YYYY, inclusive)
    # Filters can combine; omit for all
    list_parser = subparsers.add_parser('list', help='List incomes/expenses (filter by --category and/or --daterange)')
    list_parser.add_argument('--category', help='Filter by category (e.g., Food, Salary); omit to show all')
    list_parser.add_argument('--daterange', nargs=2, metavar=('START', 'END'),
                             help='Filter by date range (MM-DD-YYYY format, inclusive; e.g., 01-01-2026 12-31-2026)')

    # Summary command (updated for net totals)
    subparsers.add_parser('summary', help='Show summary of incomes/expenses (net, per type/month/category)')

    # Delete command
    delete_parser = subparsers.add_parser('delete', help='Delete an income or expense by ID')
    delete_parser.add_argument('--id', type=int, required=True, help='ID of the item to delete')

    # Graph command for charts (ASCII text-based; no external libs)
    # e.g.: graph --category for cat bars; graph --time month for monthly exp/inc bars
    graph_parser = subparsers.add_parser('graph', help='Generate ASCII charts (by category or time)')
    graph_parser.add_argument('--category', action='store_true', help='Bar chart by category totals (net)')
    graph_parser.add_argument('--time', choices=['month'], help='Bar chart by time period (e.g., month for exp+inc)')

    # Insights command for extremes (string outputs)
    # e.g.: insights shows most expensive category % , highest/lowest single
    subparsers.add_parser('insights', help='Show spending insights and extremes (categories, single items)')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    # Load with migration for type field
    # Budgets loaded on-demand via helpers
    expenses = load_expenses()

    if args.command == 'set-budget':
        # Task: user determines budget for category
        # Error handling: positive amount only; applies to expenses
        if args.amount <= 0:
            print("Error: Budget amount must be positive.")
            return
        budgets = load_budgets()
        budgets[args.category] = args.amount
        save_budgets(budgets)
        print(f"Budget set for {args.category}: {args.amount} (warnings on exceed for expenses)")

    elif args.command == 'add':
        # Create entry with type (income/expense); amount always positive
        expense = {
            'id': generate_id(expenses),
            'date': datetime.now().isoformat(),
            'category': args.category,
            'amount': args.amount,
            'note': args.note,
            'type': args.type  # income (green) or expense (red)
        }
        expenses.append(expense)
        save_expenses(expenses)
        type_label = 'Income' if args.type == 'income' else 'Expense'
        print(f"{type_label} added successfully: ID {expense['id']}")

        # Budget check for expenses (task): show prominent warning line if exceeded, with overage $
        # Uses running total post-add; red ANSI for visibility
        if args.type == 'expense':
            overage = get_category_overage(args.category, expenses)
            if overage > 0:
                # Error/warning line as requested: red, how much exceeded
                red = '\033[31m'  # red for warning
                reset = '\033[0m'
                print(f"{red}WARNING: {args.category} expenses exceeded budget by {overage:.2f}!{reset}")

    elif args.command == 'list':
        # Get optional filters from args (added to list_parser)
        # --category: exact match (case-sensitive)
        # --daterange START END: MM-DD-YYYY inclusive (e.g., 01-01-2026 12-31-2026)
        # Can combine both; omit for full list
        filter_cat = getattr(args, 'category', None)
        daterange = getattr(args, 'daterange', None)

        # Start with full list
        filtered_expenses = expenses

        # Apply category filter if provided
        if filter_cat:
            filtered_expenses = [e for e in filtered_expenses if e.get('category') == filter_cat]

        # Apply date range filter if provided (parse MM-DD-YYYY; inclusive)
        if daterange:
            try:
                start_str, end_str = daterange
                # Parse to date objects (ignore time)
                start_date = datetime.strptime(start_str, '%m-%d-%Y').date()
                end_date = datetime.strptime(end_str, '%m-%d-%Y').date()
                # Filter: convert ISO date str to date, inclusive range
                filtered_expenses = [
                    e for e in filtered_expenses
                    if start_date <= datetime.fromisoformat(e['date']).date() <= end_date
                ]
            except (ValueError, TypeError) as e:
                # Error handling for invalid format
                print(f"Error: Invalid date range. Use MM-DD-YYYY format (e.g., 01-01-2026 12-31-2026). Details: {e}")
                return

        # No matches msg (handles combined filters)
        if not filtered_expenses:
            msg = "No items found"
            if filter_cat:
                msg += f" for category: {filter_cat}"
            if daterange:
                msg += f" in date range: {' '.join(daterange)}"
            print(msg + ".")
            return

        # Table header (no color)
        print("ID | Date | Type | Category | Amount | Note")
        print("-" * 60)

        # Rows colored by type: green for income, red for expense (full row for visibility)
        # Category color kept in summary only to avoid over-coloring table
        for e in filtered_expenses:
            date = e['date'][:10]  # Show only date part
            # Get type color for row (per request)
            tcolor = get_type_color(e.get('type', 'expense'))
            reset = reset_color()
            # Apply color to key fields (type, amount, category) for readability; escape codes don't break layout much
            print(f"{e['id']} | {date} | {tcolor}{e.get('type', 'expense')}{reset} | {tcolor}{e['category']}{reset} | {tcolor}{e['amount']}{reset} | {e['note']}")

        # Summaries at end: use filtered_expenses for views (category/date filtered e.g., list --category Food --daterange ...)
        # Summaries reflect the filtered subset (net etc.); full data if no filters
        # Note: summaries only shown for list command
        print("\n" + "=" * 60)
        print("SUMMARY:")

        # Totals per month (group by YYYY-MM, net) - filtered
        print("Totals per month (net):")
        month_sum = defaultdict(float)
        for e in filtered_expenses:
            # Parse date to YYYY-MM
            dt = datetime.fromisoformat(e['date'])
            month_key = dt.strftime('%Y-%m')
            amt = e['amount'] if e.get('type') == 'income' else -e['amount']
            month_sum[month_key] += amt
        for month, amt in sorted(month_sum.items()):
            print(f"  {month}: {amt}")

        # Totals per category (keeps category colors; net if mixed but typically per-type)
        # For filter, this will highlight the selected cat
        print("Totals per category:")
        cat_sum = defaultdict(float)
        for e in filtered_expenses:
            # Amount signed by type for net
            amt = e['amount'] if e.get('type') == 'income' else -e['amount']
            cat_sum[e['category']] += amt
        for cat, amt in sorted(cat_sum.items()):
            # Color category (for grouping compat)
            color = get_category_color(cat)
            reset = reset_color()
            print(f"  {color}{cat}{reset}: {amt}")

        # Per type breakdown - filtered
        print("Totals per type:")
        type_sum = defaultdict(float)
        for e in filtered_expenses:
            t = e.get('type', 'expense')
            amt = e['amount'] if t == 'income' else -e['amount']
            type_sum[t] += amt
        for t, amt in sorted(type_sum.items()):
            tcolor = get_type_color(t)
            reset = reset_color()
            print(f"  {tcolor}{t}{reset}: {amt}")

        # Net total, average (net spending) - filtered
        net_total = sum(e['amount'] if e.get('type') == 'income' else -e['amount'] for e in filtered_expenses)
        avg = net_total / len(filtered_expenses) if filtered_expenses else 0
        print(f"Net Total (income - expenses): {net_total}")
        print(f"Average per item: {avg:.2f}")
        print("=" * 60)

    elif args.command == 'summary':
        if not expenses:
            print("No incomes or expenses to summarize.")
            return

        # Adjusted summaries for incomes/expenses: net = income - expenses
        # Overall net total
        net_total = sum(e['amount'] if e.get('type') == 'income' else -e['amount'] for e in expenses)
        print(f"Net Total (income - expenses): {net_total}")

        # Per month (net)
        print("Totals per month (net):")
        month_sum = defaultdict(float)
        for e in expenses:
            # Parse date to YYYY-MM
            dt = datetime.fromisoformat(e['date'])
            month_key = dt.strftime('%Y-%m')
            amt = e['amount'] if e.get('type') == 'income' else -e['amount']
            month_sum[month_key] += amt
        for month, amt in sorted(month_sum.items()):
            print(f"  {month}: {amt}")

        # Per category (net, with colors)
        print("Totals per category:")
        cat_sum = defaultdict(float)
        for e in expenses:
            amt = e['amount'] if e.get('type') == 'income' else -e['amount']
            cat_sum[e['category']] += amt
        for cat, amt in sorted(cat_sum.items()):
            # Color category for consistency
            color = get_category_color(cat)
            reset = reset_color()
            print(f"  {color}{cat}{reset}: {amt}")

        # Per type (with type colors)
        print("Totals per type:")
        type_sum = defaultdict(float)
        for e in expenses:
            t = e.get('type', 'expense')
            amt = e['amount'] if t == 'income' else -e['amount']
            type_sum[t] += amt
        for t, amt in sorted(type_sum.items()):
            tcolor = get_type_color(t)
            reset = reset_color()
            print(f"  {tcolor}{t}{reset}: {amt}")

        # Budget status report (task): show overage if expenses exceed per-cat budget
        # Error line/warning for categories with budgets
        print("Budget Status (for expenses):")
        budgets = load_budgets()
        if budgets:
            for cat in sorted(budgets.keys()):
                overage = get_category_overage(cat, expenses)
                if overage > 0:
                    # Prominent exceeded warning line (red ANSI as requested)
                    red = '\033[31m'  # red for warning
                    reset = '\033[0m'
                    print(f"  {red}WARNING: {cat} exceeded budget by {overage:.2f}!{reset}")
                else:
                    cat_total_exp = sum(e['amount'] for e in expenses if e.get('category') == cat and e.get('type') == 'expense')
                    print(f"  {cat}: {cat_total_exp:.2f} / {budgets[cat]} (under budget)")
        else:
            print("  No budgets set.")

        # Average
        avg = net_total / len(expenses) if expenses else 0
        print(f"Average per item: {avg:.2f}")

    elif args.command == 'graph':
        # Task: charts by category or time (ASCII bars)
        # Error handling: exactly one option (--category or --time month)
        if args.category and args.time:
            print("Error: Use either --category or --time, not both.")
            return
        if not args.category and not args.time:
            print("Error: Specify --category or --time month for graph.")
            return

        if args.category:
            # Category bar chart: net totals per cat
            print("Generating category-based bar chart...")
            cat_totals = defaultdict(float)
            for e in expenses:
                # Net: income positive, expense negative
                amt = e['amount'] if e.get('type') == 'income' else -e['amount']
                cat_totals[e['category']] += amt
            print_ascii_bar_chart("Net Totals by Category", cat_totals)

        elif args.time == 'month':
            # Month bar chart: separate bars for income/expense (or net)
            print("Generating month-based bar chart (income + expense)...")
            month_data = defaultdict(lambda: {'income': 0.0, 'expense': 0.0})
            for e in expenses:
                dt = datetime.fromisoformat(e['date'])
                month_key = dt.strftime('%Y-%m')
                if e.get('type') == 'income':
                    month_data[month_key]['income'] += e['amount']
                else:
                    month_data[month_key]['expense'] += e['amount']
            # Flatten for chart: e.g., "2026-01 Inc: val", "2026-01 Exp: val"
            chart_data = {}
            for m, vals in sorted(month_data.items()):
                chart_data[f"{m} Inc"] = vals['income']
                chart_data[f"{m} Exp"] = -vals['expense']  # neg for visual
            print_ascii_bar_chart("Income/Expense by Month", chart_data)

    elif args.command == 'insights':
        # Task: extremes string outputs (most expensive cat %, highest/lowest single)
        # Focus on expenses; incomes noted separately if present
        if not expenses:
            print("No data for insights.")
            return

        # Filter expenses only for "expensive" insights
        exp_items = [e for e in expenses if e.get('type') == 'expense']
        if not exp_items:
            print("No expenses found for insights.")
            return

        # Most/least expensive category by total % of exp
        cat_totals = defaultdict(float)
        for e in exp_items:
            cat_totals[e['category']] += e['amount']
        total_exp = sum(cat_totals.values())
        if total_exp > 0:
            # Most expensive cat
            max_cat = max(cat_totals, key=cat_totals.get)
            max_pct = (cat_totals[max_cat] / total_exp) * 100
            print(f"Most expensive category: {max_cat} -- {max_pct:.0f}% of total expenses.")

            # Least expensive cat
            min_cat = min(cat_totals, key=cat_totals.get)
            min_pct = (cat_totals[min_cat] / total_exp) * 100
            print(f"Least expensive category: {min_cat} -- {min_pct:.0f}% of total expenses.")
        else:
            print("No category totals for insights.")

        # Highest/lowest single expense
        max_exp = max(exp_items, key=lambda e: e['amount'])
        min_exp = min(exp_items, key=lambda e: e['amount'])
        print(f"Highest single expense: {max_exp['amount']} ({max_exp['category']} on {max_exp['date'][:10]}, note: {max_exp['note']})")
        print(f"Lowest single expense: {min_exp['amount']} ({min_exp['category']} on {min_exp['date'][:10]}, note: {min_exp['note']})")

    elif args.command == 'delete':
        initial_len = len(expenses)
        expenses = [e for e in expenses if e.get('id') != args.id]
        if len(expenses) < initial_len:
            save_expenses(expenses)
            # Note: deleted item saved; type preserved for remaining
            print(f"Item with ID {args.id} deleted successfully.")
        else:
            print(f"No item found with ID {args.id}.")

if __name__ == '__main__':
    main()
