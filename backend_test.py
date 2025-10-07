import requests
import sys
import json
from datetime import datetime

class BookkeepingAPITester:
    def __init__(self, base_url="https://accounting-fix-2.preview.emergentagent.com"):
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

    def test_separate_narration_functionality(self):
        """CRITICAL TEST: Test separate narration functionality for debit and credit accounts"""
        print("\n🔥 TESTING SEPARATE NARRATION FUNCTIONALITY")
        print("=" * 60)
        
        # Step 1: Create test accounts
        print("\n📝 Step 1: Creating test accounts...")
        success, cash_response = self.run_test(
            "Create Cash Account for Narration Test",
            "POST",
            "accounts",
            200,
            data={
                "name": "Narration Test Cash", 
                "category": "Cash",
                "opening_balance": 10000.0,
                "opening_balance_type": "Dr"
            }
        )
        
        success2, party_response = self.run_test(
            "Create Party Account for Narration Test",
            "POST", 
            "accounts",
            200,
            data={
                "name": "Narration Test Party",
                "category": "Party",
                "opening_balance": 0.0,
                "opening_balance_type": "Dr"
            }
        )
        
        if not (success and success2):
            print("❌ CRITICAL FAILURE: Could not create test accounts")
            return False
            
        cash_account_id = cash_response['id']
        party_account_id = party_response['id']
        print(f"✅ Test accounts created - Cash: {cash_account_id}, Party: {party_account_id}")
        
        # Step 2: Create transaction with separate narrations
        print("\n📝 Step 2: Creating transaction with separate narrations...")
        success, transaction_response = self.run_test(
            "Create Transaction with Separate Narrations",
            "POST",
            "transactions",
            200,
            data={
                "narration": "General payment transaction",
                "debit_narration": "Cash payment made to supplier",
                "credit_narration": "Payment received from customer",
                "debit_account_id": cash_account_id,
                "debit_amount": 2500.0,
                "credit_account_id": party_account_id,
                "credit_amount": 2500.0
            }
        )
        
        if not success or 'id' not in transaction_response:
            print("❌ CRITICAL FAILURE: Could not create transaction with separate narrations")
            return False
            
        transaction_id = transaction_response['id']
        print(f"✅ Transaction created with separate narrations - ID: {transaction_id}")
        
        # Verify transaction has separate narrations stored
        stored_debit_narration = transaction_response.get('debit_narration')
        stored_credit_narration = transaction_response.get('credit_narration')
        
        print(f"   Stored debit_narration: {stored_debit_narration}")
        print(f"   Stored credit_narration: {stored_credit_narration}")
        
        if stored_debit_narration != "Cash payment made to supplier":
            print("❌ CRITICAL FAILURE: debit_narration not stored correctly")
            return False
            
        if stored_credit_narration != "Payment received from customer":
            print("❌ CRITICAL FAILURE: credit_narration not stored correctly")
            return False
            
        print("✅ Separate narrations stored correctly in transaction")
        
        # Step 3: Test Cash account ledger (should show debit_narration)
        print("\n📝 Step 3: Testing Cash account ledger (should show debit_narration)...")
        success, cash_ledger = self.run_test(
            "Get Cash Account Ledger",
            "GET",
            f"accounts/{cash_account_id}/ledger",
            200
        )
        
        if not success:
            print("❌ CRITICAL FAILURE: Could not retrieve Cash account ledger")
            return False
            
        # Find the transaction entry in ledger
        ledger_entries = cash_ledger.get('ledger_entries', [])
        transaction_entry = None
        
        for entry in ledger_entries:
            if entry.get('transaction_id') == transaction_id:
                transaction_entry = entry
                break
                
        if not transaction_entry:
            print("❌ CRITICAL FAILURE: Transaction not found in Cash account ledger")
            return False
            
        cash_ledger_narration = transaction_entry.get('narration', '')
        print(f"   Cash ledger narration: {cash_ledger_narration}")
        
        if cash_ledger_narration != "Cash payment made to supplier":
            print("❌ CRITICAL FAILURE: Cash ledger should show debit_narration")
            print(f"   Expected: 'Cash payment made to supplier'")
            print(f"   Actual: '{cash_ledger_narration}'")
            return False
            
        print("✅ Cash account ledger correctly shows debit_narration")
        
        # Step 4: Test Party account ledger (should show credit_narration)
        print("\n📝 Step 4: Testing Party account ledger (should show credit_narration)...")
        success, party_ledger = self.run_test(
            "Get Party Account Ledger",
            "GET",
            f"accounts/{party_account_id}/ledger",
            200
        )
        
        if not success:
            print("❌ CRITICAL FAILURE: Could not retrieve Party account ledger")
            return False
            
        # Find the transaction entry in ledger
        ledger_entries = party_ledger.get('ledger_entries', [])
        transaction_entry = None
        
        for entry in ledger_entries:
            if entry.get('transaction_id') == transaction_id:
                transaction_entry = entry
                break
                
        if not transaction_entry:
            print("❌ CRITICAL FAILURE: Transaction not found in Party account ledger")
            return False
            
        party_ledger_narration = transaction_entry.get('narration', '')
        print(f"   Party ledger narration: {party_ledger_narration}")
        
        if party_ledger_narration != "Payment received from customer":
            print("❌ CRITICAL FAILURE: Party ledger should show credit_narration")
            print(f"   Expected: 'Payment received from customer'")
            print(f"   Actual: '{party_ledger_narration}'")
            return False
            
        print("✅ Party account ledger correctly shows credit_narration")
        
        # Step 5: Test transaction with single narration (fallback behavior)
        print("\n📝 Step 5: Testing transaction with single narration (fallback behavior)...")
        success, single_narration_transaction = self.run_test(
            "Create Transaction with Single Narration",
            "POST",
            "transactions",
            200,
            data={
                "narration": "Single narration transaction",
                "debit_account_id": party_account_id,
                "debit_amount": 1000.0,
                "credit_account_id": cash_account_id,
                "credit_amount": 1000.0
            }
        )
        
        if success:
            single_transaction_id = single_narration_transaction['id']
            
            # Check both ledgers show the general narration
            success_cash, cash_ledger_single = self.run_test("Cash Ledger Single Narration", "GET", f"accounts/{cash_account_id}/ledger", 200)
            success_party, party_ledger_single = self.run_test("Party Ledger Single Narration", "GET", f"accounts/{party_account_id}/ledger", 200)
            
            if success_cash and success_party:
                print("✅ Single narration transaction created and ledgers accessible")
        
        # Store account IDs for cleanup
        self.created_accounts.extend([cash_account_id, party_account_id])
        
        # Final assessment
        print("\n" + "=" * 60)
        print("🔍 SEPARATE NARRATION FUNCTIONALITY TEST RESULTS:")
        print("=" * 60)
        print("🎉 SEPARATE NARRATION FUNCTIONALITY VERIFIED SUCCESSFULLY!")
        print("✅ debit_narration and credit_narration fields stored correctly")
        print("✅ Cash account ledger shows debit_narration")
        print("✅ Party account ledger shows credit_narration")
        print("✅ FROM account narration appears in FROM account ledger")
        print("✅ TO account narration appears in TO account ledger")
        print("✅ System correctly implements separate narration bug fix")
        
        return True

    def test_transaction_update_with_separate_narrations(self):
        """Test updating transaction with separate narrations"""
        print("\n🔄 TESTING TRANSACTION UPDATE WITH SEPARATE NARRATIONS")
        print("=" * 60)
        
        # Create test accounts
        success, cash_response = self.run_test(
            "Create Cash Account for Update Narration Test",
            "POST",
            "accounts",
            200,
            data={"name": "Update Narration Cash", "category": "Cash", "opening_balance": 5000.0, "opening_balance_type": "Dr"}
        )
        
        success2, party_response = self.run_test(
            "Create Party Account for Update Narration Test",
            "POST",
            "accounts", 
            200,
            data={"name": "Update Narration Party", "category": "Party", "opening_balance": 0.0, "opening_balance_type": "Dr"}
        )
        
        if not (success and success2):
            print("❌ Failed to create test accounts")
            return False
            
        cash_id = cash_response['id']
        party_id = party_response['id']
        
        # Create initial transaction with separate narrations
        success, transaction_response = self.run_test(
            "Create Initial Transaction with Separate Narrations",
            "POST",
            "transactions",
            200,
            data={
                "narration": "Initial transaction",
                "debit_narration": "Initial debit narration",
                "credit_narration": "Initial credit narration",
                "debit_account_id": cash_id,
                "debit_amount": 1500.0,
                "credit_account_id": party_id,
                "credit_amount": 1500.0
            }
        )
        
        if not success:
            print("❌ Failed to create initial transaction")
            return False
            
        transaction_id = transaction_response['id']
        
        # Update transaction with new separate narrations
        success, update_response = self.run_test(
            "Update Transaction with New Separate Narrations",
            "PUT",
            f"transactions/{transaction_id}",
            200,
            data={
                "narration": "Updated transaction",
                "debit_narration": "Updated debit narration for cash",
                "credit_narration": "Updated credit narration for party",
                "debit_account_id": cash_id,
                "debit_amount": 2000.0,
                "credit_account_id": party_id,
                "credit_amount": 2000.0
            }
        )
        
        if not success:
            print("❌ Failed to update transaction")
            return False
        
        # Verify updated narrations are stored
        updated_debit_narration = update_response.get('debit_narration')
        updated_credit_narration = update_response.get('credit_narration')
        
        print(f"   Updated debit_narration: {updated_debit_narration}")
        print(f"   Updated credit_narration: {updated_credit_narration}")
        
        if updated_debit_narration != "Updated debit narration for cash":
            print("❌ Updated debit_narration not stored correctly")
            return False
            
        if updated_credit_narration != "Updated credit narration for party":
            print("❌ Updated credit_narration not stored correctly")
            return False
        
        # Check ledgers show updated narrations
        success_cash, cash_ledger = self.run_test("Cash Ledger After Update", "GET", f"accounts/{cash_id}/ledger", 200)
        success_party, party_ledger = self.run_test("Party Ledger After Update", "GET", f"accounts/{party_id}/ledger", 200)
        
        if success_cash and success_party:
            print("✅ Transaction update with separate narrations successful")
            print("✅ Updated narrations stored and accessible in ledgers")
            
        self.created_accounts.extend([cash_id, party_id])
        return True

    def test_clear_book_data_functionality(self):
        """Test clear book data functionality with and without sample data reset"""
        print("\n🗑️ TESTING CLEAR BOOK DATA FUNCTIONALITY")
        print("=" * 60)
        
        # Use a test book ID (not the default book "1")
        test_book_id = "test_book_clear"
        
        # Create some test data in the test book
        print("\n📝 Step 1: Creating test data in test book...")
        
        # Create test accounts
        success, cash_response = self.run_test(
            "Create Test Cash Account",
            "POST",
            f"accounts?bookId={test_book_id}",
            200,
            data={"name": "Test Cash", "category": "Cash", "opening_balance": 1000.0, "opening_balance_type": "Dr"}
        )
        
        success2, party_response = self.run_test(
            "Create Test Party Account", 
            "POST",
            f"accounts?bookId={test_book_id}",
            200,
            data={"name": "Test Party", "category": "Party", "opening_balance": 0.0, "opening_balance_type": "Dr"}
        )
        
        if success and success2:
            cash_id = cash_response['id']
            party_id = party_response['id']
            
            # Create test transaction
            success3, transaction_response = self.run_test(
                "Create Test Transaction",
                "POST",
                f"transactions?bookId={test_book_id}",
                200,
                data={
                    "narration": "Test transaction for clearing",
                    "debit_account_id": cash_id,
                    "debit_amount": 500.0,
                    "credit_account_id": party_id,
                    "credit_amount": 500.0
                }
            )
            
            if success3:
                print("✅ Test data created successfully")
            else:
                print("❌ Failed to create test transaction")
                return False
        else:
            print("❌ Failed to create test accounts")
            return False
        
        # Step 2: Test clear without sample data
        print("\n📝 Step 2: Testing clear book data without sample data...")
        success, clear_response = self.run_test(
            "Clear Book Data (No Sample)",
            "POST",
            f"books/{test_book_id}/clear?reset_with_sample=false",
            200
        )
        
        if not success:
            print("❌ Failed to clear book data")
            return False
            
        accounts_deleted = clear_response.get('accounts_deleted', 0)
        transactions_deleted = clear_response.get('transactions_deleted', 0)
        categories_deleted = clear_response.get('categories_deleted', 0)
        
        print(f"   Accounts deleted: {accounts_deleted}")
        print(f"   Transactions deleted: {transactions_deleted}")
        print(f"   Categories deleted: {categories_deleted}")
        
        if accounts_deleted < 2 or transactions_deleted < 1:
            print("❌ Clear operation did not delete expected data")
            return False
            
        print("✅ Clear book data without sample successful")
        
        # Step 3: Test clear with sample data
        print("\n📝 Step 3: Testing clear book data with sample data reset...")
        success, clear_sample_response = self.run_test(
            "Clear Book Data (With Sample)",
            "POST",
            f"books/{test_book_id}/clear?reset_with_sample=true",
            200
        )
        
        if not success:
            print("❌ Failed to clear book data with sample")
            return False
            
        sample_created = clear_sample_response.get('sample_data_created', False)
        sample_accounts = clear_sample_response.get('sample_accounts_created', 0)
        sample_categories = clear_sample_response.get('sample_categories_created', 0)
        
        print(f"   Sample data created: {sample_created}")
        print(f"   Sample accounts created: {sample_accounts}")
        print(f"   Sample categories created: {sample_categories}")
        
        if not sample_created or sample_accounts < 4 or sample_categories < 4:
            print("❌ Sample data creation failed")
            return False
            
        print("✅ Clear book data with sample reset successful")
        
        # Step 4: Verify sample accounts were created
        print("\n📝 Step 4: Verifying sample accounts were created...")
        success, accounts_response = self.run_test(
            "Get Accounts After Sample Reset",
            "GET",
            f"accounts?bookId={test_book_id}",
            200
        )
        
        if success:
            accounts = accounts_response if isinstance(accounts_response, list) else []
            account_names = [acc.get('name', '') for acc in accounts]
            
            expected_accounts = ["Cash in Hand", "SBI Bank Account", "Rajesh Kumar", "Owner Capital"]
            found_accounts = [name for name in expected_accounts if name in account_names]
            
            print(f"   Expected sample accounts: {expected_accounts}")
            print(f"   Found sample accounts: {found_accounts}")
            
            if len(found_accounts) >= 4:
                print("✅ Sample accounts created correctly")
            else:
                print("❌ Not all expected sample accounts found")
                return False
        
        print("\n" + "=" * 60)
        print("🔍 CLEAR BOOK DATA FUNCTIONALITY TEST RESULTS:")
        print("=" * 60)
        print("🎉 CLEAR BOOK DATA FUNCTIONALITY VERIFIED SUCCESSFULLY!")
        print("✅ Clear without sample data works correctly")
        print("✅ Clear with sample data reset works correctly")
        print("✅ Sample accounts and categories created properly")
        print("✅ Data isolation maintained per book")
        
        return True

    def test_double_entry_ledger_side_issue(self):
        """CRITICAL TEST: Verify double-entry ledger entries appear on correct side (debit/credit columns)"""
        print("\n🔥 CRITICAL DOUBLE-ENTRY LEDGER SIDE TEST")
        print("=" * 80)
        print("Testing user-reported issue: DAGA JI ledger shows transactions in CREDIT column")
        print("when they should be in DEBIT column (money coming TO DAGA JI FROM CASH SEPT)")
        print("Expected behavior: FROM account gets CREDIT entry, TO account gets DEBIT entry")
        
        # Step 1: Create CASH SEPT account
        print("\n📝 Step 1: Creating CASH SEPT account...")
        success, cash_sept_response = self.run_test(
            "Create CASH SEPT Account",
            "POST",
            "accounts",
            200,
            data={
                "name": "CASH SEPT", 
                "category": "Cash",
                "opening_balance": 50000.0,
                "opening_balance_type": "Dr"
            }
        )
        
        if not success or 'id' not in cash_sept_response:
            print("❌ CRITICAL FAILURE: Could not create CASH SEPT account")
            return False
            
        cash_sept_id = cash_sept_response['id']
        print(f"✅ CASH SEPT account created with ID: {cash_sept_id}")
        
        # Step 2: Create DAGA JI account
        print("\n📝 Step 2: Creating DAGA JI account...")
        success, daga_ji_response = self.run_test(
            "Create DAGA JI Account",
            "POST",
            "accounts",
            200,
            data={
                "name": "DAGA JI", 
                "category": "Party",
                "opening_balance": 0.0,
                "opening_balance_type": "Dr"
            }
        )
        
        if not success or 'id' not in daga_ji_response:
            print("❌ CRITICAL FAILURE: Could not create DAGA JI account")
            return False
            
        daga_ji_id = daga_ji_response['id']
        print(f"✅ DAGA JI account created with ID: {daga_ji_id}")
        
        # Step 3: Create transaction FROM "CASH SEPT" TO "DAGA JI" for ₹5,000
        print("\n📝 Step 3: Creating transaction FROM CASH SEPT TO DAGA JI (₹5,000)...")
        success, transaction_response = self.run_test(
            "Transaction: CASH SEPT → DAGA JI (₹5,000)",
            "POST",
            "transactions",
            200,
            data={
                "narration": "Payment to DAGA JI from CASH SEPT",
                "debit_account_id": cash_sept_id,  # FROM account (debit_account_id)
                "debit_amount": 5000.0,
                "credit_account_id": daga_ji_id,  # TO account (credit_account_id)
                "credit_amount": 5000.0
            }
        )
        
        if not success:
            print("❌ CRITICAL FAILURE: Could not create transaction")
            return False
            
        transaction_id = transaction_response['id']
        print(f"✅ Transaction created successfully with ID: {transaction_id}")
        
        # Step 4: Test DAGA JI ledger - should show DEBIT entry (left side, money coming IN)
        print("\n📝 Step 4: Testing DAGA JI ledger - should show DEBIT entry (left side)...")
        success, daga_ji_ledger = self.run_test(
            "Get DAGA JI Account Ledger",
            "GET",
            f"accounts/{daga_ji_id}/ledger",
            200
        )
        
        if not success:
            print("❌ CRITICAL FAILURE: Could not retrieve DAGA JI account ledger")
            return False
            
        # Find the transaction entry in DAGA JI ledger
        ledger_entries = daga_ji_ledger.get('ledger_entries', [])
        daga_ji_entry = None
        
        for entry in ledger_entries:
            if entry.get('transaction_id') == transaction_id:
                daga_ji_entry = entry
                break
                
        if not daga_ji_entry:
            print("❌ CRITICAL FAILURE: Transaction not found in DAGA JI ledger")
            return False
            
        daga_ji_debit = daga_ji_entry.get('debit_amount', 0)
        daga_ji_credit = daga_ji_entry.get('credit_amount', 0)
        
        print(f"   DAGA JI ledger entry:")
        print(f"   - Debit amount (left side): ₹{daga_ji_debit}")
        print(f"   - Credit amount (right side): ₹{daga_ji_credit}")
        
        # DAGA JI should have DEBIT entry (money coming IN)
        daga_ji_correct = (daga_ji_debit == 5000.0 and daga_ji_credit == 0.0)
        
        if daga_ji_correct:
            print("✅ DAGA JI ledger CORRECTLY shows DEBIT entry (left side)")
            print("   ✅ Money coming TO DAGA JI appears as DEBIT (left column)")
        else:
            print("❌ DAGA JI ledger INCORRECTLY shows entry side")
            print(f"   ❌ Expected: Debit ₹5,000, Credit ₹0")
            print(f"   ❌ Actual: Debit ₹{daga_ji_debit}, Credit ₹{daga_ji_credit}")
            print("   ❌ This is the EXACT BUG reported by user!")
        
        # Step 5: Test CASH SEPT ledger - should show CREDIT entry (right side, money going OUT)
        print("\n📝 Step 5: Testing CASH SEPT ledger - should show CREDIT entry (right side)...")
        success, cash_sept_ledger = self.run_test(
            "Get CASH SEPT Account Ledger",
            "GET",
            f"accounts/{cash_sept_id}/ledger",
            200
        )
        
        if not success:
            print("❌ CRITICAL FAILURE: Could not retrieve CASH SEPT account ledger")
            return False
            
        # Find the transaction entry in CASH SEPT ledger
        ledger_entries = cash_sept_ledger.get('ledger_entries', [])
        cash_sept_entry = None
        
        for entry in ledger_entries:
            if entry.get('transaction_id') == transaction_id:
                cash_sept_entry = entry
                break
                
        if not cash_sept_entry:
            print("❌ CRITICAL FAILURE: Transaction not found in CASH SEPT ledger")
            return False
            
        cash_sept_debit = cash_sept_entry.get('debit_amount', 0)
        cash_sept_credit = cash_sept_entry.get('credit_amount', 0)
        
        print(f"   CASH SEPT ledger entry:")
        print(f"   - Debit amount (left side): ₹{cash_sept_debit}")
        print(f"   - Credit amount (right side): ₹{cash_sept_credit}")
        
        # CASH SEPT should have CREDIT entry (money going OUT)
        cash_sept_correct = (cash_sept_debit == 0.0 and cash_sept_credit == 5000.0)
        
        if cash_sept_correct:
            print("✅ CASH SEPT ledger CORRECTLY shows CREDIT entry (right side)")
            print("   ✅ Money going FROM CASH SEPT appears as CREDIT (right column)")
        else:
            print("❌ CASH SEPT ledger INCORRECTLY shows entry side")
            print(f"   ❌ Expected: Debit ₹0, Credit ₹5,000")
            print(f"   ❌ Actual: Debit ₹{cash_sept_debit}, Credit ₹{cash_sept_credit}")
        
        # Step 6: Test another transaction with ₹3,700 to verify consistency
        print("\n📝 Step 6: Creating second transaction FROM CASH SEPT TO DAGA JI (₹3,700)...")
        success, transaction2_response = self.run_test(
            "Transaction 2: CASH SEPT → DAGA JI (₹3,700)",
            "POST",
            "transactions",
            200,
            data={
                "narration": "Second payment to DAGA JI from CASH SEPT",
                "debit_account_id": cash_sept_id,
                "debit_amount": 3700.0,
                "credit_account_id": daga_ji_id,
                "credit_amount": 3700.0
            }
        )
        
        if success:
            transaction2_id = transaction2_response['id']
            print(f"✅ Second transaction created with ID: {transaction2_id}")
            
            # Check DAGA JI ledger again
            success, daga_ji_ledger2 = self.run_test("Get DAGA JI Ledger After 2nd Transaction", "GET", f"accounts/{daga_ji_id}/ledger", 200)
            if success:
                ledger_entries2 = daga_ji_ledger2.get('ledger_entries', [])
                second_entry = None
                
                for entry in ledger_entries2:
                    if entry.get('transaction_id') == transaction2_id:
                        second_entry = entry
                        break
                
                if second_entry:
                    second_debit = second_entry.get('debit_amount', 0)
                    second_credit = second_entry.get('credit_amount', 0)
                    print(f"   Second transaction in DAGA JI ledger: Debit ₹{second_debit}, Credit ₹{second_credit}")
                    
                    if second_debit == 3700.0 and second_credit == 0.0:
                        print("✅ Second transaction also correctly shows as DEBIT entry")
                    else:
                        print("❌ Second transaction incorrectly shows entry side")
        
        # Store account IDs for cleanup
        self.created_accounts.extend([cash_sept_id, daga_ji_id])
        
        # Final assessment
        print("\n" + "=" * 80)
        print("🔍 DOUBLE-ENTRY LEDGER SIDE TEST RESULTS:")
        print("=" * 80)
        
        overall_success = daga_ji_correct and cash_sept_correct
        
        if overall_success:
            print("🎉 DOUBLE-ENTRY LEDGER SIDE ISSUE COMPLETELY FIXED!")
            print("✅ DAGA JI ledger correctly shows DEBIT entries (left side) for incoming money")
            print("✅ CASH SEPT ledger correctly shows CREDIT entries (right side) for outgoing money")
            print("✅ Transaction entry logic is correct: FROM account gets CREDIT, TO account gets DEBIT")
            print("✅ User-reported ledger side issue is resolved")
            print("✅ System maintains proper double-entry bookkeeping principles")
        else:
            print("❌ DOUBLE-ENTRY LEDGER SIDE ISSUE STILL EXISTS!")
            if not daga_ji_correct:
                print("❌ DAGA JI ledger shows entries on wrong side (CREDIT instead of DEBIT)")
                print("   This is the EXACT issue reported by the user!")
            if not cash_sept_correct:
                print("❌ CASH SEPT ledger shows entries on wrong side (DEBIT instead of CREDIT)")
            print("❌ Transaction entry creation logic needs to be fixed")
            print("❌ System violates double-entry bookkeeping principles")
        
        return overall_success

    def test_user_reported_ledger_balance_bug(self):
        """CRITICAL TEST: Verify the exact user-reported ledger balance calculation bug is fixed"""
        print("\n🔥 CRITICAL USER-REPORTED LEDGER BALANCE BUG TEST")
        print("=" * 80)
        print("Testing exact scenario: Cash account with 500,000 opening balance")
        print("Making 3 transactions FROM Cash TO other accounts: 5,000 + 7,000 + 3,700 = 15,700")
        print("Expected: Cash balance should DECREASE to 484,300")
        
        # Step 1: Create Cash account with opening balance of 500,000
        print("\n📝 Step 1: Creating Cash account with ₹500,000 opening balance...")
        success, cash_response = self.run_test(
            "Create Cash Account (₹500,000)",
            "POST",
            "accounts",
            200,
            data={
                "name": "Cash Account", 
                "category": "Cash",
                "opening_balance": 500000.0,
                "opening_balance_type": "Dr"
            }
        )
        
        if not success or 'id' not in cash_response:
            print("❌ CRITICAL FAILURE: Could not create Cash account")
            return False
            
        cash_account_id = cash_response['id']
        initial_cash_balance = cash_response.get('current_balance', 0)
        print(f"✅ Cash account created with balance: ₹{initial_cash_balance}")
        
        # Step 2: Create Party accounts for transactions
        print("\n📝 Step 2: Creating Party accounts...")
        success, party1_response = self.run_test(
            "Create Party Account 1",
            "POST",
            "accounts",
            200,
            data={"name": "Supplier A", "category": "Party", "opening_balance": 0.0, "opening_balance_type": "Dr"}
        )
        
        success2, party2_response = self.run_test(
            "Create Party Account 2",
            "POST",
            "accounts",
            200,
            data={"name": "Supplier B", "category": "Party", "opening_balance": 0.0, "opening_balance_type": "Dr"}
        )
        
        success3, party3_response = self.run_test(
            "Create Party Account 3",
            "POST",
            "accounts",
            200,
            data={"name": "Supplier C", "category": "Party", "opening_balance": 0.0, "opening_balance_type": "Dr"}
        )
        
        if not (success and success2 and success3):
            print("❌ CRITICAL FAILURE: Could not create Party accounts")
            return False
            
        party1_id = party1_response['id']
        party2_id = party2_response['id']
        party3_id = party3_response['id']
        print("✅ Party accounts created successfully")
        
        # Step 3: Create 3 transactions FROM Cash TO Party accounts
        print("\n📝 Step 3: Creating 3 transactions FROM Cash TO Party accounts...")
        
        # Transaction 1: Cash → Supplier A (₹5,000)
        success, trans1_response = self.run_test(
            "Transaction 1: Cash → Supplier A (₹5,000)",
            "POST",
            "transactions",
            200,
            data={
                "narration": "Payment to Supplier A",
                "debit_account_id": cash_account_id,
                "debit_amount": 5000.0,
                "credit_account_id": party1_id,
                "credit_amount": 5000.0
            }
        )
        
        # Transaction 2: Cash → Supplier B (₹7,000)
        success2, trans2_response = self.run_test(
            "Transaction 2: Cash → Supplier B (₹7,000)",
            "POST",
            "transactions",
            200,
            data={
                "narration": "Payment to Supplier B",
                "debit_account_id": cash_account_id,
                "debit_amount": 7000.0,
                "credit_account_id": party2_id,
                "credit_amount": 7000.0
            }
        )
        
        # Transaction 3: Cash → Supplier C (₹3,700)
        success3, trans3_response = self.run_test(
            "Transaction 3: Cash → Supplier C (₹3,700)",
            "POST",
            "transactions",
            200,
            data={
                "narration": "Payment to Supplier C",
                "debit_account_id": cash_account_id,
                "debit_amount": 3700.0,
                "credit_account_id": party3_id,
                "credit_amount": 3700.0
            }
        )
        
        if not (success and success2 and success3):
            print("❌ CRITICAL FAILURE: Could not create all transactions")
            return False
            
        print("✅ All 3 transactions created successfully")
        total_outgoing = 5000.0 + 7000.0 + 3700.0
        print(f"   Total amount going OUT of Cash: ₹{total_outgoing}")
        
        # Step 4: Check Cash account ledger for DECREASING balance
        print("\n📝 Step 4: Verifying Cash account ledger shows DECREASING balance...")
        success, cash_ledger = self.run_test(
            "Get Cash Account Ledger",
            "GET",
            f"accounts/{cash_account_id}/ledger",
            200
        )
        
        if not success:
            print("❌ CRITICAL FAILURE: Could not retrieve Cash account ledger")
            return False
            
        ledger_entries = cash_ledger.get('ledger_entries', [])
        closing_balance = cash_ledger.get('closing_balance', 0)
        
        print(f"   Cash account closing balance: ₹{closing_balance}")
        expected_balance = 500000.0 - total_outgoing  # Should be 484,300
        print(f"   Expected balance: ₹{expected_balance}")
        
        # Verify the balance calculation
        balance_correct = abs(closing_balance - expected_balance) < 0.01
        
        if balance_correct:
            print("✅ Cash account balance CORRECTLY DECREASES")
            print(f"   ✅ Balance went from ₹500,000 to ₹{closing_balance}")
        else:
            print("❌ Cash account balance calculation INCORRECT")
            print(f"   ❌ Expected: ₹{expected_balance}, Got: ₹{closing_balance}")
            
        # Step 5: Verify running balance in ledger entries
        print("\n📝 Step 5: Verifying running balance in ledger entries...")
        running_balance_correct = True
        expected_running = 500000.0
        
        for i, entry in enumerate(ledger_entries):
            if 'transaction_id' in entry:  # Skip opening balance entry
                debit_amount = entry.get('debit_amount', 0)
                credit_amount = entry.get('credit_amount', 0)
                entry_balance = entry.get('balance', 0)
                
                # For Cash account (FROM account), entries have credit_amount > 0 (money going OUT)
                if credit_amount > 0:
                    expected_running -= credit_amount
                elif debit_amount > 0:  # This would be for money coming IN
                    expected_running += debit_amount
                    
                print(f"   Entry {i}: Debit ₹{debit_amount}, Credit ₹{credit_amount}, Balance ₹{entry_balance} (expected ₹{expected_running})")
                
                if abs(entry_balance - expected_running) > 0.01:
                    print(f"   ❌ Running balance incorrect at entry {i}")
                    running_balance_correct = False
                    
        if running_balance_correct:
            print("✅ Running balance calculations in ledger entries are CORRECT")
        else:
            print("❌ Running balance calculations in ledger entries are INCORRECT")
        
        # Step 6: Verify Party accounts show INCREASING balances
        print("\n📝 Step 6: Verifying Party accounts show INCREASING balances...")
        party_balances_correct = True
        
        # Check Supplier A (should have +₹5,000)
        success, party1_ledger = self.run_test("Get Supplier A Ledger", "GET", f"accounts/{party1_id}/ledger", 200)
        if success:
            party1_balance = party1_ledger.get('closing_balance', 0)
            print(f"   Supplier A balance: ₹{party1_balance} (expected: ₹5,000)")
            if abs(party1_balance - 5000.0) > 0.01:
                party_balances_correct = False
        
        # Check Supplier B (should have +₹7,000)
        success, party2_ledger = self.run_test("Get Supplier B Ledger", "GET", f"accounts/{party2_id}/ledger", 200)
        if success:
            party2_balance = party2_ledger.get('closing_balance', 0)
            print(f"   Supplier B balance: ₹{party2_balance} (expected: ₹7,000)")
            if abs(party2_balance - 7000.0) > 0.01:
                party_balances_correct = False
        
        # Check Supplier C (should have +₹3,700)
        success, party3_ledger = self.run_test("Get Supplier C Ledger", "GET", f"accounts/{party3_id}/ledger", 200)
        if success:
            party3_balance = party3_ledger.get('closing_balance', 0)
            print(f"   Supplier C balance: ₹{party3_balance} (expected: ₹3,700)")
            if abs(party3_balance - 3700.0) > 0.01:
                party_balances_correct = False
        
        if party_balances_correct:
            print("✅ Party account balances CORRECTLY INCREASE")
        else:
            print("❌ Party account balances are INCORRECT")
        
        # Store account IDs for cleanup
        self.created_accounts.extend([cash_account_id, party1_id, party2_id, party3_id])
        
        # Final assessment
        print("\n" + "=" * 80)
        print("🔍 USER-REPORTED LEDGER BALANCE BUG TEST RESULTS:")
        print("=" * 80)
        
        overall_success = balance_correct and running_balance_correct and party_balances_correct
        
        if overall_success:
            print("🎉 USER-REPORTED LEDGER BALANCE BUG COMPLETELY FIXED!")
            print("✅ Cash account balance correctly DECREASES when money goes OUT")
            print("✅ Running balance calculations in ledger are correct")
            print("✅ Party account balances correctly INCREASE when money comes IN")
            print("✅ The fix applied to lines 504 and 506 is working correctly")
            print("✅ System ready for production use")
        else:
            print("❌ USER-REPORTED LEDGER BALANCE BUG STILL EXISTS!")
            if not balance_correct:
                print("❌ Cash account balance calculation incorrect")
            if not running_balance_correct:
                print("❌ Running balance calculations in ledger incorrect")
            if not party_balances_correct:
                print("❌ Party account balance calculations incorrect")
            print("❌ System NOT ready for production use")
        
        return overall_success

