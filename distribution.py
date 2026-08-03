from fractions import Fraction

def calculate_hanafi_shares(net_estate, heirs):
    """
    Hanafi Law Distribution Engine - Primary Shares & Awl Adjustment
    """
    shares = {}
    
    # 1. Primary Sharers (Ashabul-Furud)
    if heirs.get("wife", 0) > 0:
        if heirs.get("son", 0) > 0 or heirs.get("daughter", 0) > 0:
            shares["Wife"] = Fraction(1, 8)
        else:
            shares["Wife"] = Fraction(1, 4)
            
    if heirs.get("husband", 0) > 0:
        if heirs.get("son", 0) > 0 or heirs.get("daughter", 0) > 0:
            shares["Husband"] = Fraction(1, 4)
        else:
            shares["Husband"] = Fraction(1, 2)

    if heirs.get("mother", 0) > 0:
        if heirs.get("children_count", 0) > 0 or heirs.get("siblings_count", 0) >= 2:
            shares["Mother"] = Fraction(1, 6)
        else:
            shares["Mother"] = Fraction(1, 3)

    if heirs.get("daughter", 0) > 0 and heirs.get("son", 0) == 0:
        if heirs.get("daughter", 0) == 1:
            shares["Daughter"] = Fraction(1, 2)
        else:
            shares["Daughter"] = Fraction(2, 3)

    # 2. Al-Awl (Increase) Doctrine check if total shares > 1
    total_shares_sum = sum(shares.values(), Fraction(0))
    if total_shares_sum > 1:
        for heir in shares:
            shares[heir] = shares[heir] / total_shares_sum

    # 3. Convert fractions to PKR amounts
    results = {}
    for heir, frac in shares.items():
        results[heir] = {
            "fraction": str(frac),
            "pkr_value": float(frac) * net_estate
        }
        
    return results

def calculate_jafari_shares(net_estate, heirs):
    """
    Jafari Law Distribution Engine - Consanguinity Classes Base
    """
    shares = {}
    
    if heirs.get("wife", 0) > 0:
        shares["Wife"] = Fraction(1, 8) if heirs.get("has_children", False) else Fraction(1, 4)
    if heirs.get("husband", 0) > 0:
        shares["Husband"] = Fraction(1, 4) if heirs.get("has_children", False) else Fraction(1, 2)

    if heirs.get("class_one_parents", 0) > 0:
        shares["Parents (Class I)"] = Fraction(1, 3)

    results = {}
    for heir, frac in shares.items():
        results[heir] = {
            "fraction": str(frac),
            "pkr_value": float(frac) * net_estate
        }
        
    return results

def execute_distribution(net_estate_pkr, heirs_input, fiqh_type="Hanafi", mflo_active=True):
    """
    Main execution bridge for Developer A core math logic
    """
    if fiqh_type.capitalize() == "Hanafi":
        return calculate_hanafi_shares(net_estate_pkr, heirs_input)
    elif fiqh_type.capitalize() == "Jafari":
        return calculate_jafari_shares(net_estate_pkr, heirs_input)
    else:
        raise ValueError("Invalid Fiqh selection. Choose 'Hanafi' or 'Jafari'.")

if __name__ == "__main__":
    estate_sample = 5000000.0
    family_layout = {"wife": 1, "daughter": 2}
    
    output = execute_distribution(estate_sample, family_layout, fiqh_type="Hanafi", mflo_active=True)
    
    for heir, data in output.items():
        print(f"{heir}: Fraction = {data['fraction']} | PKR = {data['pkr_value']:,.2f}")