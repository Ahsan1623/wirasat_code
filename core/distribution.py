# core/distribution.py
from fractions import Fraction

def calculate_hanafi_shares(net_estate, heirs):
    shares = {}
    sons = heirs.get("son", 0)
    daughters = heirs.get("daughter", 0)
    has_children = (sons > 0 or daughters > 0)
    
    # 1. Primary Sharers (Ashabul-Furud)
    if heirs.get("wife", 0) > 0:
        shares["Wife"] = Fraction(1, 8) if has_children else Fraction(1, 4)
            
    if heirs.get("husband", 0) > 0:
        shares["Husband"] = Fraction(1, 4) if has_children else Fraction(1, 2)

    if heirs.get("mother", 0) > 0:
        shares["Mother"] = Fraction(1, 6) if has_children else Fraction(1, 3)

    # 2. Daughters Logic (If NO Son present)
    if daughters > 0 and sons == 0:
        if daughters == 1:
            shares["Daughter"] = Fraction(1, 2)
        else:
            shares["Daughter"] = Fraction(2, 3)

    # 3. Residue (Asabat) Allocation if Son(s) present
    total_sharers_fraction = sum(shares.values(), Fraction(0))

    if sons > 0:
        residue = Fraction(1, 1) - total_sharers_fraction
        if residue > 0:
            # Male getting double share of female (2:1 ratio)
            total_parts = (sons * 2) + daughters
            part_value = residue / total_parts
            
            shares["Son"] = part_value * 2 * sons
            if daughters > 0:
                shares["Daughter"] = part_value * daughters
    else:
        # Check Al-Awl if sum > 1
        if total_sharers_fraction > 1:
            for heir in shares:
                shares[heir] = shares[heir] / total_sharers_fraction

    # Convert to readable strings and PKR values
    results = {}
    for heir, frac in shares.items():
        results[heir] = {
            "fraction": str(frac),
            "pkr_value": float(frac) * net_estate
        }
        
    return results

def calculate_jafari_shares(net_estate, heirs):
    shares = {}
    has_children = (heirs.get("son", 0) > 0 or heirs.get("daughter", 0) > 0)
    
    if heirs.get("wife", 0) > 0:
        shares["Wife"] = Fraction(1, 8) if has_children else Fraction(1, 4)
    if heirs.get("husband", 0) > 0:
        shares["Husband"] = Fraction(1, 4) if has_children else Fraction(1, 2)

    results = {}
    for heir, frac in shares.items():
        results[heir] = {
            "fraction": str(frac),
            "pkr_value": float(frac) * net_estate
        }
    return results

def execute_distribution(net_estate_pkr, heirs_input, fiqh_type="Hanafi", mflo_active=True):
    if fiqh_type.capitalize() == "Hanafi":
        return calculate_hanafi_shares(net_estate_pkr, heirs_input)
    elif fiqh_type.capitalize() == "Jafari":
        return calculate_jafari_shares(net_estate_pkr, heirs_input)
    else:
        raise ValueError("Invalid Fiqh selection.")

if __name__ == "__main__":
    estate_sample = 5000000.0
    family_layout = {"wife": 1, "daughter": 2}
    
    output = execute_distribution(estate_sample, family_layout, fiqh_type="Hanafi", mflo_active=True)
    
    for heir, data in output.items():
        print(f"{heir}: Fraction = {data['fraction']} | PKR = {data['pkr_value']:,.2f}")