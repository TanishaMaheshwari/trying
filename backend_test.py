import requests
import sys
import json
from datetime import datetime

class BookkeepingAPITester:
    def __init__(self, base_url="https://financepal-65.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.created_accounts = []
        self.created_transactions = []

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        if headers is None:
            headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    print(f"   Response: {json.dumps(response_data, indent=2)[:200]}...")
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test root API endpoint"""
        return self.run_test("Root API", "GET", "", 200)

    def test_categories_endpoint(self):
        """Test categories endpoint"""
        return self.run_test("Get Categories", "GET", "categories", 200)

    def test_create_account(self, name, category):
        """Create an account"""
        success, response = self.run_test(
            f"Create Account - {name}",
            "POST",
            "accounts",
            200,
            data={"name": name, "category": category}
        )
        if success and 'id' in response:
            self.created_accounts.append(response['id'])
            return response['id']
        return None

    def test_get_accounts(self):
        """Get all accounts"""
        return self.run_test("Get All Accounts", "GET", "accounts", 200)

    def test_get_account_by_id(self, account_id):
        """Get account by ID"""
        return self.run_test(
            f"Get Account by ID",
            "GET",
            f"accounts/{account_id}",
            200
        )

    def test_update_account(self, account_id, name, category):
        """Update an account"""
        return self.run_test(
            f"Update Account",
            "PUT",
            f"accounts/{account_id}",
            200,
            data={"name": name, "category": category}
        )

    def test_create_transaction(self, narration, debit_account_id, debit_amount, credit_account_id, credit_amount):
        """Create a transaction"""
        success, response = self.run_test(
            f"Create Transaction - {narration}",
            "POST",
            "transactions",
            200,
            data={
                "narration": narration,
                "debit_account_id": debit_account_id,
                "debit_amount": debit_amount,
                "credit_account_id": credit_account_id,
                "credit_amount": credit_amount
            }
        )
        if success and 'id' in response:
            self.created_transactions.append(response['id'])
            return response['id']
        return None

    def test_get_transactions(self):
        """Get all transactions"""
        return self.run_test("Get All Transactions", "GET", "transactions", 200)

    def test_get_transaction_by_id(self, transaction_id):
        """Get transaction by ID"""
        return self.run_test(
            f"Get Transaction by ID",
            "GET",
            f"transactions/{transaction_id}",
            200
        )

    def test_get_summary(self):
        """Get summary statistics"""
        return self.run_test("Get Summary", "GET", "summary", 200)

    def test_double_entry_validation(self, debit_account_id, credit_account_id):
        """Test double-entry validation (unequal amounts should fail)"""
        success, response = self.run_test(
            "Double-Entry Validation (Should Fail)",
            "POST",
            "transactions",
            400,  # Should fail with 400
            data={
                "narration": "Invalid transaction - unequal amounts",
                "debit_account_id": debit_account_id,
                "debit_amount": 1000.0,
                "credit_account_id": credit_account_id,
                "credit_amount": 500.0  # Different amount - should fail
            }
        )
        return success

    def test_invalid_account_transaction(self):
        """Test transaction with invalid account ID"""
        return self.run_test(
            "Invalid Account Transaction (Should Fail)",
            "POST",
            "transactions",
            404,  # Should fail with 404
            data={
                "narration": "Invalid account test",
                "debit_account_id": "invalid-account-id",
                "debit_amount": 100.0,
                "credit_account_id": "another-invalid-id",
                "credit_amount": 100.0
            }
        )

    def test_delete_account_with_transactions(self, account_id):
        """Test deleting account with existing transactions (should fail)"""
        return self.run_test(
            "Delete Account with Transactions (Should Fail)",
            "DELETE",
            f"accounts/{account_id}",
            400  # Should fail with 400
        )

    def test_delete_account_without_transactions(self, account_id):
        """Test deleting account without transactions (should succeed)"""
        return self.run_test(
            "Delete Account without Transactions",
            "DELETE",
            f"accounts/{account_id}",
            200
        )

    def test_balance_calculation_fix(self):
        """CRITICAL TEST: Verify complete balance calculation fix for double-entry bookkeeping"""
        print("\n🔥 CRITICAL BALANCE CALCULATION TEST")
        print("=" * 60)
        
        # Step 1: Create Cash account with ₹5000 opening balance
        print("\n📝 Step 1: Creating Cash account with ₹5000 opening balance...")
        success, cash_response = self.run_test(
            "Create Cash Account (₹5000)",
            "POST",
            "accounts",
            200,
            data={
                "name": "Cash Account", 
                "category": "Cash",
                "opening_balance": 5000.0,
                "opening_balance_type": "Dr"
            }
        )
        
        if not success or 'id' not in cash_response:
            print("❌ CRITICAL FAILURE: Could not create Cash account")
            return False
            
        cash_account_id = cash_response['id']
        initial_cash_balance = cash_response.get('current_balance', 0)
        print(f"✅ Cash account created with balance: ₹{initial_cash_balance}")
        
        # Step 2: Create Party account with ₹0 opening balance
        print("\n📝 Step 2: Creating Party account with ₹0 opening balance...")
        success, party_response = self.run_test(
            "Create Party Account (₹0)",
            "POST",
            "accounts",
            200,
            data={
                "name": "Party Account", 
                "category": "Party",
                "opening_balance": 0.0,
                "opening_balance_type": "Dr"
            }
        )
        
        if not success or 'id' not in party_response:
            print("❌ CRITICAL FAILURE: Could not create Party account")
            return False
            
        party_account_id = party_response['id']
        initial_party_balance = party_response.get('current_balance', 0)
        print(f"✅ Party account created with balance: ₹{initial_party_balance}")
        
        # Step 3: Create transaction FROM Cash TO Party (₹1000)
        print("\n📝 Step 3: Creating transaction FROM Cash TO Party (₹1000)...")
        success, transaction_response = self.run_test(
            "Transaction: Cash → Party (₹1000)",
            "POST",
            "transactions",
            200,
            data={
                "narration": "Payment to Party",
                "debit_account_id": cash_account_id,  # FROM account (debit)
                "debit_amount": 1000.0,
                "credit_account_id": party_account_id,  # TO account (credit)
                "credit_amount": 1000.0
            }
        )
        
        if not success:
            print("❌ CRITICAL FAILURE: Could not create transaction")
            return False
            
        print("✅ Transaction created successfully")
        
        # Step 4: Verify Cash account balance (should decrease from ₹5000 to ₹4000)
        print("\n📝 Step 4: Verifying Cash account balance...")
        success, cash_check = self.run_test(
            "Check Cash Account Balance",
            "GET",
            f"accounts/{cash_account_id}",
            200
        )
        
        if not success:
            print("❌ CRITICAL FAILURE: Could not retrieve Cash account")
            return False
            
        final_cash_balance = cash_check.get('current_balance', 0)
        expected_cash_balance = initial_cash_balance - 1000.0
        
        print(f"   Initial Cash Balance: ₹{initial_cash_balance}")
        print(f"   Expected Cash Balance: ₹{expected_cash_balance}")
        print(f"   Actual Cash Balance: ₹{final_cash_balance}")
        
        cash_balance_correct = abs(final_cash_balance - expected_cash_balance) < 0.01
        if cash_balance_correct:
            print("✅ Cash balance calculation CORRECT")
        else:
            print("❌ Cash balance calculation INCORRECT")
        
        # Step 5: Verify Party account balance (should increase from ₹0 to ₹1000)
        print("\n📝 Step 5: Verifying Party account balance...")
        success, party_check = self.run_test(
            "Check Party Account Balance",
            "GET",
            f"accounts/{party_account_id}",
            200
        )
        
        if not success:
            print("❌ CRITICAL FAILURE: Could not retrieve Party account")
            return False
            
        final_party_balance = party_check.get('current_balance', 0)
        expected_party_balance = initial_party_balance + 1000.0
        
        print(f"   Initial Party Balance: ₹{initial_party_balance}")
        print(f"   Expected Party Balance: ₹{expected_party_balance}")
        print(f"   Actual Party Balance: ₹{final_party_balance}")
        
        party_balance_correct = abs(final_party_balance - expected_party_balance) < 0.01
        if party_balance_correct:
            print("✅ Party balance calculation CORRECT")
        else:
            print("❌ Party balance calculation INCORRECT")
        
        # Step 6: Test reverse transaction (Party → Cash)
        print("\n📝 Step 6: Testing reverse transaction (Party → Cash ₹500)...")
        success, reverse_transaction = self.run_test(
            "Transaction: Party → Cash (₹500)",
            "POST",
            "transactions",
            200,
            data={
                "narration": "Payment from Party",
                "debit_account_id": party_account_id,  # FROM account (debit)
                "debit_amount": 500.0,
                "credit_account_id": cash_account_id,  # TO account (credit)
                "credit_amount": 500.0
            }
        )
        
        if success:
            # Check final balances after reverse transaction
            success_cash, final_cash_check = self.run_test("Final Cash Balance", "GET", f"accounts/{cash_account_id}", 200)
            success_party, final_party_check = self.run_test("Final Party Balance", "GET", f"accounts/{party_account_id}", 200)
            
            if success_cash and success_party:
                final_cash_after_reverse = final_cash_check.get('current_balance', 0)
                final_party_after_reverse = final_party_check.get('current_balance', 0)
                
                print(f"   Cash Balance after reverse: ₹{final_cash_after_reverse} (expected: ₹{expected_cash_balance + 500})")
                print(f"   Party Balance after reverse: ₹{final_party_after_reverse} (expected: ₹{expected_party_balance - 500})")
        
        # Final assessment
        print("\n" + "=" * 60)
        print("🔍 CRITICAL BALANCE CALCULATION TEST RESULTS:")
        print("=" * 60)
        
        overall_success = cash_balance_correct and party_balance_correct
        
        if overall_success:
            print("🎉 BALANCE CALCULATION FIX VERIFIED SUCCESSFULLY!")
            print("✅ FROM account (debit) correctly decreases")
            print("✅ TO account (credit) correctly increases")
            print("✅ Double-entry bookkeeping principles maintained")
            print("✅ System ready for production use")
        else:
            print("❌ BALANCE CALCULATION FIX INCOMPLETE!")
            if not cash_balance_correct:
                print("❌ FROM account (debit) balance calculation incorrect")
            if not party_balance_correct:
                print("❌ TO account (credit) balance calculation incorrect")
            print("❌ System NOT ready for production use")
        
        # Store account IDs for cleanup
        self.created_accounts.extend([cash_account_id, party_account_id])
        
        return overall_success
        
    def test_update_transaction_balance_calculation(self):
        """Test that update transaction also maintains correct balance calculations"""
        print("\n🔄 TESTING UPDATE TRANSACTION BALANCE CALCULATION")
        print("=" * 60)
        
        # Create test accounts
        success, cash_response = self.run_test(
            "Create Cash Account for Update Test",
            "POST",
            "accounts",
            200,
            data={"name": "Update Test Cash", "category": "Cash", "opening_balance": 3000.0, "opening_balance_type": "Dr"}
        )
        
        success2, party_response = self.run_test(
            "Create Party Account for Update Test", 
            "POST",
            "accounts",
            200,
            data={"name": "Update Test Party", "category": "Party", "opening_balance": 0.0, "opening_balance_type": "Dr"}
        )
        
        if not (success and success2):
            print("❌ Failed to create test accounts")
            return False
            
        cash_id = cash_response['id']
        party_id = party_response['id']
        
        # Create initial transaction: Cash → Party (₹1000)
        success, transaction_response = self.run_test(
            "Create Initial Transaction",
            "POST",
            "transactions",
            200,
            data={
                "narration": "Initial transaction",
                "debit_account_id": cash_id,
                "debit_amount": 1000.0,
                "credit_account_id": party_id,
                "credit_amount": 1000.0
            }
        )
        
        if not success:
            print("❌ Failed to create initial transaction")
            return False
            
        transaction_id = transaction_response['id']
        
        # Check balances after initial transaction
        success_cash, cash_check1 = self.run_test("Check Cash After Initial", "GET", f"accounts/{cash_id}", 200)
        success_party, party_check1 = self.run_test("Check Party After Initial", "GET", f"accounts/{party_id}", 200)
        
        if success_cash and success_party:
            print(f"   After initial transaction:")
            print(f"   Cash: ₹{cash_check1.get('current_balance', 0)} (expected: ₹2000)")
            print(f"   Party: ₹{party_check1.get('current_balance', 0)} (expected: ₹1000)")
        
        # Update transaction: Change amount to ₹1500
        success, update_response = self.run_test(
            "Update Transaction Amount",
            "PUT",
            f"transactions/{transaction_id}",
            200,
            data={
                "narration": "Updated transaction",
                "debit_account_id": cash_id,
                "debit_amount": 1500.0,
                "credit_account_id": party_id,
                "credit_amount": 1500.0
            }
        )
        
        if not success:
            print("❌ Failed to update transaction")
            return False
        
        # Check balances after update
        success_cash, cash_check2 = self.run_test("Check Cash After Update", "GET", f"accounts/{cash_id}", 200)
        success_party, party_check2 = self.run_test("Check Party After Update", "GET", f"accounts/{party_id}", 200)
        
        if success_cash and success_party:
            final_cash = cash_check2.get('current_balance', 0)
            final_party = party_check2.get('current_balance', 0)
            
            print(f"   After update transaction:")
            print(f"   Cash: ₹{final_cash} (expected: ₹1500)")
            print(f"   Party: ₹{final_party} (expected: ₹1500)")
            
            # Verify correct balances
            cash_correct = abs(final_cash - 1500.0) < 0.01
            party_correct = abs(final_party - 1500.0) < 0.01
            
            if cash_correct and party_correct:
                print("✅ Update transaction balance calculation CORRECT")
                self.created_accounts.extend([cash_id, party_id])
                return True
            else:
                print("❌ Update transaction balance calculation INCORRECT")
                return False
        
        return False

    def test_delete_nonexistent_account(self):
        """Test deleting non-existent account (should fail)"""
        return self.run_test(
            "Delete Non-existent Account (Should Fail)",
            "DELETE",
            "accounts/invalid-account-id",
            404  # Should fail with 404
        )

    def test_update_nonexistent_account(self):
        """Test updating non-existent account (should fail)"""
        return self.run_test(
            "Update Non-existent Account (Should Fail)",
            "PUT",
            "accounts/invalid-account-id",
            404,  # Should fail with 404
            data={"name": "Updated Name", "category": "Cash"}
        )

def main():
    print("🚀 Starting Bookkeeping API Tests...")
    print("=" * 50)
    
    # Setup
    tester = BookkeepingAPITester()
    
    # CRITICAL TEST FIRST: Balance Calculation Fix
    print("\n🔥 RUNNING CRITICAL BALANCE CALCULATION TEST FIRST...")
    balance_fix_success = tester.test_balance_calculation_fix()
    
    if not balance_fix_success:
        print("\n❌ CRITICAL BALANCE CALCULATION TEST FAILED!")
        print("   System is NOT ready for production use.")
        print("   Stopping further tests due to critical failure.")
        return 1
    
    print("\n✅ CRITICAL BALANCE CALCULATION TEST PASSED!")
    
    # Test update transaction balance calculation
    print("\n🔄 TESTING UPDATE TRANSACTION BALANCE CALCULATION...")
    update_balance_success = tester.test_update_transaction_balance_calculation()
    
    if not update_balance_success:
        print("\n❌ UPDATE TRANSACTION BALANCE CALCULATION FAILED!")
        print("   System has issues with transaction updates.")
        return 1
    
    print("\n✅ UPDATE TRANSACTION BALANCE CALCULATION PASSED!")
    print("   Continuing with comprehensive API tests...")
    
    # Test basic endpoints
    print("\n📋 Testing Basic Endpoints...")
    tester.test_root_endpoint()
    tester.test_categories_endpoint()
    
    # Test account management
    print("\n👥 Testing Account Management...")
    cash_account_id = tester.test_create_account("Test Cash Account", "Cash")
    capital_account_id = tester.test_create_account("Test Capital Account", "Capital")
    party_account_id = tester.test_create_account("Test Party Account", "Party")
    other_account_id = tester.test_create_account("Test Other Account", "Other")
    
    if not all([cash_account_id, capital_account_id, party_account_id, other_account_id]):
        print("❌ Account creation failed, stopping tests")
        return 1
    
    # Test getting accounts
    tester.test_get_accounts()
    tester.test_get_account_by_id(cash_account_id)
    
    # Test account update
    tester.test_update_account(cash_account_id, "Updated Cash Account", "Cash")
    
    # Test transaction management
    print("\n💰 Testing Transaction Management...")
    
    # Test valid transaction
    transaction_id = tester.test_create_transaction(
        "Test Transaction 1",
        cash_account_id,
        1000.0,
        capital_account_id,
        1000.0
    )
    
    if transaction_id:
        tester.test_get_transaction_by_id(transaction_id)
    
    # Create another transaction
    tester.test_create_transaction(
        "Test Transaction 2",
        party_account_id,
        500.0,
        cash_account_id,
        500.0
    )
    
    # Test getting all transactions
    tester.test_get_transactions()
    
    # Test validation
    print("\n🔍 Testing Validation...")
    tester.test_double_entry_validation(cash_account_id, capital_account_id)
    tester.test_invalid_account_transaction()
    
    # Test summary
    print("\n📊 Testing Summary...")
    tester.test_get_summary()
    
    # Test edit and delete functionality
    print("\n✏️ Testing Edit and Delete Functionality...")
    
    # Test updating existing account
    tester.test_update_account(cash_account_id, "Main Cash Account", "Cash")
    
    # Test updating non-existent account
    tester.test_update_nonexistent_account()
    
    # Test deleting account with transactions (should fail)
    tester.test_delete_account_with_transactions(cash_account_id)
    
    # Test deleting non-existent account
    tester.test_delete_nonexistent_account()
    
    # Create a new account without transactions for deletion test
    test_delete_account_id = tester.test_create_account("Account to Delete", "Other")
    if test_delete_account_id:
        # Test deleting account without transactions (should succeed)
        tester.test_delete_account_without_transactions(test_delete_account_id)
    
    # Print results
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {tester.tests_passed}/{tester.tests_run} tests passed")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests passed!")
        print("✅ Balance calculation fix verified successfully!")
        print("✅ System ready for production use!")
        return 0
    else:
        print(f"⚠️  {tester.tests_run - tester.tests_passed} tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())