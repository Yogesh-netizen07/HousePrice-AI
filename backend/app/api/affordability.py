"""Affordability and EMI calculator endpoints."""
from fastapi import APIRouter
from typing import List, Dict, Any
from ..schemas.property import AffordabilityRequest
from ..schemas.response import AffordabilityResponse

router = APIRouter()


@router.post("/affordability", response_model=AffordabilityResponse)
def calculate_affordability(req: AffordabilityRequest):
    """
    Calculate loan EMI, total repayment, and property affordability.
    Uses standard reducing-balance loan formula.
    """
    monthly_income = req.monthly_income
    down_payment = req.down_payment
    years = req.loan_duration_years
    annual_rate = req.interest_rate
    n_months = years * 12
    monthly_rate = (annual_rate / 100.0) / 12.0

    # Max monthly EMI recommended: 40% of monthly income
    max_affordable_emi = monthly_income * 0.40

    # Max loan based on affordable EMI
    if monthly_rate > 0:
        max_loan = max_affordable_emi * ((1 + monthly_rate) ** n_months - 1) / (
            monthly_rate * (1 + monthly_rate) ** n_months
        )
    else:
        max_loan = max_affordable_emi * n_months

    max_property_budget = max_loan + down_payment

    # If specific property price provided
    if req.property_price is not None and req.property_price > 0:
        property_price = req.property_price
        loan_amount = max(0.0, property_price - down_payment)
    else:
        property_price = max_property_budget
        loan_amount = max_loan

    # Calculate actual EMI for requested loan amount
    if loan_amount > 0 and monthly_rate > 0:
        actual_emi = loan_amount * monthly_rate * ((1 + monthly_rate) ** n_months) / (
            ((1 + monthly_rate) ** n_months) - 1
        )
    elif loan_amount > 0:
        actual_emi = loan_amount / n_months
    else:
        actual_emi = 0.0

    total_repayment = actual_emi * n_months
    total_interest = max(0.0, total_repayment - loan_amount)
    affordability_ratio = (actual_emi / monthly_income) if monthly_income > 0 else 0.0
    is_affordable = round(affordability_ratio, 4) <= 0.4001

    if affordability_ratio <= 0.30:
        recommendation = "Highly Affordable: EMI is below 30% of income. Low financial stress."
    elif affordability_ratio <= 0.40:
        recommendation = "Comfortably Affordable: EMI is within the recommended 40% threshold."
    elif affordability_ratio <= 0.50:
        recommendation = "Stretch Budget: EMI is between 40-50% of income. Consider a larger down payment."
    else:
        recommendation = "High Risk: EMI exceeds 50% of income. Not recommended by standard banking guidelines."

    # Amortization schedule (first 5 years + year-by-year)
    schedule: List[Dict[str, float]] = []
    balance = loan_amount
    for y in range(1, min(years + 1, 11)):
        year_interest = 0.0
        year_principal = 0.0
        for _ in range(12):
            if balance <= 0:
                break
            interest_month = balance * monthly_rate
            principal_month = actual_emi - interest_month
            balance = max(0.0, balance - principal_month)
            year_interest += interest_month
            year_principal += principal_month
        schedule.append({
            "year": float(y),
            "principal_paid": round(year_principal, 2),
            "interest_paid": round(year_interest, 2),
            "remaining_balance": round(balance, 2)
        })

    return AffordabilityResponse(
        monthly_emi=round(actual_emi, 2),
        total_interest=round(total_interest, 2),
        total_repayment=round(total_repayment, 2),
        loan_amount=round(loan_amount, 2),
        affordability_ratio=round(affordability_ratio * 100, 1),
        max_property_budget=round(max_property_budget, 2),
        is_affordable=is_affordable,
        recommendation=recommendation,
        amortization_schedule=schedule
    )
