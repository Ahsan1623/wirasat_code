# core/deductions.py

class DeductionsEngine:
    """
    Handles pre-inheritance deductions according to Islamic Law:
    1. Funeral Expenses (Tajheez-o-Takfeen)
    2. Outstanding Debts & Unpaid Zakat
    3. Wasiyyah (Will) Cap validation (Max 1/3 of remaining estate)
    """

    @staticmethod
    def calculate_net_estate(total_assets_pkr: float, funeral_costs: float = 0.0, 
                             debts: float = 0.0, unpaid_zakat: float = 0.0) -> dict:
        """
        Calculates Net Estate after liabilities.
        """
        if total_assets_pkr < 0 or funeral_costs < 0 or debts < 0 or unpaid_zakat < 0:
            raise ValueError("Asset values and deductions must be non-negative numbers.")

        total_liabilities = funeral_costs + debts + unpaid_zakat
        
        if total_liabilities > total_assets_pkr:
            return {
                "success": False,
                "error": "Liabilities exceed total assets. Estate is insolvent.",
                "gross_estate": total_assets_pkr,
                "total_liabilities": total_liabilities,
                "net_estate": 0.0
            }

        net_estate = total_assets_pkr - total_liabilities

        return {
            "success": True,
            "gross_estate": round(total_assets_pkr, 2),
            "funeral_costs": round(funeral_costs, 2),
            "debts": round(debts, 2),
            "unpaid_zakat": round(unpaid_zakat, 2),
            "total_liabilities": round(total_liabilities, 2),
            "net_estate": round(net_estate, 2)
        }

    @staticmethod
    def process_wasiyyah(net_estate: float, requested_wasiyyah_amount: float) -> dict:
        """
        Enforces the 1/3 (33.33%) legal cap on Wasiyyah (Will).
        """
        max_allowed_wasiyyah = net_estate / 3.0

        if requested_wasiyyah_amount > max_allowed_wasiyyah:
            actual_wasiyyah = max_allowed_wasiyyah
            was_capped = True
        else:
            actual_wasiyyah = requested_wasiyyah_amount
            was_capped = False

        estate_for_heirs = net_estate - actual_wasiyyah

        return {
            "net_estate_before_wasiyyah": round(net_estate, 2),
            "requested_wasiyyah": round(requested_wasiyyah_amount, 2),
            "max_allowed_wasiyyah_1_3": round(max_allowed_wasiyyah, 2),
            "actual_wasiyyah_applied": round(actual_wasiyyah, 2),
            "was_capped": was_capped,
            "final_estate_for_distribution": round(estate_for_heirs, 2)
        }


# Quick Terminal Test Case
if __name__ == "__main__":
    # Test Example: Total Assets PKR 10,000,000 (1 Crore)
    gross_assets = 10000000.0
    funeral = 150000.0
    debts = 350000.0
    zakat = 100000.0
    requested_will = 3500000.0  # 35 Lacs (More than 1/3)

    print("--- 1. Testing Deductions ---")
    deduction_result = DeductionsEngine.calculate_net_estate(gross_assets, funeral, debts, zakat)
    print(deduction_result)

    if deduction_result["success"]:
        print("\n--- 2. Testing Wasiyyah Cap ---")
        wasiyyah_result = DeductionsEngine.process_wasiyyah(
            deduction_result["net_estate"], requested_will
        )
        print(wasiyyah_result)