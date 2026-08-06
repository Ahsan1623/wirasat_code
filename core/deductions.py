# core/deductions.py

class DeductionsEngine:
    """
    Handles pre-inheritance deductions according to Islamic Law:
    1. Funeral Expenses (Tajheez-o-Takfeen)
    2. Outstanding Debts
    3. Auto-calculated 2.5% Zakat on Net Worth (Gross - Funeral - Debts)
    4. Wasiyyah (Will) Cap validation (Max 1/3 of remaining estate)
    """

    @staticmethod
    def calculate_net_estate(total_assets_pkr: float, funeral_costs: float = 0.0, 
                             debts: float = 0.0) -> dict:
        """
        Calculates Net Estate with automatic 2.5% Zakat deduction.
        """
        if total_assets_pkr < 0 or funeral_costs < 0 or debts < 0:
            raise ValueError("Asset values and deductions must be non-negative numbers.")

        preliminary_liabilities = funeral_costs + debts
        
        if preliminary_liabilities > total_assets_pkr:
            return {
                "success": False,
                "error": "Liabilities exceed total assets. Estate is insolvent.",
                "gross_estate": total_assets_pkr,
                "total_liabilities": preliminary_liabilities,
                "net_estate": 0.0
            }

        # Calculate Net Wealth before Zakat
        net_wealth_before_zakat = total_assets_pkr - preliminary_liabilities
        
        # Auto-calculate 2.5% Zakat on Net Wealth
        auto_zakat = net_wealth_before_zakat * 0.025
        
        total_liabilities = preliminary_liabilities + auto_zakat
        net_estate = total_assets_pkr - total_liabilities

        return {
            "success": True,
            "gross_estate": round(total_assets_pkr, 2),
            "funeral_costs": round(funeral_costs, 2),
            "debts": round(debts, 2),
            "unpaid_zakat": round(auto_zakat, 2),
            "total_liabilities": round(total_liabilities, 2),
            "net_estate": round(net_estate, 2)
        }

    @staticmethod
    def process_wasiyyah(net_estate: float, requested_wasiyyah_amount: float) -> dict:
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