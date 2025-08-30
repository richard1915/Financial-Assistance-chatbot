from typing import Dict, List
import math

# ------------------ Utility ------------------
def sanitize_amount(x) -> float:
    try:
        v = float(x)
        if math.isnan(v) or v < 0:
            return 0.0
        return v
    except Exception:
        return 0.0

# ------------------ Budget Summary ------------------
def budget_summary(income: float, expenses: Dict[str, float]) -> Dict[str, float]:
    income = sanitize_amount(income)
    exp_clean = {k: sanitize_amount(v) for k, v in expenses.items()}
    total_exp = sum(exp_clean.values())
    savings = max(income - total_exp, 0.0)
    overrun = max(total_exp - income, 0.0)

    pct = {k: (v / income * 100.0 if income > 0 else 0.0) for k, v in exp_clean.items()}
    pct["Savings"] = (savings / income * 100.0) if income > 0 else 0.0

    return {
        "income": round(income, 2),
        "total_expenses": round(total_exp, 2),
        "savings": round(savings, 2),
        "overrun": round(overrun, 2),
        **{f"{k}_amount": round(v, 2) for k, v in exp_clean.items()},
        **{f"{k}_pct": round(p, 2) for k, p in pct.items()},
    }

# ------------------ 50/30/20 Classification ------------------
def classify_50_30_20(expenses: Dict[str, float]) -> Dict[str, float]:
    needs_keys = {"rent", "housing", "utilities", "electricity", "water", "groceries", "food", "transport", "commute", "insurance", "emi", "loan"}
    wants_keys = {"dining", "restaurants", "entertainment", "shopping", "travel", "subscriptions", "hobbies", "gifts"}

    needs = 0.0
    wants = 0.0
    for k, v in expenses.items():
        lk = k.strip().lower()
        if lk in needs_keys:
            needs += sanitize_amount(v)
        elif lk in wants_keys:
            wants += sanitize_amount(v)
        else:
            wants += sanitize_amount(v)  # default as wants

    return {"Needs": needs, "Wants": wants}

# ------------------ Spending Insights ------------------
def spending_insights(income: float, expenses: Dict[str, float]) -> List[str]:
    SUG = []
    income = sanitize_amount(income)
    exp = {k: sanitize_amount(v) for k, v in expenses.items()}
    total_exp = sum(exp.values())
    savings = max(income - total_exp, 0.0)
    saving_rate = (savings / income * 100.0) if income > 0 else 0.0

    # Rule classification
    buckets = classify_50_30_20(exp)
    needs, wants = buckets["Needs"], buckets["Wants"]
    needs_pct = (needs / income * 100.0) if income > 0 else 0.0
    wants_pct = (wants / income * 100.0) if income > 0 else 0.0

    if needs_pct > 50:
        SUG.append(f"Needs are {needs_pct:.1f}% of income (>50%). Explore reducing housing/EMIs/utilities or renegotiating bills.")
    else:
        SUG.append(f"Needs are {needs_pct:.1f}% — within/near the 50% guideline.")

    if wants_pct > 30:
        SUG.append(f"Wants are {wants_pct:.1f}% (>30%). Try a weekly cap on dining/entertainment/shopping.")
    else:
        SUG.append(f"Wants are {wants_pct:.1f}% — within/near the 30% guideline.")

    if saving_rate < 20:
        SUG.append(f"Savings rate is {saving_rate:.1f}% (<20%). Aim to raise savings by {20 - saving_rate:.1f}% of income via small cuts.")
    else:
        SUG.append(f"Savings rate is {saving_rate:.1f}% — meeting or exceeding the 20% goal. Great!")

    def pct_of_income(v): return (v / income * 100.0) if income > 0 else 0.0
    if pct_of_income(exp.get("rent", 0) + exp.get("housing", 0)) > 30:
        SUG.append("Housing >30% of income — consider room/area change, sharing, or negotiating rent.")
    if pct_of_income(exp.get("subscriptions", 0)) > 3:
        SUG.append("Subscriptions seem high — cancel rarely-used services or switch to annual plans.")
    if pct_of_income(exp.get("dining", 0) + exp.get("restaurants", 0)) > 8:
        SUG.append("Dining/Restaurants are high — batch-cook, set a dining budget, or use cashback offers.")
    if pct_of_income(exp.get("transport", 0) + exp.get("commute", 0) + exp.get("fuel", 0)) > 10:
        SUG.append("Transport >10% of income — consider carpools, public transit, or route optimization apps.")
    if total_exp > income:
        SUG.append(f"Expenses exceed income by {(total_exp - income):.0f}. Prioritize needs, freeze wants for a month, and create a payoff plan.")

    seen, top = set(), []
    for s in SUG:
        if s not in seen:
            seen.add(s)
            top.append(s)
        if len(top) >= 5:
            break
    return top

# ------------------ GST Calculator (India) ------------------
GST_RATES = {
    "food": 5,
    "groceries": 5,
    "vehicles": 28,
    "cars": 28,
    "bikes": 28,
    "electronics": 18,
    "mobile": 12,
    "laptop": 18,
    "clothes": 12,
    "gold": 3,
    "luxury": 28,
    "services": 18,
    "default": 18
}

def calculate_gst(product: str, price: float) -> Dict[str, float]:
    """Calculate GST for Indian products by category."""
    price = sanitize_amount(price)
    category = product.strip().lower()
    gst_rate = GST_RATES.get(category, GST_RATES["default"])
    gst_amount = price * gst_rate / 100
    total_price = price + gst_amount
    return {
        "product": product,
        "base_price": round(price, 2),
        "gst_rate": gst_rate,
        "gst_amount": round(gst_amount, 2),
        "total_price": round(total_price, 2)
    }