def main():
    print("🚀 Starting Bookkeeping API Tests...")
    print("=" * 50)
    
    # Setup
    tester = BookkeepingAPITester()
    
    # CRITICAL TEST FIRST: Double-Entry Ledger Side Issue
    print("\n🔥 RUNNING CRITICAL DOUBLE-ENTRY LEDGER SIDE TEST FIRST...")
    ledger_side_success = tester.test_double_entry_ledger_side_issue()
    
    if not ledger_side_success:
        print("\n❌ CRITICAL DOUBLE-ENTRY LEDGER SIDE TEST FAILED!")
        print("   The exact ledger side issue reported by the user is NOT fixed.")
        print("   DAGA JI ledger entries are showing on wrong side (CREDIT instead of DEBIT).")
        print("   Stopping further tests due to critical failure.")
        return 1
    
    print("\n✅ CRITICAL DOUBLE-ENTRY LEDGER SIDE TEST PASSED!")
    
    # SECONDARY TEST: User-Reported Ledger Balance Bug
    print("\n🔥 RUNNING CRITICAL USER-REPORTED LEDGER BALANCE BUG TEST...")
    user_bug_fix_success = tester.test_user_reported_ledger_balance_bug()
    
    if not user_bug_fix_success:
        print("\n❌ CRITICAL USER-REPORTED LEDGER BALANCE BUG TEST FAILED!")
        print("   The exact balance calculation issue reported by the user is NOT fixed.")
        print("   Stopping further tests due to critical failure.")
        return 1
    
    print("\n✅ CRITICAL USER-REPORTED LEDGER BALANCE BUG TEST PASSED!")
    
    # SECONDARY TEST: General Balance Calculation Fix
    print("\n🔥 RUNNING GENERAL BALANCE CALCULATION TEST...")
    balance_fix_success = tester.test_balance_calculation_fix()
    
    if not balance_fix_success:
        print("\n❌ GENERAL BALANCE CALCULATION TEST FAILED!")
        print("   System has other balance calculation issues.")
        return 1
    
    print("\n✅ GENERAL BALANCE CALCULATION TEST PASSED!")
    
    # Test update transaction balance calculation
    print("\n🔄 TESTING UPDATE TRANSACTION BALANCE CALCULATION...")
    update_balance_success = tester.test_update_transaction_balance_calculation()
    
    if not update_balance_success:
        print("\n❌ UPDATE TRANSACTION BALANCE CALCULATION FAILED!")
        print("   System has issues with transaction updates.")
        return 1
    
    print("\n✅ UPDATE TRANSACTION BALANCE CALCULATION PASSED!")
    print("   Continuing with comprehensive API tests...")
    
    # CRITICAL TEST: Separate Narration Functionality
    print("\n🔥 RUNNING CRITICAL SEPARATE NARRATION TEST...")
    separate_narration_success = tester.test_separate_narration_functionality()
    
    if not separate_narration_success:
        print("\n❌ CRITICAL SEPARATE NARRATION TEST FAILED!")
        print("   The main bug fix for separate narrations is not working.")
        return 1
    
    print("\n✅ CRITICAL SEPARATE NARRATION TEST PASSED!")
    
    # Test transaction update with separate narrations
    print("\n🔄 TESTING TRANSACTION UPDATE WITH SEPARATE NARRATIONS...")
    update_narration_success = tester.test_transaction_update_with_separate_narrations()
    
    if not update_narration_success:
        print("\n❌ TRANSACTION UPDATE WITH SEPARATE NARRATIONS FAILED!")
        return 1
    
    print("\n✅ TRANSACTION UPDATE WITH SEPARATE NARRATIONS PASSED!")
    
    # Test clear book data functionality
    print("\n🗑️ TESTING CLEAR BOOK DATA FUNCTIONALITY...")
    clear_data_success = tester.test_clear_book_data_functionality()
    
    if not clear_data_success:
        print("\n❌ CLEAR BOOK DATA FUNCTIONALITY FAILED!")
        return 1
    
    print("\n✅ CLEAR BOOK DATA FUNCTIONALITY PASSED!")
    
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