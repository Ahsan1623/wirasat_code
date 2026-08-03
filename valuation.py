EXCHANGE_RATES = {
    "USD": 280.50,
    "SAR": 74.80,
    "GBP": 355.20
}

# Dummy rates for testing
GOLD_RATE_PER_TOLA = 240000.0
LAND_RATE_PER_MARLA = 500000.0

CRYPTO_RATES = {
    "BTC": 21000000.0,
    "ETH": 1100000.0
}

STOCK_PRICES = {
    "ENGRO": 320.50,
    "OGDC": 115.00,
    "LUCK": 750.25
}

def convert_currency(amount, currency_code):
    currency_code = currency_code.upper()
    if currency_code in EXCHANGE_RATES:
        rate = EXCHANGE_RATES[currency_code]
        return amount * rate
    else:
        return 0.0

def calculate_land_value(marla_count):
    return marla_count * LAND_RATE_PER_MARLA

def calculate_gold_value(total_weight):
    return total_weight * GOLD_RATE_PER_TOLA

def calculate_crypto_value(amount, crypto_code):
    crypto_code = crypto_code.upper()
    if crypto_code in CRYPTO_RATES:
        rate = CRYPTO_RATES[crypto_code]
        return amount * rate
    else:
        return 0.0

def calculate_stock_value(shares_count, stock_symbol):
    stock_symbol = stock_symbol.upper()
    if stock_symbol in STOCK_PRICES:
        price = STOCK_PRICES[stock_symbol]
        return shares_count * price
    else:
        return 0.0


if __name__ == "__main__":
    print("=== WIRASAT VALUATION & WASIYYAH ENGINE ===")
    
    # 1. Testing Currency
    currency_name = input("Enter the foreign currency (USD, SAR, GBP): ")
    amount = float(input("Enter the amount of currency: "))
    curr_result = convert_currency(amount, currency_name)
    print(f"Currency Result in PKR: {curr_result}\n")

    # 2. Testing Gold
    gold_tola = float(input("Enter gold weight in Tolas: "))
    gold_result = calculate_gold_value(gold_tola)
    print(f"Gold Total Value in PKR: {gold_result}\n")

    # 3. Testing Land
    land_marlas = float(input("Enter land size in Marlas: "))
    land_result = calculate_land_value(land_marlas)
    print(f"Land Total Value in PKR: {land_result}\n")

    # 4. Testing Crypto
    crypto_name = input("Enter crypto code (BTC, ETH): ")
    crypto_amount = float(input("Enter crypto amount: "))
    crypto_result = calculate_crypto_value(crypto_amount, crypto_name)
    print(f"Crypto Total Value in PKR: {crypto_result}\n")

    # 5. Testing Stocks
    stock_name = input("Enter stock symbol (ENGRO, OGDC, LUCK): ")
    stock_count = float(input("Enter number of shares: "))
    stock_result = calculate_stock_value(stock_count, stock_name)
    print(f"Stocks Total Value in PKR: {stock_result}\n")

    # --- TOTAL NET ESTATE CALCULATION ---
    total_net_estate = curr_result + gold_result + land_result + crypto_result + stock_result
    print("------------------------------------------")
    print(f"📌 Total Net Estate Value: {total_net_estate:.2f} PKR")
    print("------------------------------------------\n")

    # --- WASIYYAH (WILL) 1/3 LIMIT & RE-ENTRY LOGIC ---
    max_allowed_wasiyyah = total_net_estate / 3.0
    print(f"ℹ️ Maximum allowed Wasiyyah (1/3rd): {max_allowed_wasiyyah:.2f} PKR\n")

    while True:
        wasiyyah_amount = float(input("Enter the Wasiyyah (Will) amount in PKR: "))
        
        if wasiyyah_amount <= max_allowed_wasiyyah:
            print(f"\n✅ Success: Wasiyyah of {wasiyyah_amount:.2f} PKR is valid and accepted!")
            break
        else:
            print(f"\n❌ Error: Wasiyyah exceeds the legal 1/3 limit ({max_allowed_wasiyyah:.2f} PKR).")
            print("🔄 Please enter a valid amount within the limit.\n")