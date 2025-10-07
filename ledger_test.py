import requests
import json

class LedgerTester:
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

    def test_account_ledger(self, account_id, account_name):
        """Test account ledger to see transaction history and running balance"""
        print(f"\n📊 Testing ledger for {account_name}...")
        success, ledger_data = self.make_request('GET', f'accounts/{account_id}/ledger')
        
        if not success:
            print(f"❌ Failed to get ledger for {account_name}")
            return False
        
        print(f"   Account: {ledger_data['account']['name']}")
        print(f"   Current Balance: ₹{ledger_data['account']['current_balance']}")
        print(f"   Closing Balance: ₹{ledger_data['closing_balance']}")
        
        print(f"   Transaction History:")
        for entry in ledger_data['ledger_entries']:
            debit = entry['debit_amount']
            credit = entry['credit_amount']
            balance = entry['balance']
            narration = entry['narration']
            other_account = entry['other_account']
            
            if debit > 0:
                print(f"     Dr ₹{debit:,.2f} | {narration} | To: {other_account} | Balance: ₹{balance:,.2f}")
            elif credit > 0:
                print(f"     Cr ₹{credit:,.2f} | {narration} | From: {other_account} | Balance: ₹{balance:,.2f}")
            else:
                print(f"     {narration} | Balance: ₹{balance:,.2f}")
        
        return True

def main():
    print("🚀 Testing Account Ledgers...")
    print("=" * 50)
    
    tester = LedgerTester()
    
    # Get all accounts first
    success, accounts = tester.make_request('GET', 'accounts')
    if not success:
        print("❌ Failed to get accounts")
        return 1
    
    # Test ledgers for Cash and Party accounts
    for account in accounts:
        if account['name'] in ['Cash', 'Abhilasha'] or 'Cash' in account['name']:
            tester.test_account_ledger(account['id'], account['name'])
    
    print("\n" + "=" * 50)
    print("✅ Ledger testing completed")
    return 0

if __name__ == "__main__":
    exit(main())