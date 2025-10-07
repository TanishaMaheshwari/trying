import React, { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Link, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { Button } from './components/ui/button';
import { Card, CardHeader, CardTitle, CardContent } from './components/ui/card';
import { Input } from './components/ui/input';
import { Label } from './components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './components/ui/select';
import { Textarea } from './components/ui/textarea';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from './components/ui/dialog';
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from './components/ui/dropdown-menu';
import { AlertDialog, AlertDialogAction, AlertDialogCancel, AlertDialogContent, AlertDialogDescription, AlertDialogFooter, AlertDialogHeader, AlertDialogTitle, AlertDialogTrigger } from './components/ui/alert-dialog';
import { Badge } from './components/ui/badge';
import { AlertCircle, Plus, DollarSign, TrendingUp, TrendingDown, Wallet, Edit2, Trash2, MoreVertical } from 'lucide-react';
import '@/App.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Dashboard Component
const Dashboard = () => {
  const [summary, setSummary] = useState(null);
  const [recentTransactions, setRecentTransactions] = useState([]);
  const navigate = useNavigate();

  useEffect(() => {
    fetchSummary();
    fetchRecentTransactions();
  }, []);

  const fetchSummary = async () => {
    try {
      const response = await axios.get(`${API}/summary`);
      setSummary(response.data);
    } catch (error) {
      console.error('Error fetching summary:', error);
    }
  };

  const fetchRecentTransactions = async () => {
    try {
      const response = await axios.get(`${API}/transactions?limit=5`);
      setRecentTransactions(response.data);
    } catch (error) {
      console.error('Error fetching transactions:', error);
    }
  };

  if (!summary) {
    return <div className="flex justify-center items-center h-64">Loading...</div>;
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-4xl font-bold text-slate-900">Account Dashboard</h1>
          <p className="text-slate-600 mt-2">Manage your bookkeeping and transactions</p>
        </div>
        <Button 
          onClick={() => navigate('/add-transaction')} 
          className="bg-emerald-600 hover:bg-emerald-700"
          data-testid="add-transaction-btn"
        >
          <Plus className="w-4 h-4 mr-2" />
          Add Transaction
        </Button>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card className="bg-gradient-to-br from-blue-50 to-blue-100 border-blue-200" data-testid="total-debit-card">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-blue-800">Total Debit</CardTitle>
            <TrendingUp className="h-4 w-4 text-blue-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-blue-900" data-testid="total-debit-amount">
              ₹{summary.total_debit.toLocaleString()}
            </div>
          </CardContent>
        </Card>

        <Card className="bg-gradient-to-br from-red-50 to-red-100 border-red-200" data-testid="total-credit-card">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-red-800">Total Credit</CardTitle>
            <TrendingDown className="h-4 w-4 text-red-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-red-900" data-testid="total-credit-amount">
              ₹{summary.total_credit.toLocaleString()}
            </div>
          </CardContent>
        </Card>

        <Card className="bg-gradient-to-br from-emerald-50 to-emerald-100 border-emerald-200" data-testid="cash-balance-card">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-emerald-800">Cash Balance</CardTitle>
            <Wallet className="h-4 w-4 text-emerald-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-emerald-900" data-testid="cash-balance-amount">
              ₹{summary.cash_balance.toLocaleString()}
            </div>
          </CardContent>
        </Card>

        <Card className="bg-gradient-to-br from-amber-50 to-amber-100 border-amber-200" data-testid="net-difference-card">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-amber-800">Net Difference</CardTitle>
            <DollarSign className="h-4 w-4 text-amber-600" />
          </CardHeader>
          <CardContent>
            <div className={`text-2xl font-bold ${summary.net_difference >= 0 ? 'text-emerald-600' : 'text-red-600'}`} data-testid="net-difference-amount">
              ₹{summary.net_difference.toLocaleString()}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Recent Transactions */}
      <Card data-testid="recent-transactions-card">
        <CardHeader>
          <CardTitle>Recent Transactions</CardTitle>
        </CardHeader>
        <CardContent>
          {recentTransactions.length === 0 ? (
            <p className="text-slate-500">No transactions yet</p>
          ) : (
            <div className="space-y-4">
              {recentTransactions.map((transaction) => (
                <div key={transaction.id} className="flex justify-between items-center p-4 border rounded-lg" data-testid={`transaction-${transaction.id}`}>
                  <div>
                    <p className="font-medium">{transaction.narration}</p>
                    <p className="text-sm text-slate-500">
                      {new Date(transaction.date).toLocaleDateString()}
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="font-bold">₹{transaction.total_debit.toLocaleString()}</p>
                    <p className="text-sm text-slate-500">
                      {transaction.entries.map(e => e.account_name).join(' → ')}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
};

// Add Transaction Component
const AddTransaction = () => {
  const [accounts, setAccounts] = useState([]);
  const [formData, setFormData] = useState({
    narration: '',
    debit_account_id: '',
    debit_amount: '',
    credit_account_id: '',
    credit_amount: ''
  });
  const [showAddAccount, setShowAddAccount] = useState(false);
  const [newAccount, setNewAccount] = useState({ name: '', category: '' });
  const navigate = useNavigate();

  useEffect(() => {
    fetchAccounts();
  }, []);

  const fetchAccounts = async () => {
    try {
      const response = await axios.get(`${API}/accounts`);
      setAccounts(response.data);
    } catch (error) {
      console.error('Error fetching accounts:', error);
    }
  };

  const handleInputChange = (field, value) => {
    setFormData(prev => {
      const updated = { ...prev, [field]: value };
      
      // Auto-sync amounts
      if (field === 'debit_amount') {
        updated.credit_amount = value;
      } else if (field === 'credit_amount') {
        updated.debit_amount = value;
      }
      
      return updated;
    });
  };

  const createAccount = async () => {
    try {
      await axios.post(`${API}/accounts`, newAccount);
      setNewAccount({ name: '', category: '' });
      setShowAddAccount(false);
      fetchAccounts();
    } catch (error) {
      console.error('Error creating account:', error);
    }
  };

  const submitTransaction = async (e) => {
    e.preventDefault();
    
    if (!formData.debit_account_id || !formData.credit_account_id || !formData.debit_amount) {
      alert('Please fill all fields');
      return;
    }

    try {
      await axios.post(`${API}/transactions`, {
        ...formData,
        debit_amount: parseFloat(formData.debit_amount),
        credit_amount: parseFloat(formData.credit_amount)
      });
      
      navigate('/');
    } catch (error) {
      console.error('Error creating transaction:', error);
      alert('Error creating transaction');
    }
  };

  return (
    <div className="max-w-2xl mx-auto space-y-8">
      <div className="flex justify-between items-center">
        <h1 className="text-4xl font-bold text-slate-900">Add Transaction</h1>
        <Button variant="outline" onClick={() => navigate('/')} data-testid="back-to-dashboard-btn">
          ← Back to Dashboard
        </Button>
      </div>

      <Card data-testid="transaction-form-card">
        <CardHeader>
          <CardTitle>New Transaction Entry</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={submitTransaction} className="space-y-6">
            <div>
              <Label htmlFor="narration">Narration</Label>
              <Textarea
                id="narration"
                placeholder="Description of transaction..."
                value={formData.narration}
                onChange={(e) => handleInputChange('narration', e.target.value)}
                data-testid="narration-input"
              />
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Debit Side */}
              <div className="space-y-4 p-4 border border-blue-200 rounded-lg bg-blue-50">
                <h3 className="font-semibold text-blue-800">Debit</h3>
                
                <div>
                  <Label htmlFor="debit-account">Account</Label>
                  <Select value={formData.debit_account_id} onValueChange={(value) => handleInputChange('debit_account_id', value)} data-testid="debit-account-select">
                    <SelectTrigger>
                      <SelectValue placeholder="Select debit account" />
                    </SelectTrigger>
                    <SelectContent>
                      {accounts.map((account) => (
                        <SelectItem key={account.id} value={account.id}>
                          {account.name} ({account.category})
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                <div>
                  <Label htmlFor="debit-amount">Amount</Label>
                  <Input
                    id="debit-amount"
                    type="number"
                    step="0.01"
                    placeholder="0.00"
                    value={formData.debit_amount}
                    onChange={(e) => handleInputChange('debit_amount', e.target.value)}
                    data-testid="debit-amount-input"
                  />
                </div>
              </div>

              {/* Credit Side */}
              <div className="space-y-4 p-4 border border-red-200 rounded-lg bg-red-50">
                <h3 className="font-semibold text-red-800">Credit</h3>
                
                <div>
                  <Label htmlFor="credit-account">Account</Label>
                  <Select value={formData.credit_account_id} onValueChange={(value) => handleInputChange('credit_account_id', value)} data-testid="credit-account-select">
                    <SelectTrigger>
                      <SelectValue placeholder="Select credit account" />
                    </SelectTrigger>
                    <SelectContent>
                      {accounts.map((account) => (
                        <SelectItem key={account.id} value={account.id}>
                          {account.name} ({account.category})
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                <div>
                  <Label htmlFor="credit-amount">Amount</Label>
                  <Input
                    id="credit-amount"
                    type="number"
                    step="0.01"
                    placeholder="0.00"
                    value={formData.credit_amount}
                    onChange={(e) => handleInputChange('credit_amount', e.target.value)}
                    data-testid="credit-amount-input"
                  />
                </div>
              </div>
            </div>

            <div className="flex gap-4">
              <Button type="submit" className="flex-1 bg-emerald-600 hover:bg-emerald-700" data-testid="submit-transaction-btn">
                Record Transaction
              </Button>
              
              <Dialog open={showAddAccount} onOpenChange={setShowAddAccount}>
                <DialogTrigger asChild>
                  <Button variant="outline" data-testid="add-new-account-btn">
                    <Plus className="w-4 h-4 mr-2" />
                    Add Account
                  </Button>
                </DialogTrigger>
                <DialogContent data-testid="add-account-dialog">
                  <DialogHeader>
                    <DialogTitle>Add New Account</DialogTitle>
                  </DialogHeader>
                  <div className="space-y-4">
                    <div>
                      <Label htmlFor="account-name">Account Name</Label>
                      <Input
                        id="account-name"
                        placeholder="Enter account name"
                        value={newAccount.name}
                        onChange={(e) => setNewAccount(prev => ({ ...prev, name: e.target.value }))}
                        data-testid="new-account-name-input"
                      />
                    </div>
                    <div>
                      <Label htmlFor="account-category">Category</Label>
                      <Select value={newAccount.category} onValueChange={(value) => setNewAccount(prev => ({ ...prev, category: value }))} data-testid="new-account-category-select">
                        <SelectTrigger>
                          <SelectValue placeholder="Select category" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="Capital">Capital</SelectItem>
                          <SelectItem value="Party">Party</SelectItem>
                          <SelectItem value="Cash">Cash</SelectItem>
                          <SelectItem value="Other">Other</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>
                    <Button onClick={createAccount} className="w-full" data-testid="create-account-btn">
                      Create Account
                    </Button>
                  </div>
                </DialogContent>
              </Dialog>
            </div>
          </form>
        </CardContent>
      </Card>
    </div>
  );
};

// Accounts Management Component
const AccountsPage = () => {
  const [accounts, setAccounts] = useState([]);
  const [editingAccount, setEditingAccount] = useState(null);
  const [showEditDialog, setShowEditDialog] = useState(false);
  const [editFormData, setEditFormData] = useState({ name: '', category: '' });
  const [deleteConfirmAccount, setDeleteConfirmAccount] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    fetchAccounts();
  }, []);

  const fetchAccounts = async () => {
    try {
      const response = await axios.get(`${API}/accounts`);
      setAccounts(response.data);
    } catch (error) {
      console.error('Error fetching accounts:', error);
    }
  };

  const getCategoryColor = (category) => {
    const colors = {
      Capital: 'bg-purple-100 text-purple-800',
      Party: 'bg-blue-100 text-blue-800',
      Cash: 'bg-green-100 text-green-800',
      Other: 'bg-gray-100 text-gray-800'
    };
    return colors[category] || 'bg-gray-100 text-gray-800';
  };

  const handleEditAccount = (account) => {
    setEditingAccount(account);
    setEditFormData({ name: account.name, category: account.category });
    setShowEditDialog(true);
  };

  const handleUpdateAccount = async () => {
    try {
      await axios.put(`${API}/accounts/${editingAccount.id}`, editFormData);
      setShowEditDialog(false);
      setEditingAccount(null);
      setEditFormData({ name: '', category: '' });
      fetchAccounts();
    } catch (error) {
      console.error('Error updating account:', error);
      alert('Error updating account');
    }
  };

  const handleDeleteAccount = async (accountId) => {
    try {
      await axios.delete(`${API}/accounts/${accountId}`);
      setDeleteConfirmAccount(null);
      fetchAccounts();
    } catch (error) {
      console.error('Error deleting account:', error);
      if (error.response?.data?.detail?.includes('existing transactions')) {
        alert('Cannot delete account with existing transactions');
      } else {
        alert('Error deleting account');
      }
    }
  };

  return (
    <div className="space-y-8">
      <div className="flex justify-between items-center">
        <h1 className="text-4xl font-bold text-slate-900">Accounts</h1>
        <Button variant="outline" onClick={() => navigate('/')} data-testid="back-to-dashboard-from-accounts-btn">
          ← Back to Dashboard
        </Button>
      </div>

      <Card data-testid="accounts-list-card">
        <CardHeader>
          <CardTitle>All Accounts</CardTitle>
        </CardHeader>
        <CardContent>
          {accounts.length === 0 ? (
            <p className="text-slate-500">No accounts created yet</p>
          ) : (
            <div className="space-y-4">
              {accounts.map((account) => (
                <div key={account.id} className="flex justify-between items-center p-4 border rounded-lg hover:shadow-md transition-shadow" data-testid={`account-${account.id}`}>
                  <div>
                    <h3 className="font-semibold">{account.name}</h3>
                    <Badge className={getCategoryColor(account.category)}>
                      {account.category}
                    </Badge>
                  </div>
                  <div className="flex items-center gap-4">
                    <div className="text-right">
                      <p className={`font-bold text-lg ${account.current_balance >= 0 ? 'text-emerald-600' : 'text-red-600'}`} data-testid={`account-balance-${account.id}`}>
                        ₹{account.current_balance.toLocaleString()}
                      </p>
                      <p className="text-sm text-slate-500">Current Balance</p>
                    </div>
                    
                    {/* Actions Dropdown */}
                    <DropdownMenu>
                      <DropdownMenuTrigger asChild>
                        <Button variant="ghost" className="h-8 w-8 p-0" data-testid={`account-actions-${account.id}`}>
                          <MoreVertical className="h-4 w-4" />
                        </Button>
                      </DropdownMenuTrigger>
                      <DropdownMenuContent align="end">
                        <DropdownMenuItem onClick={() => handleEditAccount(account)} data-testid={`edit-account-${account.id}`}>
                          <Edit2 className="mr-2 h-4 w-4" />
                          Edit
                        </DropdownMenuItem>
                        <DropdownMenuItem 
                          onClick={() => setDeleteConfirmAccount(account)} 
                          className="text-red-600"
                          data-testid={`delete-account-${account.id}`}
                        >
                          <Trash2 className="mr-2 h-4 w-4" />
                          Delete
                        </DropdownMenuItem>
                      </DropdownMenuContent>
                    </DropdownMenu>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Edit Account Dialog */}
      <Dialog open={showEditDialog} onOpenChange={setShowEditDialog}>
        <DialogContent data-testid="edit-account-dialog">
          <DialogHeader>
            <DialogTitle>Edit Account</DialogTitle>
          </DialogHeader>
          <div className="space-y-4">
            <div>
              <Label htmlFor="edit-account-name">Account Name</Label>
              <Input
                id="edit-account-name"
                placeholder="Enter account name"
                value={editFormData.name}
                onChange={(e) => setEditFormData(prev => ({ ...prev, name: e.target.value }))}
                data-testid="edit-account-name-input"
              />
            </div>
            <div>
              <Label htmlFor="edit-account-category">Category</Label>
              <Select value={editFormData.category} onValueChange={(value) => setEditFormData(prev => ({ ...prev, category: value }))} data-testid="edit-account-category-select">
                <SelectTrigger>
                  <SelectValue placeholder="Select category" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="Capital">Capital</SelectItem>
                  <SelectItem value="Party">Party</SelectItem>
                  <SelectItem value="Cash">Cash</SelectItem>
                  <SelectItem value="Other">Other</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="flex gap-2">
              <Button onClick={handleUpdateAccount} className="flex-1" data-testid="save-account-changes-btn">
                Save Changes
              </Button>
              <Button variant="outline" onClick={() => setShowEditDialog(false)} data-testid="cancel-edit-btn">
                Cancel
              </Button>
            </div>
          </div>
        </DialogContent>
      </Dialog>

      {/* Delete Confirmation Alert Dialog */}
      <AlertDialog open={!!deleteConfirmAccount} onOpenChange={() => setDeleteConfirmAccount(null)}>
        <AlertDialogContent data-testid="delete-confirm-dialog">
          <AlertDialogHeader>
            <AlertDialogTitle>Delete Account</AlertDialogTitle>
            <AlertDialogDescription>
              Are you sure you want to delete "{deleteConfirmAccount?.name}"? This action cannot be undone.
              {deleteConfirmAccount && (
                <div className="mt-2 p-2 bg-amber-50 border border-amber-200 rounded">
                  <p className="text-sm text-amber-800">
                    <strong>Note:</strong> Accounts with existing transactions cannot be deleted.
                  </p>
                </div>
              )}
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel data-testid="cancel-delete-btn">Cancel</AlertDialogCancel>
            <AlertDialogAction 
              onClick={() => handleDeleteAccount(deleteConfirmAccount.id)}
              className="bg-red-600 hover:bg-red-700"
              data-testid="confirm-delete-btn"
            >
              Delete Account
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
};

// Main App Component
function App() {
  return (
    <div className="App min-h-screen bg-slate-50">
      <BrowserRouter>
        <div className="container mx-auto px-4 py-8">
          {/* Navigation */}
          <nav className="mb-8">
            <div className="flex gap-4">
              <Link to="/" className="text-emerald-600 hover:text-emerald-700 font-medium" data-testid="nav-dashboard">
                Dashboard
              </Link>
              <Link to="/accounts" className="text-slate-600 hover:text-slate-700 font-medium" data-testid="nav-accounts">
                Accounts
              </Link>
              <Link to="/add-transaction" className="text-slate-600 hover:text-slate-700 font-medium" data-testid="nav-add-transaction">
                Add Transaction
              </Link>
            </div>
          </nav>

          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/add-transaction" element={<AddTransaction />} />
            <Route path="/accounts" element={<AccountsPage />} />
          </Routes>
        </div>
      </BrowserRouter>
    </div>
  );
}

export default App;