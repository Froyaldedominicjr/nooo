"""
main.py
-------
Personal Finance Tracker — Single-file CLI Application
Author: Dominic Froyalde
Course: Intermediate Programming — Final Project

An upgraded Command Line Interface (CLI) application for tracking personal
income, expenses, and monthly budgets. Demonstrates advanced OOP, clean file handling,
data structures, list comprehensions, sorting algorithms, and context managers.
"""

import csv
import os
from datetime import datetime

# ============================================================
#  ANSI COLOR CODES & UI CONSTANTS
# ============================================================
CLR_RESET  = "\033[0m"
CLR_BOLD   = "\033[1m"
CLR_RED    = "\033[31m"
CLR_GREEN  = "\033[32m"
CLR_YELLOW = "\033[33m"
CLR_BLUE   = "\033[34m"
CLR_CYAN   = "\033[36m"
CLR_GRAY   = "\033[90m"

# ============================================================
#  DATA MODELS
# ============================================================

class Transaction:
    """Represents a single financial transaction (income or expense)."""

    def __init__(self, transaction_id, t_type, category, amount, description, date=None):
        self.transaction_id = int(transaction_id)
        self.t_type = t_type.lower().strip()
        self.category = category.strip()
        self.amount = float(amount)
        self.description = description.strip() if description else "No description"
        self.date = date.strip() if date else datetime.today().strftime("%Y-%m-%d")

    def to_dict(self):
        """Serialize the transaction to a dictionary for CSV storage."""
        return {
            "id": self.transaction_id,
            "type": self.t_type,
            "category": self.category,
            "amount": self.amount,
            "description": self.description,
            "date": self.date,
        }

    @classmethod
    def from_dict(cls, data):
        """Deserialize a Transaction from a dictionary."""
        return cls(
            transaction_id=data["id"],
            t_type=data["type"],
            category=data["category"],
            amount=data["amount"],
            description=data["description"],
            date=data["date"],
        )

    def __str__(self):
        """Return a beautifully formatted human-readable representation."""
        if self.t_type == "income":
            type_tag = f"{CLR_GREEN}[INCOME ]{CLR_RESET}"
            amt_str = f"{CLR_GREEN}+P{self.amount:,.2f}{CLR_RESET}"
        else:
            type_tag = f"{CLR_RED}[EXPENSE]{CLR_RESET}"
            amt_str = f"{CLR_RED}-P{self.amount:,.2f}{CLR_RESET}"

        return (
            f"{CLR_GRAY}#{self.transaction_id:<3}{CLR_RESET} | {self.date} | "
            f"{type_tag} | {self.category:14s} | {amt_str:>14s} | {CLR_GRAY}{self.description}{CLR_RESET}"
        )


class Budget:
    """Represents a spending budget for a specific category."""

    def __init__(self, category, limit, month=None):
        self.category = category.strip()
        self.limit = float(limit)
        self.month = month.strip() if month else datetime.today().strftime("%Y-%m")

    def to_dict(self):
        """Serialize the budget to a dictionary."""
        return {
            "category": self.category,
            "limit": self.limit,
            "month": self.month,
        }

    @classmethod
    def from_dict(cls, data):
        """Deserialize a Budget from a dictionary."""
        return cls(
            category=data["category"],
            limit=data["limit"],
            month=data["month"],
        )

    def __str__(self):
        return (
            f"{CLR_CYAN}{self.category:15s}{CLR_RESET} | "
            f"Limit: {CLR_BOLD}P{self.limit:,.2f}{CLR_RESET} | Month: {self.month}"
        )


# ============================================================
#  FILE HANDLER
# ============================================================

_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TRANSACTIONS_FILE = os.path.join(_BASE_DIR, "data", "transactions.csv")
BUDGETS_FILE = os.path.join(_BASE_DIR, "data", "budgets.csv")

TRANSACTION_FIELDS = ["id", "type", "category", "amount", "description", "date"]
BUDGET_FIELDS = ["category", "limit", "month"]


