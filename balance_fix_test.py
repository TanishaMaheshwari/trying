import requests
import json
from datetime import datetime

class BalanceCalculationTester:
    def __init__(self, base_url="https://accounting-fix-2.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.test_results = []
        
    def log_result(self, test_name, success, details):
        """Log test result"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if details:
            print(f"   Details: {details}")
        self.test_results.append({
            "test": test_name,
            "success": success,
            "details": details
        })
        
    def create_account(self, name, category, opening_balance=0.0, opening_balance_type="Dr"):
        """Create an account with opening balance"""
        try:
            response = requests.post(
                f"{self.api_url}/accounts",
                json={
                    "name": name,
                    "category": category,
                    "opening_balance": opening_balance,
                    "opening_balance_type": opening_balance_type
                },
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                account_data = response.json()
                print(f"✅ Created account: {name} with balance {account_data.get('current_balance', 0)}")
                return account_data
            else:
                print(f"❌ Failed to create account {name}: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            print(f"❌ Error creating account {name}: {str(e)}")
            return None
    
    def get_account_balance(self, account_id):
        """Get current balance of an account"""
        try:
            response = requests.get(
                f"{self.api_url}/accounts/{account_id}",
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                account_data = response.json()
                return float(account_data.get('current_balance', 0))
            else:
                print(f"❌ Failed to get account balance: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ Error getting account balance: {str(e)}")
            return None
    
    def create_transaction(self, narration, debit_account_id, debit_amount, credit_account_id, credit_amount):
        """Create a transaction"""
        try:
            response = requests.post(
                f"{self.api_url}/transactions",
                json={
                    "narration": narration,
                    "debit_account_id": debit_account_id,
                    "debit_amount": debit_amount,
                    "credit_account_id": credit_account_id,
                    "credit_amount": credit_amount
                },
                headers={'Content-Type': 'application/json'}
            )
            
            if response.status_code == 200:
                transaction_data = response.json()
                print(f"✅ Created transaction: {narration}")
                return transaction_data
            else:
                print(f"❌ Failed to create transaction: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            print(f"❌ Error creating transaction: {str(e)}")
            return None

    def test_balance_calculation_fix(self):
        """Test the critical balance calculation fix"""
        print("\n🔍 CRITICAL TEST: Balance Calculation Fix Verification")
        print("=" * 60)
        
        # Step 1: Create Cash account with ₹5000 initial balance
        print("\n📋 Step 1: Creating Cash account with ₹5000 initial balance...")
        cash_account = self.create_account("Test Cash Account", "Cash", 5000.0, "Dr")
        
        if not cash_account:
            self.log_result("Create Cash Account", False, "Failed to create cash account")
            return False
            
        cash_account_id = cash_account['id']
        initial_cash_balance = float(cash_account['current_balance'])
        
        # Verify initial balance
        if initial_cash_balance != 5000.0:
            self.log_result("Initial Cash Balance", False, f"Expected ₹5000, got ₹{initial_cash_balance}")
            return False
        else:
            self.log_result("Initial Cash Balance", True, f"Cash account created with ₹{initial_cash_balance}")
        
        # Step 2: Create Party account
        print("\n📋 Step 2: Creating Party account...")
        party_account = self.create_account("Test Party Account", "Party", 0.0, "Dr")
        
        if not party_account:
            self.log_result("Create Party Account", False, "Failed to create party account")
            return False
            
        party_account_id = party_account['id']
        initial_party_balance = float(party_account['current_balance'])
        self.log_result("Initial Party Balance", True, f"Party account created with ₹{initial_party_balance}")
        
        # Step 3: Create transaction FROM Cash TO Party (₹1000)
        print("\n📋 Step 3: Creating transaction FROM Cash TO Party (₹1000)...")
        transaction = self.create_transaction(
            "Payment to party - Balance Fix Test",
            cash_account_id,  # FROM (debit account)
            1000.0,
            party_account_id,  # TO (credit account)
            1000.0
        )
        
        if not transaction:
            self.log_result("Create Transaction", False, "Failed to create transaction")
            return False
        else:
            self.log_result("Create Transaction", True, "Transaction created successfully")
        
        # Step 4: Verify Cash balance DECREASED by ₹1000 (now ₹4000)
        print("\n📋 Step 4: Verifying Cash balance decreased correctly...")
        final_cash_balance = self.get_account_balance(cash_account_id)
        
        if final_cash_balance is None:
            self.log_result("Get Final Cash Balance", False, "Failed to retrieve cash balance")
            return False
        
        expected_cash_balance = 4000.0  # 5000 - 1000
        cash_balance_correct = final_cash_balance == expected_cash_balance
        
        if cash_balance_correct:
            self.log_result("Cash Balance Decrease", True, f"Cash balance correctly decreased from ₹{initial_cash_balance} to ₹{final_cash_balance}")
        else:
            self.log_result("Cash Balance Decrease", False, f"CRITICAL BUG: Expected ₹{expected_cash_balance}, got ₹{final_cash_balance}")
        
        # Step 5: Verify Party balance changed appropriately
        print("\n📋 Step 5: Verifying Party balance changed correctly...")
        final_party_balance = self.get_account_balance(party_account_id)
        
        if final_party_balance is None:
            self.log_result("Get Final Party Balance", False, "Failed to retrieve party balance")
            return False
        
        expected_party_balance = 1000.0  # 0 + 1000
        party_balance_correct = final_party_balance == expected_party_balance
        
        if party_balance_correct:
            self.log_result("Party Balance Increase", True, f"Party balance correctly increased from ₹{initial_party_balance} to ₹{final_party_balance}")
        else:
            self.log_result("Party Balance Increase", False, f"Expected ₹{expected_party_balance}, got ₹{final_party_balance}")
        
        # Step 6: Test reverse transaction
        print("\n📋 Step 6: Testing reverse transaction (FROM Party TO Cash ₹500)...")
        reverse_transaction = self.create_transaction(
            "Reverse payment - Balance Fix Test",
            party_account_id,  # FROM (debit account)
            500.0,
            cash_account_id,  # TO (credit account)
            500.0
        )
        
        if not reverse_transaction:
            self.log_result("Create Reverse Transaction", False, "Failed to create reverse transaction")
            return False
        else:
            self.log_result("Create Reverse Transaction", True, "Reverse transaction created successfully")
        
        # Verify balances after reverse transaction
        final_cash_balance_2 = self.get_account_balance(cash_account_id)
        final_party_balance_2 = self.get_account_balance(party_account_id)
        
        expected_cash_balance_2 = 4500.0  # 4000 + 500
        expected_party_balance_2 = 500.0   # 1000 - 500
        
        cash_reverse_correct = final_cash_balance_2 == expected_cash_balance_2
        party_reverse_correct = final_party_balance_2 == expected_party_balance_2
        
        if cash_reverse_correct:
            self.log_result("Cash Balance After Reverse", True, f"Cash balance correctly increased to ₹{final_cash_balance_2}")
        else:
            self.log_result("Cash Balance After Reverse", False, f"Expected ₹{expected_cash_balance_2}, got ₹{final_cash_balance_2}")
        
        if party_reverse_correct:
            self.log_result("Party Balance After Reverse", True, f"Party balance correctly decreased to ₹{final_party_balance_2}")
        else:
            self.log_result("Party Balance After Reverse", False, f"Expected ₹{expected_party_balance_2}, got ₹{final_party_balance_2}")
        
        # Overall result
        all_tests_passed = (
            cash_balance_correct and 
            party_balance_correct and 
            cash_reverse_correct and 
            party_reverse_correct
        )
        
        print("\n" + "=" * 60)
        print("🎯 BALANCE CALCULATION FIX TEST SUMMARY:")
        print(f"   Initial Cash Balance: ₹{initial_cash_balance}")
        print(f"   After FROM Cash TO Party (₹1000): ₹{final_cash_balance} (Expected: ₹4000)")
        print(f"   After FROM Party TO Cash (₹500): ₹{final_cash_balance_2} (Expected: ₹4500)")
        print(f"   Party Balance Final: ₹{final_party_balance_2} (Expected: ₹500)")
        
        if all_tests_passed:
            print("✅ BALANCE CALCULATION FIX: ALL TESTS PASSED")
            self.log_result("Overall Balance Fix Test", True, "All balance calculations working correctly")
        else:
            print("❌ BALANCE CALCULATION FIX: TESTS FAILED - CRITICAL BUG STILL EXISTS")
            self.log_result("Overall Balance Fix Test", False, "Balance calculation logic still incorrect")
        
        return all_tests_passed

def main():
    print("🚀 Starting Balance Calculation Fix Verification...")
    print("This test verifies the critical fix for balance calculation logic")
    
    tester = BalanceCalculationTester()
    success = tester.test_balance_calculation_fix()
    
    print(f"\n📊 Test Summary:")
    passed = sum(1 for result in tester.test_results if result['success'])
    total = len(tester.test_results)
    print(f"   {passed}/{total} tests passed")
    
    if success:
        print("🎉 Balance calculation fix verification PASSED!")
        return 0
    else:
        print("⚠️ Balance calculation fix verification FAILED!")
        return 1

if __name__ == "__main__":
    exit(main())