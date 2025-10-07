import requests
import sys
import json
from datetime import datetime

class BookkeepingAPITester:
    def __init__(self, base_url="https://finance-wizard-36.preview.emergentagent.com"):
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
        return 0
    else:
        print(f"⚠️  {tester.tests_run - tester.tests_passed} tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())