def _ensure_file(filepath, fieldnames):
    """Ensure a CSV file exists with the correct header row."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    if not os.path.exists(filepath):
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()


def load_transactions():
    """Load all transactions from the CSV file."""
    _ensure_file(TRANSACTIONS_FILE, TRANSACTION_FIELDS)
    transactions = []
    with open(TRANSACTIONS_FILE, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                transactions.append(Transaction.from_dict(row))
            except (ValueError, KeyError, TypeError):
                continue  # Silently drop corruption structural elements
    return transactions


def save_transactions(transactions):
    """Overwrite the transactions CSV with the given list."""
    _ensure_file(TRANSACTIONS_FILE, TRANSACTION_FIELDS)
    with open(TRANSACTIONS_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=TRANSACTION_FIELDS)
        writer.writeheader()
        for t in transactions:
            writer.writerow(t.to_dict())


def load_budgets():
    """Load all budgets from the CSV file."""
    _ensure_file(BUDGETS_FILE, BUDGET_FIELDS)
    budgets = []
    with open(BUDGETS_FILE, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                budgets.append(Budget.from_dict(row))
            except (ValueError, KeyError, TypeError):
                continue
    return budgets


def save_budgets(budgets):
    """Overwrite the budgets CSV with the given list."""
    _ensure_file(BUDGETS_FILE, BUDGET_FIELDS)
    with open(BUDGETS_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=BUDGET_FIELDS)
        writer.writeheader()
        for b in budgets:
            writer.writerow(b.to_dict())


# ============================================================
#  FINANCE ENGINE
# ============================================================

class FinanceEngine:
    """Central engine managing processing logic, calculations, and arrays."""

    EXPENSE_CATEGORIES = [
        "Food", "Transport", "Utilities", "Housing",
        "Health", "Entertainment", "Education", "Shopping", "Other"
    ]
    INCOME_CATEGORIES = ["Salary", "Freelance", "Business", "Investment", "Gift", "Other"]

    def __init__(self):
        self.transactions = load_transactions()
        self.budgets = load_budgets()
        self._next_id = max((t.transaction_id for t in self.transactions), default=0) + 1

    def add_transaction(self, t_type, category, amount, description, date=None):
        """Create and store a transactional entry record."""
        transaction = Transaction(
            transaction_id=self._next_id,
            t_type=t_type,
            category=category,
            amount=amount,
            description=description,
            date=date,
        )
        self.transactions.append(transaction)
        self._next_id += 1
        save_transactions(self.transactions)
        return transaction

    def delete_transaction(self, transaction_id):
        """Remove a tracking event transaction completely by structural context ID."""
        original_count = len(self.transactions)
        self.transactions = [t for t in self.transactions if t.transaction_id != transaction_id]
        if len(self.transactions) < original_count:
            save_transactions(self.transactions)
            return True
        return False

    def query_transactions(self, t_type=None, category=None, month=None, sort_by="date", reverse=True):
        """Comprehensive filtering and Timsort utility pipeline execution."""
        results = self.transactions

        if t_type:
            results = [t for t in results if t.t_type == t_type.lower()]
        if category:
            results = [t for t in results if t.category.lower() == category.lower()]
        if month:
            results = [t for t in results if t.date.startswith(month)]

        key_map = {
            "date": lambda t: t.date,
            "amount": lambda t: t.amount,
            "category": lambda t: t.category,
        }
        key_func = key_map.get(sort_by, key_map["date"])
        return sorted(results, key=key_func, reverse=reverse)

    def search_transactions(self, keyword):
        """Search across descriptions or operational parameters."""
        k = keyword.lower()
        return [t for t in self.transactions if k in t.description.lower() or k in t.category.lower()]

    def get_summary(self, month=None):
        """Perform math summaries across specified dates."""
        data = self.query_transactions(month=month) if month else self.transactions
        total_income = sum(t.amount for t in data if t.t_type == "income")
        total_expenses = sum(t.amount for t in data if t.t_type == "expense")

        return {
            "income": total_income,
            "expenses": total_expenses,
            "balance": total_income - total_expenses,
            "transaction_count": len(data),
        }

    def get_category_breakdown(self, t_type="expense", month=None):
        """Aggregate total processing footprints inside distinct categorical blocks."""
        data = self.query_transactions(t_type=t_type, month=month)
        breakdown = {}
        for t in data:
            breakdown[t.category] = breakdown.get(t.category, 0.0) + t.amount
        return dict(sorted(breakdown.items(), key=lambda item: item[1], reverse=True))

    def get_monthly_trend(self):
        """Compile comprehensive operational summaries grouped by month."""
        trend = {}
        for t in self.transactions:
            m_key = t.date[:7]
            if m_key not in trend:
                trend[m_key] = {"month": m_key, "income": 0.0, "expenses": 0.0}
            if t.t_type == "income":
                trend[m_key]["income"] += t.amount
            else:
                trend[m_key]["expenses"] += t.amount

        for entry in trend.values():
            entry["net"] = entry["income"] - entry["expenses"]

        return sorted(trend.values(), key=lambda x: x["month"])

    def set_budget(self, category, limit, month=None):
        """Upsert a monthly budget restriction target boundary limit."""
        target_month = month if month else datetime.today().strftime("%Y-%m")
        existing = next((b for b in self.budgets if b.category.lower() == category.lower() and b.month == target_month), None)

        if existing:
            existing.limit = float(limit)
        else:
            existing = Budget(category=category, limit=limit, month=target_month)
            self.budgets.append(existing)

        save_budgets(self.budgets)
        return existing

    def get_budget_status(self, month=None):
        """Map usage constraints directly against real processing behaviors."""
        target_month = month if month else datetime.today().strftime("%Y-%m")
        monthly_budgets = [b for b in self.budgets if b.month == target_month]
        breakdown = self.get_category_breakdown(t_type="expense", month=target_month)

        status = []
        for budget in monthly_budgets:
            spent = breakdown.get(budget.category, 0.0)
            status.append({
                "category": budget.category,
                "limit": budget.limit,
                "spent": spent,
                "remaining": budget.limit - spent,
                "over_budget": spent > budget.limit,
            })
        return sorted(status, key=lambda x: x["over_budget"], reverse=True)


# ============================================================
#  CLI HELPERS
# ============================================================

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def print_header(title):
    width = 75
    print(f"\n{CLR_BLUE}{'=' * width}{CLR_RESET}")
    print(f"  {CLR_BOLD}{CLR_CYAN}{title}{CLR_RESET}")
    print(f"{CLR_BLUE}{'=' * width}{CLR_RESET}")


def print_divider():
    print(f"{CLR_GRAY}{'-' * 75}{CLR_RESET}")


def prompt_choice(options):
    for i, option in enumerate(options, 1):
        print(f"  {CLR_BOLD}{CLR_YELLOW}[{i}]{CLR_RESET} {option}")
    while True:
        try:
            choice = int(input(f"\n  {CLR_BOLD}Enter choice »{CLR_RESET} ").strip())
            if 1 <= choice <= len(options):
                return choice
            print(f"  {CLR_RED}! Selection out of range (1-{len(options)}).{CLR_RESET}")
        except ValueError:
            print(f"  {CLR_RED}! Input parsed incorrectly. Enter an integer.{CLR_RESET}")


def prompt_float(label, min_val=0.01):
    while True:
        try:
            val = float(input(f"  {label}: ").strip())
            if val >= min_val:
                return val
            print(f"  {CLR_RED}! Value must be greater than or equal to {min_val}.{CLR_RESET}")
        except ValueError:
            print(f"  {CLR_RED}! Numeric mismatch error. Please retry.{CLR_RESET}")


def prompt_date(label="Date (YYYY-MM-DD) [Leave blank for today]"):
    while True:
        raw = input(f"  {label}: ").strip()
        if not raw:
            return None
        try:
            datetime.strptime(raw, "%Y-%m-%d")
            return raw
        except ValueError:
            print(f"  {CLR_RED}! Mismatched structural format token pattern. Use YYYY-MM-DD.{CLR_RESET}")


def prompt_month(label="Month (YYYY-MM) [Leave blank for current]"):
    while True:
        raw = input(f"  {label}: ").strip()
        if not raw:
            return None
        try:
            datetime.strptime(raw, "%Y-%m")
            return raw
        except ValueError:
            print(f"  {CLR_RED}! Mismatched structural format token pattern. Use YYYY-MM.{CLR_RESET}")


def format_bar(value, max_value, width=20):
    if max_value <= 0:
        ratio = 1.0
    else:
        ratio = min(value / max_value, 1.0)
    filled = int(ratio * width)
    
    color = CLR_GREEN if ratio <= 0.75 else (CLR_YELLOW if ratio <= 1.0 else CLR_RED)
    bar = "█" * filled + "░" * (width - filled)
    return f"{color}[{bar}] {ratio * 100:.1f}%{CLR_RESET}"


# ============================================================
#  CLI CONTROLLER
# ============================================================

class CLI:
    """Core runtime controller driving interface elements."""

    def __init__(self):
        self.engine = FinanceEngine()

    def run(self):
        clear_screen()
        print(f"\n  {CLR_BOLD}{CLR_CYAN}=== Personal Finance Tracker ==={CLR_RESET}")
        print(f"  {CLR_GRAY}Track structural metrics, targets, and expenditures cleanly.{CLR_RESET}")
        print(f"  {CLR_GRAY}Author: Dominic Froyalde{CLR_RESET}\n")

        while True:
            print_header("MAIN OPTIONS MENU")
            choice = prompt_choice([
                "Add Transaction",
                "View History Logs",
                "Search Keywords",
                "Delete Record Entry",
                "Analytics & Reports Dashboard",
                "Budget Target Limits Manager",
                "Exit Application Space",
            ])

            if choice == 1: self.add_transaction_menu()
            elif choice == 2: self.view_transactions_menu()
            elif choice == 3: self.search_menu()
            elif choice == 4: self.delete_transaction_menu()
            elif choice == 5: self.summary_menu()
            elif choice == 6: self.budget_menu()
            elif choice == 7:
                print(f"\n  {CLR_GREEN}» Safely exiting tracker environment. Goodbye!{CLR_RESET}\n")
                break

    def add_transaction_menu(self):
        print_header("ADD NEW TRANSACTION LOG ENTRY")
        t_choice = prompt_choice(["Income (Inflow)", "Expense (Outflow)"])
        t_type = "income" if t_choice == 1 else "expense"

        categories = self.engine.INCOME_CATEGORIES if t_type == "income" else self.engine.EXPENSE_CATEGORIES
        print(f"\n  {CLR_BOLD}Select Categorical Mapping Target:{CLR_RESET}")
        cat_choice = prompt_choice(categories)
        category = categories[cat_choice - 1]

        amount = prompt_float(f"  {CLR_BOLD}Amount (PHP/P){CLR_RESET}")
        description = input(f"  {CLR_BOLD}Context Note / Description{CLR_RESET}: ").strip()
        date = prompt_date()

        t = self.engine.add_transaction(t_type, category, amount, description, date)
        print(f"\n  {CLR_GREEN}✓ Transaction record captured and written successfully:{CLR_RESET}")
        print(f"    {t}")

    def view_transactions_menu(self):
        print_header("VIEW TRANSACTION HISTORY LOGS")
        f_choice = prompt_choice([
            "All Transactions Unfiltered",
            "Inflow (Income) Collections Only",
            "Outflow (Expenses) Ledger Only",
            "Filter Specific Calendar Month",
            "Filter Categorical Matches",
        ])

        t_type, category, month = None, None, None
        if f_choice == 2: t_type = "income"
        elif f_choice == 3: t_type = "expense"
        elif f_choice == 4: month = prompt_month()
        elif f_choice == 5: category = input(f"  {CLR_BOLD}Type Target Category Name{CLR_RESET}: ").strip()

        print(f"\n  {CLR_BOLD}Select Arrangement Metrics Order:{CLR_RESET}")
        s_choice = prompt_choice([
            "Date (Most Recent Entry First)",
            "Value Amount (Highest Quantities First)",
            "Categorical Taxonomy (Alphabetical A-Z)",
        ])
        
        sort_map = {1: ("date", True), 2: ("amount", True), 3: ("category", False)}
        sort_by, reverse = sort_map[s_choice]

        results = self.engine.query_transactions(t_type=t_type, category=category, month=month, sort_by=sort_by, reverse=reverse)

        print_divider()
        if not results:
            print(f"  {CLR_YELLOW}No records match the requested parameters.{CLR_RESET}")
        else:
            for t in results:
                print(f"  {t}")
            print_divider()
            print(f"  {CLR_BOLD}Total Returned Rows Count:{CLR_RESET} {len(results)} matches.")

    def search_menu(self):
        print_header("KEYWORD CHARACTER SCANNER")
        kw = input(f"  {CLR_BOLD}Input query character text pattern{CLR_RESET}: ").strip()
        if not kw:
            print(f"  {CLR_RED}! Null query submission. Operation aborted.{CLR_RESET}")
            return

        results = self.engine.search_transactions(kw)
        print_divider()
        if not results:
            print(f"  {CLR_YELLOW}No match sets detected matching text string '{kw}'.{CLR_RESET}")
        else:
            for t in results:
                print(f"  {t}")
            print_divider()
            print(f"  {CLR_GREEN}Successfully loaded {len(results)} result profiles.{CLR_RESET}")

    def delete_transaction_menu(self):
        print_header("DELETE SYSTEM TRANSACTION LOG ENTRY RECORD")
        logs = self.engine.query_transactions(sort_by="date", reverse=True)
        if not logs:
            print(f"  {CLR_YELLOW}Logs empty. Deletion target arrays evaluated as empty.{CLR_RESET}")
            return

        print(f"  {CLR_BOLD}Displaying last 10 localized sequence actions:{CLR_RESET}")
        for t in logs[:10]:
            print(f"  {t}")
        print_divider()

        try:
            tid = int(input(f"  {CLR_BOLD}Provide row context #ID to drop (0 to abort){CLR_RESET}: ").strip())
            if tid == 0: return
        except ValueError:
            print(f"  {CLR_RED}! Parsing error. ID argument must map down to base integers.{CLR_RESET}")
            return

        confirm = input(f"  {CLR_RED}{CLR_BOLD}Are you absolutely sure you want to drop transaction entry #{tid}? (yes/no): {CLR_RESET}").strip().lower()
        if confirm == "yes":
            if self.engine.delete_transaction(tid):
                print(f"  {CLR_GREEN}✓ Transaction item block safely dropped.{CLR_RESET}")
            else:
                print(f"  {CLR_RED}! Target context key element not found.{CLR_RESET}")
        else:
            print(f"  {CLR_GRAY}Drop execution tracking halted.{CLR_RESET}")

    def summary_menu(self):
        while True:
            print_header("ANALYTICS & METRICS DASHBOARD VIEW ENGINE")
            choice = prompt_choice([
                "All-Time High-Level Performance Metrics",
                "Monthly Operational Performance Breakdown",
                "Expense Segment Allocations Charting",
                "Inflow Stream Sourcing Breakdown",
                "Longitudinal Monthly Financial Trend Lines",
                "Return to Home Operations View Console",
            ])

            if choice == 1: self._render_summary_view(month=None)
            elif choice == 2: self._render_summary_view(month=prompt_month())
            elif choice == 3: self._render_categorical_view("expense", prompt_month())
            elif choice == 4: self._render_categorical_view("income", prompt_month())
            elif choice == 5: self._render_trends_report()
            elif choice == 6: break

    def _render_summary_view(self, month=None):
        title_context = f"Month Window: {month}" if month else "Global All-Time Ledger Summary"
        print_header(f"ANALYTICS COMPILER -- {title_context}")
        s = self.engine.get_summary(month=month)

        print(f"  Total Inflow Assets   : {CLR_GREEN}P{s['income']:>14,.2f}{CLR_RESET}")
        print(f"  Total Outflow Debits  : {CLR_RED}P{s['expenses']:>14,.2f}{CLR_RESET}")
        print_divider()
        balance_style = CLR_GREEN if s['balance'] >= 0 else CLR_RED
        status_lbl = "SURPLUS ASSET RUN" if s['balance'] >= 0 else "DEFICIT DEBIT RUN"
        print(f"  Net Liquid Runway     : {balance_style}P{s['balance']:>14,.2f}{CLR_RESET}  ({CLR_BOLD}{status_lbl}{CLR_RESET})")
        print(f"  Registered Row Events : {s['transaction_count']} records processed.")

    def _render_categorical_view(self, t_type, month=None):
        time_lbl = f"Month Window: {month}" if month else "Global Aggregate Performance"
        print_header(f"SEGMENT MAP ANALYSIS -- {t_type.upper()} BY CATEGORY ({time_lbl})")
        breakdown = self.engine.get_category_breakdown(t_type=t_type, month=month)

        if not breakdown:
            print(f"  {CLR_YELLOW}No segment elements exist matching requirements.{CLR_RESET}")
            return

        total = sum(breakdown.values())
        for category, amount in breakdown.items():
            pct = (amount / total * 100) if total > 0 else 0
            bar = format_bar(amount, total, width=20)
            print(f"  {CLR_CYAN}{category:16s}{CLR_RESET} P{amount:>12,.2f}  ({CLR_BOLD}{pct:5.1f}%{CLR_RESET})  {bar}")
        print_divider()
        print(f"  {CLR_BOLD}{'Total Accumulations':16s}{CLR_RESET} P{total:>12,.2f}")

    def _render_trends_report(self):
        print_header("LONGITUDINAL HISTORICAL MONTHLY TREND LEDGER REPORT")
        trend = self.engine.get_monthly_trend()

        if not trend:
            print(f"  {CLR_YELLOW}Tracking data maps empty. Unable to trace trends.{CLR_RESET}")
            return

        print(f"  {CLR_BOLD}{'Calendar Month':14s} | {'Total Inflows':>14s} | {'Total Outflows':>14s} | {'Net Balance Delta':>16s}{CLR_RESET}")
        print_divider()
        for r in trend:
            net_color = CLR_GREEN if r['net'] >= 0 else CLR_RED
            print(f"  {CLR_GRAY}{r['month']:14s}{CLR_RESET} | {CLR_GREEN}P{r['income']:12,.2f}{CLR_RESET} | {CLR_RED}P{r['expenses']:12,.2f}{CLR_RESET} | {net_color}P{r['net']:14,.2f}{CLR_RESET}")

    def budget_menu(self):
        while True:
            print_header("BUDGET CAP LIMIT MONITOR MANAGEMENT SPACE")
            choice = prompt_choice([
                "View Threshold Limits vs Spending Realization",
                "Establish or Update Category Limit Ceiling",
                "Return to Main System Navigation Controller",
            ])

            if choice == 1:
                self._render_budget_status()
            elif choice == 2:
                self._update_budget_threshold()
            elif choice == 3:
                break

    def _render_budget_status(self):
        m = prompt_month()
        curr_m = m if m else datetime.today().strftime("%Y-%m")
        print_header(f"BUDGET EFFICIENCY AUDIT METRICS FOR: {curr_m}")
        status_reports = self.engine.get_budget_status(month=curr_m)

        if not status_reports:
            print(f"  {CLR_YELLOW}No budget rule limits configured for this tracking month context.{CLR_RESET}")
            return

        print(f"  {CLR_BOLD}{'Category':14s} | {'Usage Realization Limit Bar':31s} | {'Spent':>12s} / {'Limit':11s}{CLR_RESET}")
        print_divider()
        for s in status_reports:
            bar = format_bar(s['spent'], s['limit'], width=15)
            alert_lbl = f" {CLR_RED}[LIMIT BREACH]{CLR_RESET}" if s['over_budget'] else ""
            print(f"  {CLR_CYAN}{s['category']:14s}{CLR_RESET} | {bar:31s} | P{s['spent']:10,.2f} / P{s['limit']:,.2f}{alert_lbl}")

    def _update_budget_threshold(self):
        print_header("PROVISION BUDGET LIMIT THRESHOLD CEILING RULE")
        print(f"  {CLR_BOLD}Target Expense Category Profiles:{CLR_RESET}")
        cat_choice = prompt_choice(self.engine.EXPENSE_CATEGORIES)
        category = self.engine.EXPENSE_CATEGORIES[cat_choice - 1]

        limit = prompt_float(f"  {CLR_BOLD}Assign Spending Cap Absolute Limit (PHP/P){CLR_RESET}")
        month = prompt_month()

        b = self.engine.set_budget(category, limit, month)
        print(f"\n  {CLR_GREEN}✓ Active budget ceiling threshold rules updated successfully:{CLR_RESET}")
        print(f"    {b}")


# ============================================================
#  SYSTEM ENTRYPOINT INITIALIZER BLOCK
# ============================================================
if __name__ == "__main__":
    try:
        app = CLI()
        app.run()
    except KeyboardInterrupt:
        print(f"\n\n  {CLR_RED}! System execution interrupted by hotkey trigger sequence. Exiting...{CLR_RESET}\n")