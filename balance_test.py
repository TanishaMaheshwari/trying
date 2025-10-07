import requests
import json
from datetime import datetime

class BalanceCalculationTester:
    def __init__(self, base_url="https://accounting-fix-2.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.headers = {'Content-Type': 'application/json'}

    def make_request(self, method, endpoint, data=None):
        """Make API request and return response"""
        url = f"{self.api_url}/{endpoint}"
        try:
            if method == 'GET':
                response = requests.get(url, headers=self.headers)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=self.headers)
            
            if response.status_code in [200, 201]:
                return True, response.json()
            else:
                print(f"❌ API Error: {response.status_code} - {response.text}")
                return False, {}
        except Exception as e:
            print(f"❌ Request Error: {str(e)}")
            return False, {}

    def get_account_balance(self, account_id):
        """Get current balance of an account"""
        success, account_data = self.make_request('GET', f'accounts/{account_id}')
        if success:
            return account_data.get('current_balance', 0)
        return None

    def create_account_if_not_exists(self, name, category, opening_balance=0, opening_balance_type="Dr"):
        """Create account or find existing one"""
        # First get all accounts to check if it exists
        success, accounts_data = self.make_request('GET', 'accounts')
        if success:
            for account in accounts_data:
                if account['name'] == name:
                    print(f"📋 Found existing account: {name} (ID: {account['id']}, Balance: ₹{account['current_balance']})")
                    return account['id']
        
        # Create new account
        account_data = {
            "name": name,
            "category": category,
            "opening_balance": opening_balance,
            "opening_balance_type": opening_balance_type
        }
        success, response = self.make_request('POST', 'accounts', account_data)
        if success:
            print(f"✅ Created account: {name} (ID: {response['id']}, Balance: ₹{response['current_balance']})")
            return response['id']
        return None

    def test_balance_calculation_logic(self):
        """Test the balance calculation logic for Cash → Party transaction"""
        print("🔍 TESTING BALANCE CALCULATION LOGIC")
        print("=" * 60)
        
        # Step 1: Create or get Cash account with some initial balance
        print("\n📋 Step 1: Setting up Cash account...")
        cash_account_id = self.create_account_if_not_exists("Cash", "Cash", 5000, "Dr")
        if not cash_account_id:
            print("❌ Failed to create Cash account")
            return False
        
        # Step 2: Create or get Party account (Abhilasha)
        print("\n📋 Step 2: Setting up Party account...")
        party_account_id = self.create_account_if_not_exists("Abhilasha", "Party", 0, "Dr")
        if not party_account_id:
            print("❌ Failed to create Party account")
            return False
        
        # Step 3: Check initial balances
        print("\n📊 Step 3: Checking initial balances...")
        cash_balance_before = self.get_account_balance(cash_account_id)
        party_balance_before = self.get_account_balance(party_account_id)
        
        if cash_balance_before is None or party_balance_before is None:
            print("❌ Failed to get initial balances")
            return False
        
        print(f"   Cash balance before: ₹{cash_balance_before}")
        print(f"   Abhilasha balance before: ₹{party_balance_before}")
        
        # Step 4: Create transaction FROM Cash TO Abhilasha (1000)
        print("\n💰 Step 4: Creating transaction FROM Cash TO Abhilasha (₹1000)...")
        transaction_data = {
            "narration": "Payment to Abhilasha",
            "debit_account_id": cash_account_id,      # FROM account (should decrease)
            "debit_amount": 1000.0,
            "credit_account_id": party_account_id,    # TO account (debt should change)
            "credit_amount": 1000.0
        }
        
        success, transaction_response = self.make_request('POST', 'transactions', transaction_data)
        if not success:
            print("❌ Failed to create transaction")
            return False
        
        print(f"✅ Transaction created: {transaction_response['id']}")
        
        # Step 5: Check balances after transaction
        print("\n📊 Step 5: Checking balances after transaction...")
        cash_balance_after = self.get_account_balance(cash_account_id)
        party_balance_after = self.get_account_balance(party_account_id)
        
        if cash_balance_after is None or party_balance_after is None:
            print("❌ Failed to get balances after transaction")
            return False
        
        print(f"   Cash balance after: ₹{cash_balance_after}")
        print(f"   Abhilasha balance after: ₹{party_balance_after}")
        
        # Step 6: Calculate changes
        print("\n🔍 Step 6: Analyzing balance changes...")
        cash_change = cash_balance_after - cash_balance_before
        party_change = party_balance_after - party_balance_before
        
        print(f"   Cash balance change: ₹{cash_change}")
        print(f"   Abhilasha balance change: ₹{party_change}")
        
        # Step 7: Analyze the logic
        print("\n🧮 Step 7: Logic Analysis...")
        print("   Expected behavior for 'Cash TO Abhilasha' transaction:")
        print("   - Cash balance should DECREASE by ₹1000 (money going out)")
        print("   - If Abhilasha owes money: her debt should DECREASE (credit reduces debt)")
        print("   - If you owe Abhilasha: your debt to her should INCREASE")
        
        print(f"\n   Actual behavior:")
        print(f"   - Cash balance changed by: ₹{cash_change} ({'INCREASED' if cash_change > 0 else 'DECREASED' if cash_change < 0 else 'NO CHANGE'})")
        print(f"   - Abhilasha balance changed by: ₹{party_change} ({'INCREASED' if party_change > 0 else 'DECREASED' if party_change < 0 else 'NO CHANGE'})")
        
        # Step 8: Identify the issue
        print("\n⚠️  Step 8: Issue Identification...")
        issues_found = []
        
        if cash_change > 0:
            issues_found.append("❌ ISSUE: Cash balance INCREASED when it should DECREASE")
            print("   🔍 Root cause: Debit account balance is being increased instead of decreased")
        elif cash_change == 0:
            issues_found.append("❌ ISSUE: Cash balance didn't change")
        else:
            print("   ✅ Cash balance correctly decreased")
        
        if party_change < 0:
            print("   ✅ Party balance decreased (debt reduced - correct if Abhilasha owed money)")
        elif party_change > 0:
            print("   ✅ Party balance increased (debt to Abhilasha increased - correct if you owe her)")
        else:
            issues_found.append("❌ ISSUE: Party balance didn't change")
        
        # Step 9: Backend code analysis
        print("\n🔍 Step 9: Backend Code Analysis...")
        print("   Current backend logic (lines 294-300 in server.py):")
        print("   - Debit account balance += debit_amount  ❌ (Should be -= for FROM account)")
        print("   - Credit account balance -= credit_amount  ✅ (Correct for TO account)")
        print("")
        print("   Correct logic should be:")
        print("   - FROM account (debit): balance -= debit_amount")
        print("   - TO account (credit): balance -= credit_amount (maintains current behavior)")
        
        if issues_found:
            print(f"\n❌ BALANCE CALCULATION ISSUES FOUND:")
            for issue in issues_found:
                print(f"   {issue}")
            return False
        else:
            print(f"\n✅ Balance calculations appear correct")
            return True

def main():
    print("🚀 Starting Balance Calculation Test...")
    print("Testing transaction logic to understand balance calculation issue")
    print("=" * 70)
    
    tester = BalanceCalculationTester()
    success = tester.test_balance_calculation_logic()
    
    print("\n" + "=" * 70)
    if success:
        print("✅ Balance calculation test completed - No issues found")
        return 0
    else:
        print("❌ Balance calculation test completed - Issues identified")
        return 1

if __name__ == "__main__":
    exit(main())