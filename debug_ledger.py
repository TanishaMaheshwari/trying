import requests
import json

# Test the ledger entries to understand the structure
base_url = "https://fintrack-271.preview.emergentagent.com"
api_url = f"{base_url}/api"

# Create a simple test
print("🔍 Creating test accounts and transaction...")

# Create Cash account
cash_response = requests.post(f"{api_url}/accounts", json={
    "name": "Debug Cash", 
    "category": "Cash",
    "opening_balance": 1000.0,
    "opening_balance_type": "Dr"
})
cash_data = cash_response.json()
cash_id = cash_data['id']
print(f"Cash account created: {cash_id}")

# Create Party account  
party_response = requests.post(f"{api_url}/accounts", json={
    "name": "Debug Party",
    "category": "Party", 
    "opening_balance": 0.0,
    "opening_balance_type": "Dr"
})
party_data = party_response.json()
party_id = party_data['id']
print(f"Party account created: {party_id}")

# Create transaction FROM Cash TO Party
transaction_response = requests.post(f"{api_url}/transactions", json={
    "narration": "Debug transaction",
    "debit_account_id": cash_id,  # FROM account
    "debit_amount": 500.0,
    "credit_account_id": party_id,  # TO account
    "credit_amount": 500.0
})
transaction_data = transaction_response.json()
print(f"Transaction created: {transaction_data['id']}")

print("\n🔍 Transaction entries:")
for i, entry in enumerate(transaction_data['entries']):
    print(f"Entry {i}: Account {entry['account_name']}")
    print(f"  - debit_amount: {entry['debit_amount']}")
    print(f"  - credit_amount: {entry['credit_amount']}")

# Get Cash ledger
print(f"\n🔍 Cash account ledger:")
cash_ledger_response = requests.get(f"{api_url}/accounts/{cash_id}/ledger")
cash_ledger = cash_ledger_response.json()

print(f"Opening balance: {cash_ledger['account']['opening_balance']}")
print(f"Current balance: {cash_ledger['account']['current_balance']}")
print(f"Closing balance: {cash_ledger['closing_balance']}")

print("\nLedger entries:")
for entry in cash_ledger['ledger_entries']:
    if 'transaction_id' in entry:
        print(f"  Transaction: {entry['narration']}")
        print(f"    - debit_amount: {entry['debit_amount']}")
        print(f"    - credit_amount: {entry['credit_amount']}")
        print(f"    - balance: {entry['balance']}")

# Get Party ledger
print(f"\n🔍 Party account ledger:")
party_ledger_response = requests.get(f"{api_url}/accounts/{party_id}/ledger")
party_ledger = party_ledger_response.json()

print(f"Opening balance: {party_ledger['account']['opening_balance']}")
print(f"Current balance: {party_ledger['account']['current_balance']}")
print(f"Closing balance: {party_ledger['closing_balance']}")

print("\nLedger entries:")
for entry in party_ledger['ledger_entries']:
    if 'transaction_id' in entry:
        print(f"  Transaction: {entry['narration']}")
        print(f"    - debit_amount: {entry['debit_amount']}")
        print(f"    - credit_amount: {entry['credit_amount']}")
        print(f"    - balance: {entry['balance']}")