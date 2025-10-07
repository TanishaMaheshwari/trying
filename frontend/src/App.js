import React, { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Link, NavLink, useNavigate, useParams, useSearchParams } from 'react-router-dom';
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
import { AlertCircle, Plus, IndianRupee, TrendingUp, TrendingDown, Wallet, Edit2, Trash2, MoreVertical, Filter, ArrowUpDown, Download, FileText, Image as ImageIcon, Eye } from 'lucide-react';
import '@/App.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Helper function for Indian currency formatting
const formatIndianCurrency = (amount) => {
  const formatted = Math.abs(amount).toLocaleString('en-IN');
  return `₹${formatted}`;
};

// Custom NavLink component with proper active styling
const CustomNavLink = ({ to, children, ...props }) => {
  return (
    <NavLink
      to={to}
      className={({ isActive }) =>
        `font-medium transition-colors ${
          isActive
            ? 'text-emerald-600 hover:text-emerald-700 font-semibold'
            : 'text-slate-600 hover:text-slate-700'
        }`
      }
      {...props}
    >
      {children}
    </NavLink>
  );
};

// Global state for books and settings
const GlobalState = {
  books: [
    { id: '1', name: 'NS Cashbook', isActive: true },
    { id: '2', name: 'BG', isActive: false }
  ],
  settings: {
    theme: 'light',
    language: 'english',
    drLabel: 'debit-credit'
  },
  activeBook: 'NS Cashbook',
  activeBookId: '1'
};

// BookSelector component
const BookSelector = () => {
  const [books, setBooks] = useState(GlobalState.books);
  const [activeBook, setActiveBook] = useState(localStorage.getItem('activeBook') || GlobalState.activeBook);
  const [showCreateBook, setShowCreateBook] = useState(false);
  const [newBookName, setNewBookName] = useState('');

  const switchBook = (bookName) => {
    const selectedBook = books.find(book => book.name === bookName);
    if (selectedBook) {
      setActiveBook(bookName);
      GlobalState.activeBook = bookName;
      GlobalState.activeBookId = selectedBook.id;
      
      // Update books to set the active one
      const updatedBooks = books.map(book => ({
        ...book,
        isActive: book.name === bookName
      }));
      setBooks(updatedBooks);
      GlobalState.books = updatedBooks;
      
      // Store in localStorage for persistence
      localStorage.setItem('activeBook', bookName);
      localStorage.setItem('activeBookId', selectedBook.id);
      
      window.location.reload(); // Reload to show new book data
    }
  };

  const createNewBook = () => {
    if (newBookName.trim()) {
      const newBook = {
        id: (books.length + 1).toString(),
        name: newBookName.trim(),
        isActive: false
      };
      const updatedBooks = [...books, newBook];
      setBooks(updatedBooks);
      GlobalState.books = updatedBooks;
      setNewBookName('');
      setShowCreateBook(false);
      alert('Book created successfully!');
    }
  };

  const handleSelectChange = (value) => {
    if (value === 'add-new') {
      setShowCreateBook(true);
    } else {
      switchBook(value);
    }
  };

  return (
    <>
      <div className="flex items-center gap-2">
        <Select value={activeBook} onValueChange={handleSelectChange}>
          <SelectTrigger className="w-32 sm:w-40 text-sm">
            <SelectValue placeholder="Select Book" />
          </SelectTrigger>
          <SelectContent>
            {books.map(book => (
              <SelectItem key={book.id} value={book.name}>
                {book.name}
              </SelectItem>
            ))}
            <SelectItem value="add-new">+ Add New Book</SelectItem>
          </SelectContent>
        </Select>
      </div>

      {/* Create Book Dialog */}
      <Dialog open={showCreateBook} onOpenChange={setShowCreateBook}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Create New Book</DialogTitle>
          </DialogHeader>
          <div className="space-y-4">
            <div>
              <Label htmlFor="new-book-name">Book Name</Label>
              <Input
                id="new-book-name"
                placeholder="Enter book name"
                value={newBookName}
                onChange={(e) => setNewBookName(e.target.value)}
              />
            </div>
            <div className="flex gap-2">
              <Button onClick={createNewBook} className="flex-1">
                Create Book
              </Button>
              <Button variant="outline" onClick={() => setShowCreateBook(false)}>
                Cancel
              </Button>
            </div>
          </div>
        </DialogContent>
      </Dialog>
    </>
  );
};

// Dashboard Component
const Dashboard = () => {
  const [summary, setSummary] = useState(null);
  const [recentTransactions, setRecentTransactions] = useState([]);
  const [editingTransaction, setEditingTransaction] = useState(null);
  const [showEditDialog, setShowEditDialog] = useState(false);
  const [accounts, setAccounts] = useState([]);
  const [editFormData, setEditFormData] = useState({
    narration: '',
    debit_account_id: '',
    debit_amount: '',
    credit_account_id: '',
    credit_amount: ''
  });
  const [deleteConfirmTransaction, setDeleteConfirmTransaction] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    fetchSummary();
    fetchRecentTransactions();
    fetchAccounts();
  }, []);

  const fetchSummary = async () => {
    try {
      const bookId = localStorage.getItem('activeBookId') || GlobalState.activeBookId || '1';
      const response = await axios.get(`${API}/summary?bookId=${bookId}`);
      setSummary(response.data);
    } catch (error) {
      console.error('Error fetching summary:', error);
    }
  };

  const fetchRecentTransactions = async () => {
    try {
      const bookId = localStorage.getItem('activeBookId') || GlobalState.activeBookId || '1';
      const response = await axios.get(`${API}/transactions?limit=5&bookId=${bookId}`);
      setRecentTransactions(response.data);
    } catch (error) {
      console.error('Error fetching transactions:', error);
    }
  };

  const fetchAccounts = async () => {
    try {
      const bookId = localStorage.getItem('activeBookId') || GlobalState.activeBookId || '1';
      console.log('Fetching accounts for bookId:', bookId);
      const response = await axios.get(`${API}/accounts?bookId=${bookId}`);
      setAccounts(response.data);
    } catch (error) {
      console.error('Error fetching accounts:', error);
    }
  };

  const handleEditTransaction = (transaction) => {
    const debitEntry = transaction.entries.find(e => e.debit_amount > 0);
    const creditEntry = transaction.entries.find(e => e.credit_amount > 0);
    
    setEditingTransaction(transaction);
    setEditFormData({
      narration: transaction.narration,
      debit_account_id: debitEntry?.account_id || '',
      debit_amount: debitEntry?.debit_amount || '',
      credit_account_id: creditEntry?.account_id || '',
      credit_amount: creditEntry?.credit_amount || ''
    });
    setShowEditDialog(true);
  };

  const handleUpdateTransaction = async () => {
    try {
      await axios.put(`${API}/transactions/${editingTransaction.id}`, {
        ...editFormData,
        debit_amount: parseFloat(editFormData.debit_amount),
        credit_amount: parseFloat(editFormData.credit_amount)
      });
      setShowEditDialog(false);
      setEditingTransaction(null);
      fetchRecentTransactions();
      fetchSummary();
    } catch (error) {
      console.error('Error updating transaction:', error);
      alert('Error updating transaction');
    }
  };

  const handleDeleteTransaction = async (transactionId) => {
    try {
      await axios.delete(`${API}/transactions/${transactionId}`);
      setDeleteConfirmTransaction(null);
      fetchRecentTransactions();
      fetchSummary();
    } catch (error) {
      console.error('Error deleting transaction:', error);
      alert('Error deleting transaction');
    }
  };

  const handleInputChange = (field, value) => {
    setEditFormData(prev => {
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

  if (!summary) {
    return <div className="flex justify-center items-center h-64">Loading...</div>;
  }

  return (
    <div className="space-y-4 sm:space-y-8">
      {/* Header - Mobile Optimized */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div className="hidden lg:block">
          <h1 className="text-2xl sm:text-3xl lg:text-4xl font-bold text-slate-900">
            {localStorage.getItem('activeBook') || GlobalState.activeBook}
          </h1>
        </div>
        <Button 
          onClick={() => navigate('/add-transaction')} 
          className="bg-emerald-600 hover:bg-emerald-700 w-full sm:w-auto"
          data-testid="add-transaction-btn"
        >
          <Plus className="w-4 h-4 mr-2" />
          Add Transaction
        </Button>
      </div>

      {/* Summary Cards - Mobile Optimized */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-6">
        <Card className="bg-gradient-to-br from-blue-50 to-blue-100 border-blue-200" data-testid="total-debit-card">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-blue-800">Total Debit</CardTitle>
            <TrendingUp className="h-4 w-4 text-blue-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-blue-900" data-testid="total-debit-amount">
              {formatIndianCurrency(summary.total_debit)}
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
              {formatIndianCurrency(summary.total_credit)}
            </div>
          </CardContent>
        </Card>

        <Card 
          className="bg-gradient-to-br from-emerald-50 to-emerald-100 border-emerald-200 cursor-pointer hover:shadow-md transition-shadow" 
          data-testid="cash-balance-card"
          onClick={() => navigate('/accounts?category=Cash')}
        >
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-emerald-800">Cash Balance</CardTitle>
            <Wallet className="h-4 w-4 text-emerald-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-emerald-900" data-testid="cash-balance-amount">
              {formatIndianCurrency(summary.cash_balance)}
            </div>
          </CardContent>
        </Card>

        <Card className="bg-gradient-to-br from-amber-50 to-amber-100 border-amber-200" data-testid="net-difference-card">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-amber-800">Net Difference</CardTitle>
            <IndianRupee className="h-4 w-4 text-amber-600" />
          </CardHeader>
          <CardContent>
            <div className={`text-2xl font-bold ${summary.net_difference >= 0 ? 'text-emerald-600' : 'text-red-600'}`} data-testid="net-difference-amount">
              {formatIndianCurrency(summary.net_difference)}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Recent Transactions */}
      <Card data-testid="recent-transactions-card">
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>Recent Transactions</CardTitle>
          <Button variant="outline" size="sm" onClick={() => navigate('/transactions')}>
            View All
          </Button>
        </CardHeader>
        <CardContent>
          {recentTransactions.length === 0 ? (
            <p className="text-slate-500">No transactions yet</p>
          ) : (
            <div className="space-y-4">
              {recentTransactions.map((transaction) => (
                <div key={transaction.id} className="flex justify-between items-center p-4 border rounded-lg hover:shadow-md transition-shadow" data-testid={`transaction-${transaction.id}`}>
                  <div className="flex-1">
                    {/* Show separate narrations if they exist, otherwise show general narration */}
                    {transaction.debit_narration || transaction.credit_narration ? (
                      <div className="space-y-1">
                        {transaction.debit_narration && (
                          <p className="font-medium">
                            <span className="text-xs text-gray-500">FROM:</span> {transaction.debit_narration}
                          </p>
                        )}
                        {transaction.credit_narration && (
                          <p className="font-medium">
                            <span className="text-xs text-gray-500">TO:</span> {transaction.credit_narration}
                          </p>
                        )}
                      </div>
                    ) : (
                      <p className="font-medium">{transaction.narration}</p>
                    )}
                    <p className="text-sm text-slate-500">
                      {new Date(transaction.date).toLocaleDateString('en-IN')}
                    </p>
                    <p className="text-sm text-slate-600">
                      {(() => {
                        const debitEntry = transaction.entries.find(e => e.debit_amount > 0);
                        const creditEntry = transaction.entries.find(e => e.credit_amount > 0);
                        return `${debitEntry?.account_name || 'Unknown'} → ${creditEntry?.account_name || 'Unknown'}`;
                      })()}
                    </p>
                  </div>
                  <div className="flex items-center gap-4">
                    <div className="text-right">
                      <p className="font-bold">{formatIndianCurrency(transaction.total_debit)}</p>
                    </div>
                    
                    <DropdownMenu>
                      <DropdownMenuTrigger asChild>
                        <Button variant="ghost" className="h-8 w-8 p-0">
                          <MoreVertical className="h-4 w-4" />
                        </Button>
                      </DropdownMenuTrigger>
                      <DropdownMenuContent align="end">
                        <DropdownMenuItem onClick={() => handleEditTransaction(transaction)}>
                          <Edit2 className="mr-2 h-4 w-4" />
                          Edit
                        </DropdownMenuItem>
                        <DropdownMenuItem 
                          onClick={() => setDeleteConfirmTransaction(transaction)}
                          className="text-red-600"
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

      {/* Edit Transaction Dialog */}
      <Dialog open={showEditDialog} onOpenChange={setShowEditDialog}>
        <DialogContent className="max-w-2xl">
          <DialogHeader>
            <DialogTitle>Edit Transaction</DialogTitle>
          </DialogHeader>
          <div className="space-y-6">
            <div>
              <Label htmlFor="edit-narration">Narration</Label>
              <Textarea
                id="edit-narration"
                value={editFormData.narration}
                onChange={(e) => handleInputChange('narration', e.target.value)}
              />
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* From Side */}
              <div className="space-y-4 p-4 border border-blue-200 rounded-lg bg-blue-50">
                <h3 className="font-semibold text-blue-800">From Account</h3>
                
                <div>
                  <Label>From Account</Label>
                  <Select value={editFormData.debit_account_id} onValueChange={(value) => handleInputChange('debit_account_id', value)}>
                    <SelectTrigger>
                      <SelectValue />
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
                  <Label>Amount</Label>
                  <Input
                    type="number"
                    step="0.01"
                    value={editFormData.debit_amount}
                    onChange={(e) => handleInputChange('debit_amount', e.target.value)}
                  />
                </div>
              </div>

              {/* To Side */}
              <div className="space-y-4 p-4 border border-green-200 rounded-lg bg-green-50">
                <h3 className="font-semibold text-green-800">To Account</h3>
                
                <div>
                  <Label>To Account</Label>
                  <Select value={editFormData.credit_account_id} onValueChange={(value) => handleInputChange('credit_account_id', value)}>
                    <SelectTrigger>
                      <SelectValue />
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
                  <Label>Amount</Label>
                  <Input
                    type="number"
                    step="0.01"
                    value={editFormData.credit_amount}
                    onChange={(e) => handleInputChange('credit_amount', e.target.value)}
                  />
                </div>
              </div>
            </div>

            <div className="flex gap-2">
              <Button onClick={handleUpdateTransaction} className="flex-1">
                Save Changes
              </Button>
              <Button variant="outline" onClick={() => setShowEditDialog(false)}>
                Cancel
              </Button>
            </div>
          </div>
        </DialogContent>
      </Dialog>

      {/* Delete Transaction Confirmation */}
      <AlertDialog open={!!deleteConfirmTransaction} onOpenChange={() => setDeleteConfirmTransaction(null)}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Delete Transaction</AlertDialogTitle>
            <AlertDialogDescription>
              Are you sure you want to delete this transaction? This will reverse its effects on account balances and cannot be undone.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Cancel</AlertDialogCancel>
            <AlertDialogAction 
              onClick={() => handleDeleteTransaction(deleteConfirmTransaction.id)}
              className="bg-red-600 hover:bg-red-700"
            >
              Delete Transaction
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
};

// Add Transaction Component
const AddTransaction = () => {
  const [accounts, setAccounts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [formData, setFormData] = useState({
    narration: '',
    debit_narration: '',
    credit_narration: '', 
    debit_account_id: '',
    debit_account_name: '',
    debit_amount: '',
    credit_account_id: '',
    credit_account_name: '',
    credit_amount: '',
    use_dual_narration: false,
    use_split_entry: false,
    split_entries: []
  });
  const [showAddAccount, setShowAddAccount] = useState(false);
  const [showAddCategory, setShowAddCategory] = useState(false);
  const [newAccount, setNewAccount] = useState({ 
    name: '', 
    category: '', 
    opening_balance: '',
    opening_balance_type: 'Dr'
  });
  const [newCategory, setNewCategory] = useState({ name: '' });
  const navigate = useNavigate();

  useEffect(() => {
    fetchAccounts();
    fetchCategories();
  }, []);

  const fetchAccounts = async () => {
    try {
      const bookId = localStorage.getItem('activeBookId') || GlobalState.activeBookId || '1';
      console.log('Fetching accounts for bookId:', bookId);
      const response = await axios.get(`${API}/accounts?bookId=${bookId}`);
      setAccounts(response.data);
    } catch (error) {
      console.error('Error fetching accounts:', error);
    }
  };

  const fetchCategories = async () => {
    try {
      const bookId = localStorage.getItem('activeBookId') || GlobalState.activeBookId || '1';
      const response = await axios.get(`${API}/categories?bookId=${bookId}`);
      setCategories(response.data);
    } catch (error) {
      console.error('Error fetching categories:', error);
    }
  };

  const handleInputChange = (field, value) => {
    setFormData(prev => {
      const updated = { ...prev, [field]: value };
      
      // Auto-sync amounts only in simple mode
      if (!prev.use_split_entry) {
        if (field === 'debit_amount') {
          updated.credit_amount = value;
        } else if (field === 'credit_amount') {
          updated.debit_amount = value;
        }
      }
      
      return updated;
    });
  };

  const addSplitEntry = (type) => {
    setFormData(prev => ({
      ...prev,
      split_entries: [...prev.split_entries, {
        type,
        account_id: '',
        amount: '',
        id: Date.now()
      }]
    }));
  };

  const updateSplitEntry = (index, field, value) => {
    setFormData(prev => ({
      ...prev,
      split_entries: prev.split_entries.map((entry, i) => 
        i === index ? { ...entry, [field]: value } : entry
      )
    }));
  };

  const removeSplitEntry = (index) => {
    setFormData(prev => ({
      ...prev,
      split_entries: prev.split_entries.filter((_, i) => i !== index)
    }));
  };

  const createCategory = async () => {
    try {
      const bookId = localStorage.getItem('activeBookId') || GlobalState.activeBookId || '1';
      await axios.post(`${API}/categories?bookId=${bookId}`, newCategory);
      setNewCategory({ name: '' });
      setShowAddCategory(false);
      fetchCategories();
    } catch (error) {
      console.error('Error creating category:', error);
    }
  };

  const createAccount = async () => {
    try {
      const bookId = localStorage.getItem('activeBookId') || GlobalState.activeBookId || '1';
      const accountData = {
        ...newAccount,
        opening_balance: parseFloat(newAccount.opening_balance) || 0
      };
      await axios.post(`${API}/accounts?bookId=${bookId}`, accountData);
      setNewAccount({ name: '', category: '', opening_balance: '', opening_balance_type: 'Dr' });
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
      const bookId = localStorage.getItem('activeBookId') || GlobalState.activeBookId || '1';
      const transactionData = {
        narration: formData.narration,
        debit_narration: formData.debit_narration || formData.narration,
        credit_narration: formData.credit_narration || formData.narration,
        debit_account_id: formData.debit_account_id,
        debit_amount: parseFloat(formData.debit_amount),
        credit_account_id: formData.credit_account_id,
        credit_amount: parseFloat(formData.credit_amount)
      };
      
      await axios.post(`${API}/transactions?bookId=${bookId}`, transactionData);
      
      // Reset form for new entry instead of navigating away
      setFormData({
        narration: '',
        debit_narration: '',
        credit_narration: '',
        debit_account_id: '',
        debit_account_name: '',
        debit_amount: '',
        credit_account_id: '',
        credit_account_name: '',
        credit_amount: '',
        use_dual_narration: false,
        use_split_entry: false,
        split_entries: []
      });
      
      alert('Transaction saved successfully! You can add another transaction.');
    } catch (error) {
      console.error('Error creating transaction:', error);
      alert('Error creating transaction');
    }
  };

  return (
    <div className="max-w-2xl mx-auto space-y-4 sm:space-y-8 px-2 sm:px-0">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <h1 className="text-2xl sm:text-3xl lg:text-4xl font-bold text-slate-900">Add Transaction</h1>
        <Button variant="outline" onClick={() => navigate('/')} data-testid="back-to-dashboard-btn" className="w-full sm:w-auto">
          ← Back to Dashboard
        </Button>
      </div>

      <Card data-testid="transaction-form-card">
        <CardHeader>
          <CardTitle>New Transaction Entry</CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={submitTransaction} className="space-y-6">
            <div className="space-y-4">
              <div className="flex items-center gap-2">
                <input
                  type="checkbox"
                  id="dual-narration"
                  checked={formData.use_dual_narration}
                  onChange={(e) => {
                    const useDual = e.target.checked;
                    setFormData(prev => ({
                      ...prev,
                      use_dual_narration: useDual,
                      debit_narration: useDual ? prev.narration : '',
                      credit_narration: useDual ? prev.narration : ''
                    }));
                  }}
                />
                <Label htmlFor="dual-narration">Use separate narration for from and to accounts</Label>
              </div>
              
              {!formData.use_dual_narration ? (
                <div>
                  <Label htmlFor="narration">Narration</Label>
                  <Textarea
                    id="narration"
                    placeholder="Description of transaction..."
                    value={formData.narration}
                    onChange={(e) => {
                      const value = e.target.value;
                      setFormData(prev => ({
                        ...prev,
                        narration: value,
                        debit_narration: value,
                        credit_narration: value
                      }));
                    }}
                    data-testid="narration-input"
                  />
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <Label htmlFor="debit-narration">From Account Narration</Label>
                    <Textarea
                      id="debit-narration"
                      placeholder="Narration for from account..."
                      value={formData.debit_narration}
                      onChange={(e) => setFormData(prev => ({ ...prev, debit_narration: e.target.value }))}
                      data-testid="debit-narration-input"
                    />
                  </div>
                  <div>
                    <Label htmlFor="credit-narration">To Account Narration</Label>
                    <Textarea
                      id="credit-narration"
                      placeholder="Narration for to account..."
                      value={formData.credit_narration}
                      onChange={(e) => setFormData(prev => ({ ...prev, credit_narration: e.target.value }))}
                      data-testid="credit-narration-input"
                    />
                  </div>
                </div>
              )}
            </div>

            {!formData.use_split_entry ? (
              // Simple Entry Mode
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* From Side */}
                <div className="space-y-4 p-4 border border-blue-200 rounded-lg bg-blue-50">
                  <h3 className="font-semibold text-blue-800">From Account</h3>
                  
                  <div>
                    <Label htmlFor="debit-account">From Account</Label>
                    <div className="relative">
                      <Input
                        id="debit-account-input"
                        placeholder="Type account name..."
                        value={formData.debit_account_name || ''}
                        onChange={(e) => {
                          const inputValue = e.target.value;
                          setFormData(prev => ({ ...prev, debit_account_name: inputValue }));
                          
                          // Auto-select if exact match
                          const exactMatch = accounts.find(acc => 
                            acc.name.toLowerCase() === inputValue.toLowerCase()
                          );
                          if (exactMatch) {
                            handleInputChange('debit_account_id', exactMatch.id);
                          } else {
                            handleInputChange('debit_account_id', '');
                          }
                        }}
                        list="debit-accounts"
                      />
                      <datalist id="debit-accounts">
                        {accounts.map((account) => (
                          <option key={account.id} value={account.name}>
                            {account.name} ({account.category})
                          </option>
                        ))}
                      </datalist>
                    </div>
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

                {/* To Side */}
                <div className="space-y-4 p-4 border border-green-200 rounded-lg bg-green-50">
                  <h3 className="font-semibold text-green-800">To Account</h3>
                  
                  <div>
                    <Label htmlFor="credit-account">To Account</Label>
                    <div className="relative">
                      <Input
                        id="credit-account-input"
                        placeholder="Type account name..."
                        value={formData.credit_account_name || ''}
                        onChange={(e) => {
                          const inputValue = e.target.value;
                          setFormData(prev => ({ ...prev, credit_account_name: inputValue }));
                          
                          // Auto-select if exact match
                          const exactMatch = accounts.find(acc => 
                            acc.name.toLowerCase() === inputValue.toLowerCase()
                          );
                          if (exactMatch) {
                            handleInputChange('credit_account_id', exactMatch.id);
                          } else {
                            handleInputChange('credit_account_id', '');
                          }
                        }}
                        list="credit-accounts"
                      />
                      <datalist id="credit-accounts">
                        {accounts.map((account) => (
                          <option key={account.id} value={account.name}>
                            {account.name} ({account.category})
                          </option>
                        ))}
                      </datalist>
                    </div>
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
            ) : (
              // Split Entry Mode
              <div className="space-y-6">
                <Card className="p-4 border-blue-200 bg-blue-50">
                  <h3 className="font-semibold text-blue-800 mb-4">From Accounts</h3>
                  {formData.split_entries.filter(entry => entry.type === 'debit').map((entry, index) => (
                    <div key={index} className="grid grid-cols-3 gap-2 mb-2">
                      <Select value={entry.account_id} onValueChange={(value) => updateSplitEntry(index, 'account_id', value)}>
                        <SelectTrigger>
                          <SelectValue placeholder="Select account" />
                        </SelectTrigger>
                        <SelectContent>
                          {accounts.map((account) => (
                            <SelectItem key={account.id} value={account.id}>
                              {account.name}
                            </SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                      <Input
                        type="number"
                        step="0.01"
                        placeholder="Amount"
                        value={entry.amount}
                        onChange={(e) => updateSplitEntry(index, 'amount', e.target.value)}
                      />
                      <Button variant="outline" size="sm" onClick={() => removeSplitEntry(index)}>Remove</Button>
                    </div>
                  ))}
                  <Button variant="outline" size="sm" onClick={() => addSplitEntry('debit')}>
                    <Plus className="w-4 h-4 mr-2" />
                    Add From Entry
                  </Button>
                </Card>

                <Card className="p-4 border-green-200 bg-green-50">
                  <h3 className="font-semibold text-green-800 mb-4">To Accounts</h3>
                  {formData.split_entries.filter(entry => entry.type === 'credit').map((entry, index) => (
                    <div key={index} className="grid grid-cols-3 gap-2 mb-2">
                      <Select value={entry.account_id} onValueChange={(value) => updateSplitEntry(index, 'account_id', value)}>
                        <SelectTrigger>
                          <SelectValue placeholder="Select account" />
                        </SelectTrigger>
                        <SelectContent>
                          {accounts.map((account) => (
                            <SelectItem key={account.id} value={account.id}>
                              {account.name}
                            </SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                      <Input
                        type="number"
                        step="0.01"
                        placeholder="Amount"
                        value={entry.amount}
                        onChange={(e) => updateSplitEntry(index, 'amount', e.target.value)}
                      />
                      <Button variant="outline" size="sm" onClick={() => removeSplitEntry(index)}>Remove</Button>
                    </div>
                  ))}
                  <Button variant="outline" size="sm" onClick={() => addSplitEntry('credit')}>
                    <Plus className="w-4 h-4 mr-2" />
                    Add To Entry
                  </Button>
                </Card>
              </div>
            )}

            <div className="flex items-center gap-2 mb-4">
              <input
                type="checkbox"
                id="split-entry"
                checked={formData.use_split_entry}
                onChange={(e) => {
                  const useSplit = e.target.checked;
                  setFormData(prev => ({
                    ...prev,
                    use_split_entry: useSplit,
                    split_entries: useSplit ? [
                      { type: 'debit', account_id: '', amount: '', id: Date.now() },
                      { type: 'credit', account_id: '', amount: '', id: Date.now() + 1 }
                    ] : []
                  }));
                }}
              />
              <Label htmlFor="split-entry">Enable Split Entry</Label>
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
                      <div className="flex gap-2">
                        <Select 
                          value={newAccount.category} 
                          onValueChange={(value) => setNewAccount(prev => ({ ...prev, category: value }))} 
                          data-testid="new-account-category-select"
                        >
                          <SelectTrigger className="flex-1">
                            <SelectValue placeholder="Select category" />
                          </SelectTrigger>
                          <SelectContent>
                            {categories.map((category) => (
                              <SelectItem key={category.id} value={category.name}>
                                {category.name}
                              </SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                        <Button 
                          type="button" 
                          variant="outline" 
                          size="sm" 
                          onClick={() => setShowAddCategory(true)}
                        >
                          <Plus className="w-4 h-4" />
                        </Button>
                      </div>
                    </div>
                    <div className="grid grid-cols-3 gap-2">
                      <div className="col-span-2">
                        <Label htmlFor="opening-balance">Opening Balance</Label>
                        <Input
                          id="opening-balance"
                          type="number"
                          step="0.01"
                          placeholder="0.00"
                          value={newAccount.opening_balance}
                          onChange={(e) => setNewAccount(prev => ({ ...prev, opening_balance: e.target.value }))}
                          data-testid="opening-balance-input"
                        />
                      </div>
                      <div>
                        <Label htmlFor="balance-type">Type</Label>
                        <Select 
                          value={newAccount.opening_balance_type} 
                          onValueChange={(value) => setNewAccount(prev => ({ ...prev, opening_balance_type: value }))}
                        >
                          <SelectTrigger>
                            <SelectValue />
                          </SelectTrigger>
                          <SelectContent>
                            <SelectItem value="Dr">Dr</SelectItem>
                            <SelectItem value="Cr">Cr</SelectItem>
                          </SelectContent>
                        </Select>
                      </div>
                    </div>
                    <Button onClick={createAccount} className="w-full" data-testid="create-account-btn">
                      Create Account
                    </Button>
                  </div>
                </DialogContent>
              </Dialog>
              
              <Dialog open={showAddCategory} onOpenChange={setShowAddCategory}>
                <DialogContent>
                  <DialogHeader>
                    <DialogTitle>Add New Category</DialogTitle>
                  </DialogHeader>
                  <div className="space-y-4">
                    <div>
                      <Label htmlFor="category-name">Category Name</Label>
                      <Input
                        id="category-name"
                        placeholder="Enter category name"
                        value={newCategory.name}
                        onChange={(e) => setNewCategory(prev => ({ ...prev, name: e.target.value }))}
                      />
                    </div>
                    <Button onClick={createCategory} className="w-full">
                      Create Category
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
  const [categories, setCategories] = useState([]);
  const [filteredAccounts, setFilteredAccounts] = useState([]);
  const [sortBy, setSortBy] = useState('name');
  const [filterBy, setFilterBy] = useState('all');
  const [searchTerm, setSearchTerm] = useState('');
  const [editingAccount, setEditingAccount] = useState(null);
  const [showEditDialog, setShowEditDialog] = useState(false);
  const [showAddAccount, setShowAddAccount] = useState(false);
  const [editFormData, setEditFormData] = useState({ 
    name: '', 
    category: '',
    opening_balance: '',
    opening_balance_type: 'Dr'
  });
  const [newAccount, setNewAccount] = useState({ 
    name: '', 
    category: '', 
    opening_balance: '',
    opening_balance_type: 'Dr'
  });
  const [deleteConfirmAccount, setDeleteConfirmAccount] = useState(null);
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();

  useEffect(() => {
    fetchAccounts();
    fetchCategories();
    
    // Handle URL parameters
    const categoryParam = searchParams.get('category');
    if (categoryParam) {
      setFilterBy(categoryParam);
    }
  }, [searchParams]);

  useEffect(() => {
    handleFilterAndSort();
  }, [accounts, sortBy, filterBy, searchTerm]);

  const fetchAccounts = async () => {
    try {
      const bookId = localStorage.getItem('activeBookId') || GlobalState.activeBookId || '1';
      console.log('Fetching accounts for bookId:', bookId);
      const response = await axios.get(`${API}/accounts?bookId=${bookId}`);
      setAccounts(response.data);
    } catch (error) {
      console.error('Error fetching accounts:', error);
    }
  };

  const fetchCategories = async () => {
    try {
      const bookId = localStorage.getItem('activeBookId') || GlobalState.activeBookId || '1';
      const response = await axios.get(`${API}/categories?bookId=${bookId}`);
      setCategories(response.data);
    } catch (error) {
      console.error('Error fetching categories:', error);
    }
  };

  const handleFilterAndSort = () => {
    let filtered = [...accounts];
    
    // Apply search filter
    if (searchTerm.trim()) {
      filtered = filtered.filter(account => 
        account.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        account.category.toLowerCase().includes(searchTerm.toLowerCase())
      );
    }
    
    // Apply category/balance filter
    if (filterBy !== 'all') {
      if (filterBy === 'debit') {
        filtered = filtered.filter(account => account.current_balance > 0);
      } else if (filterBy === 'credit') {
        filtered = filtered.filter(account => account.current_balance < 0);
      } else {
        filtered = filtered.filter(account => account.category === filterBy);
      }
    }
    
    // Apply sort
    filtered.sort((a, b) => {
      switch (sortBy) {
        case 'name':
          return a.name.localeCompare(b.name);
        case 'balance':
          return Math.abs(b.current_balance) - Math.abs(a.current_balance);
        case 'recent':
          return new Date(b.created_at) - new Date(a.created_at);
        case 'category':
          return a.category.localeCompare(b.category);
        default:
          return 0;
      }
    });
    
    setFilteredAccounts(filtered);
  };

  const getCategoryColor = (category) => {
    const colors = {
      Capital: 'bg-purple-100 text-purple-800',
      Party: 'bg-blue-100 text-blue-800',
      Cash: 'bg-green-100 text-green-800',
      Other: 'bg-gray-100 text-gray-800'
    };
    return colors[category] || 'bg-orange-100 text-orange-800';
  };

  const handleEditAccount = (account) => {
    setEditingAccount(account);
    setEditFormData({ 
      name: account.name, 
      category: account.category,
      opening_balance: account.opening_balance || '',
      opening_balance_type: account.opening_balance_type || 'Dr'
    });
    setShowEditDialog(true);
  };

  const handleUpdateAccount = async () => {
    try {
      const updateData = {
        ...editFormData,
        opening_balance: parseFloat(editFormData.opening_balance) || 0
      };
      await axios.put(`${API}/accounts/${editingAccount.id}`, updateData);
      setShowEditDialog(false);
      setEditingAccount(null);
      setEditFormData({ name: '', category: '', opening_balance: '', opening_balance_type: 'Dr' });
      fetchAccounts();
    } catch (error) {
      console.error('Error updating account:', error);
      alert('Error updating account');
    }
  };

  const createAccount = async () => {
    try {
      const bookId = localStorage.getItem('activeBookId') || GlobalState.activeBookId || '1';
      const accountData = {
        ...newAccount,
        opening_balance: parseFloat(newAccount.opening_balance) || 0
      };
      await axios.post(`${API}/accounts?bookId=${bookId}`, accountData);
      setNewAccount({ name: '', category: '', opening_balance: '', opening_balance_type: 'Dr' });
      setShowAddAccount(false);
      fetchAccounts();
    } catch (error) {
      console.error('Error creating account:', error);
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

  const handleAccountClick = (accountId) => {
    navigate(`/ledger/${accountId}`);
  };

  return (
    <div className="space-y-4 sm:space-y-8">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <h1 className="text-2xl sm:text-3xl lg:text-4xl font-bold text-slate-900">Accounts</h1>
        <div className="flex flex-col sm:flex-row gap-2 w-full sm:w-auto">
          <Button variant="outline" onClick={() => setShowAddAccount(true)} data-testid="add-account-top-btn" className="w-full sm:w-auto">
            <Plus className="w-4 h-4 mr-2" />
            Add Account
          </Button>
          <Button variant="outline" onClick={() => navigate('/')} data-testid="back-to-dashboard-from-accounts-btn" className="w-full sm:w-auto">
            ← Back to Dashboard
          </Button>
        </div>
      </div>

      {/* Search, Filters and Sort */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex flex-wrap gap-4">
            <div className="flex-1 min-w-64">
              <Input
                placeholder="Search accounts by name or category..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="w-full"
              />
            </div>
            
            <div className="flex items-center gap-2">
              <Filter className="w-4 h-4" />
              <Label>Filter:</Label>
              <Select value={filterBy} onValueChange={setFilterBy}>
                <SelectTrigger className="w-40">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All Accounts</SelectItem>
                  <SelectItem value="debit">Debit Balance</SelectItem>
                  <SelectItem value="credit">Credit Balance</SelectItem>
                  {categories.map(cat => (
                    <SelectItem key={cat.id} value={cat.name}>{cat.name}</SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            
            <div className="flex items-center gap-2">
              <ArrowUpDown className="w-4 h-4" />
              <Label>Sort by:</Label>
              <Select value={sortBy} onValueChange={setSortBy}>
                <SelectTrigger className="w-40">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="name">Name</SelectItem>
                  <SelectItem value="balance">Balance</SelectItem>
                  <SelectItem value="recent">Recent</SelectItem>
                  <SelectItem value="category">Category</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>
        </CardContent>
      </Card>

      <Card data-testid="accounts-list-card">
        <CardHeader>
          <div className="flex justify-between items-center">
            <CardTitle>All Accounts ({filteredAccounts.length} of {accounts.length})</CardTitle>
            <div className="flex gap-4 text-sm">
              <div className="text-right">
                <span className="font-semibold text-green-600">Total Dr: </span>
                <span className="font-bold text-green-600">
                  {formatIndianCurrency(filteredAccounts.reduce((sum, acc) => acc.current_balance > 0 ? sum + acc.current_balance : sum, 0))}
                </span>
              </div>
              <div className="text-right">
                <span className="font-semibold text-red-600">Total Cr: </span>
                <span className="font-bold text-red-600">
                  {formatIndianCurrency(Math.abs(filteredAccounts.reduce((sum, acc) => acc.current_balance < 0 ? sum + acc.current_balance : sum, 0)))}
                </span>
              </div>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          {filteredAccounts.length === 0 ? (
            <p className="text-slate-500">No accounts found</p>
          ) : (
            <div className="space-y-2">
              {filteredAccounts.map((account) => (
                <div 
                  key={account.id} 
                  className="flex justify-between items-center p-3 border rounded-lg hover:shadow-md transition-shadow cursor-pointer" 
                  data-testid={`account-${account.id}`}
                  onClick={() => handleAccountClick(account.id)}
                >
                  <div>
                    <h3 className="font-semibold">{account.name}</h3>
                    <Badge className={getCategoryColor(account.category)}>
                      {account.category}
                    </Badge>
                  </div>
                  <div className="flex items-center gap-6">
                    {/* Debit Amount - Left */}
                    <div className="text-left min-w-[120px]">
                      {account.current_balance >= 0 ? (
                        <>
                          <p className="font-bold text-lg text-green-600" data-testid={`account-debit-${account.id}`}>
                            {formatIndianCurrency(account.current_balance)}
                          </p>
                          <p className="text-xs text-green-500">Dr Balance</p>
                        </>
                      ) : (
                        <>
                          <p className="font-bold text-lg text-gray-400">-</p>
                          <p className="text-xs text-gray-400">Dr Balance</p>
                        </>
                      )}
                    </div>
                    
                    {/* Credit Amount - Right */}
                    <div className="text-right min-w-[120px]">
                      {account.current_balance < 0 ? (
                        <>
                          <p className="font-bold text-lg text-red-600" data-testid={`account-credit-${account.id}`}>
                            {formatIndianCurrency(Math.abs(account.current_balance))}
                          </p>
                          <p className="text-xs text-red-500">Cr Balance</p>
                        </>
                      ) : (
                        <>
                          <p className="font-bold text-lg text-gray-400">-</p>
                          <p className="text-xs text-gray-400">Cr Balance</p>
                        </>
                      )}
                    </div>
                    
                    {/* Actions Dropdown */}
                    <DropdownMenu>
                      <DropdownMenuTrigger asChild onClick={(e) => e.stopPropagation()}>
                        <Button variant="ghost" className="h-8 w-8 p-0" data-testid={`account-actions-${account.id}`}>
                          <MoreVertical className="h-4 w-4" />
                        </Button>
                      </DropdownMenuTrigger>
                      <DropdownMenuContent align="end">
                        <DropdownMenuItem onClick={(e) => {
                          e.stopPropagation();
                          handleAccountClick(account.id);
                        }} data-testid={`view-ledger-${account.id}`}>
                          <Eye className="mr-2 h-4 w-4" />
                          View Ledger
                        </DropdownMenuItem>
                        <DropdownMenuItem onClick={(e) => {
                          e.stopPropagation();
                          handleEditAccount(account);
                        }} data-testid={`edit-account-${account.id}`}>
                          <Edit2 className="mr-2 h-4 w-4" />
                          Edit
                        </DropdownMenuItem>
                        <DropdownMenuItem 
                          onClick={(e) => {
                            e.stopPropagation();
                            setDeleteConfirmAccount(account);
                          }} 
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

      {/* Add Account Dialog */}
      <Dialog open={showAddAccount} onOpenChange={setShowAddAccount}>
        <DialogContent data-testid="add-account-top-dialog">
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
              />
            </div>
            <div>
              <Label htmlFor="account-category">Category</Label>
              <Select 
                value={newAccount.category} 
                onValueChange={(value) => setNewAccount(prev => ({ ...prev, category: value }))}
              >
                <SelectTrigger>
                  <SelectValue placeholder="Select category" />
                </SelectTrigger>
                <SelectContent>
                  {categories.map((category) => (
                    <SelectItem key={category.id} value={category.name}>
                      {category.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <div className="grid grid-cols-3 gap-2">
              <div className="col-span-2">
                <Label htmlFor="opening-balance">Opening Balance</Label>
                <Input
                  id="opening-balance"
                  type="number"
                  step="0.01"
                  placeholder="0.00"
                  value={newAccount.opening_balance}
                  onChange={(e) => setNewAccount(prev => ({ ...prev, opening_balance: e.target.value }))}
                />
              </div>
              <div>
                <Label htmlFor="balance-type">Type</Label>
                <Select 
                  value={newAccount.opening_balance_type} 
                  onValueChange={(value) => setNewAccount(prev => ({ ...prev, opening_balance_type: value }))}
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="Dr">Dr</SelectItem>
                    <SelectItem value="Cr">Cr</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>
            <Button onClick={createAccount} className="w-full">
              Create Account
            </Button>
          </div>
        </DialogContent>
      </Dialog>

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
                  {categories.map((category) => (
                    <SelectItem key={category.id} value={category.name}>
                      {category.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            <div className="grid grid-cols-3 gap-2">
              <div className="col-span-2">
                <Label htmlFor="edit-opening-balance">Opening Balance</Label>
                <Input
                  id="edit-opening-balance"
                  type="number"
                  step="0.01"
                  placeholder="0.00"
                  value={editFormData.opening_balance || ''}
                  onChange={(e) => setEditFormData(prev => ({ ...prev, opening_balance: e.target.value }))}
                  data-testid="edit-opening-balance-input"
                />
              </div>
              <div>
                <Label htmlFor="edit-balance-type">Type</Label>
                <Select 
                  value={editFormData.opening_balance_type || 'Dr'} 
                  onValueChange={(value) => setEditFormData(prev => ({ ...prev, opening_balance_type: value }))}
                >
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="Dr">Dr</SelectItem>
                    <SelectItem value="Cr">Cr</SelectItem>
                  </SelectContent>
                </Select>
              </div>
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

// Account Ledger Component
const AccountLedger = () => {
  const { accountId } = useParams();
  const [ledgerData, setLedgerData] = useState(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    fetchLedgerData();
  }, [accountId]);

  const fetchLedgerData = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API}/accounts/${accountId}/ledger`);
      setLedgerData(response.data);
    } catch (error) {
      console.error('Error fetching ledger:', error);
    } finally {
      setLoading(false);
    }
  };

  const exportToPDF = () => {
    // Create print-friendly version without "From/To Account" column
    const printWindow = window.open('', '_blank');
    const printDocument = `
      <html>
        <head>
          <title>${ledgerData.account.name} - Ledger</title>
          <style>
            body { font-family: Arial, sans-serif; margin: 20px; }
            h1 { color: #333; margin-bottom: 20px; }
            table { width: 100%; border-collapse: collapse; margin-top: 20px; }
            th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
            th { background-color: #f5f5f5; font-weight: bold; }
            .text-right { text-align: right; }
            .closing-balance { font-size: 18px; font-weight: bold; margin-top: 20px; }
          </style>
        </head>
        <body>
          <h1>${ledgerData.account.name} Ledger</h1>
          <table>
            <thead>
              <tr>
                <th>Date</th>
                <th>Narration</th>
                <th>Debit</th>
                <th>Credit</th>
                <th>Balance</th>
              </tr>
            </thead>
            <tbody>
              ${ledgerData.ledger_entries.map(entry => `
                <tr>
                  <td>${new Date(entry.date).toLocaleDateString('en-IN')}</td>
                  <td>${entry.narration}</td>
                  <td class="text-right">${entry.debit_amount > 0 ? formatIndianCurrency(entry.debit_amount) : '-'}</td>
                  <td class="text-right">${entry.credit_amount > 0 ? formatIndianCurrency(entry.credit_amount) : '-'}</td>
                  <td class="text-right">${formatIndianCurrency(entry.balance)}</td>
                </tr>
              `).join('')}
            </tbody>
          </table>
          <div class="closing-balance">
            Closing Balance: ${formatIndianCurrency(ledgerData.closing_balance)}
          </div>
        </body>
      </html>
    `;
    printWindow.document.write(printDocument);
    printWindow.document.close();
    printWindow.print();
  };

  const exportToImage = () => {
    try {
      // Create SVG for better image export
      const svgContent = `
        <svg width="800" height="${100 + (ledgerData.ledger_entries.length * 30) + 100}" xmlns="http://www.w3.org/2000/svg">
          <rect width="800" height="${100 + (ledgerData.ledger_entries.length * 30) + 100}" fill="white"/>
          
          <!-- Title -->
          <text x="20" y="30" font-family="Arial, sans-serif" font-size="20" font-weight="bold" fill="black">
            ${ledgerData.account.name} Ledger
          </text>
          
          <!-- Table Header -->
          <rect x="20" y="60" width="760" height="25" fill="#f5f5f5" stroke="#ddd"/>
          <text x="30" y="77" font-family="Arial, sans-serif" font-size="12" font-weight="bold" fill="black">Date</text>
          <text x="150" y="77" font-family="Arial, sans-serif" font-size="12" font-weight="bold" fill="black">Narration</text>
          <text x="400" y="77" font-family="Arial, sans-serif" font-size="12" font-weight="bold" fill="black">Debit</text>
          <text x="500" y="77" font-family="Arial, sans-serif" font-size="12" font-weight="bold" fill="black">Credit</text>
          <text x="600" y="77" font-family="Arial, sans-serif" font-size="12" font-weight="bold" fill="black">Balance</text>
          
          ${ledgerData.ledger_entries.map((entry, index) => `
            <!-- Row ${index} -->
            <rect x="20" y="${85 + (index * 25)}" width="760" height="25" fill="white" stroke="#ddd"/>
            <text x="30" y="${102 + (index * 25)}" font-family="Arial, sans-serif" font-size="11" fill="black">
              ${new Date(entry.date).toLocaleDateString('en-IN')}
            </text>
            <text x="150" y="${102 + (index * 25)}" font-family="Arial, sans-serif" font-size="11" fill="black">
              ${entry.narration.length > 25 ? entry.narration.substring(0, 25) + '...' : entry.narration}
            </text>
            <text x="400" y="${102 + (index * 25)}" font-family="Arial, sans-serif" font-size="11" text-anchor="end" fill="black">
              ${entry.debit_amount > 0 ? formatIndianCurrency(entry.debit_amount) : '-'}
            </text>
            <text x="500" y="${102 + (index * 25)}" font-family="Arial, sans-serif" font-size="11" text-anchor="end" fill="black">
              ${entry.credit_amount > 0 ? formatIndianCurrency(entry.credit_amount) : '-'}
            </text>
            <text x="680" y="${102 + (index * 25)}" font-family="Arial, sans-serif" font-size="11" text-anchor="end" fill="black">
              ${formatIndianCurrency(entry.balance)}
            </text>
          `).join('')}
          
          <!-- Closing Balance -->
          <text x="20" y="${120 + (ledgerData.ledger_entries.length * 25)}" font-family="Arial, sans-serif" font-size="16" font-weight="bold" fill="black">
            Closing Balance: ${formatIndianCurrency(ledgerData.closing_balance)}
          </text>
        </svg>
      `;

      // Convert SVG to image and download
      const svgBlob = new Blob([svgContent], { type: 'image/svg+xml;charset=utf-8' });
      const svgUrl = URL.createObjectURL(svgBlob);
      
      const img = new Image();
      img.onload = () => {
        const canvas = document.createElement('canvas');
        const ctx = canvas.getContext('2d');
        canvas.width = 800;
        canvas.height = 100 + (ledgerData.ledger_entries.length * 30) + 100;
        
        ctx.fillStyle = 'white';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        
        ctx.drawImage(img, 0, 0);
        
        canvas.toBlob(blob => {
          const url = URL.createObjectURL(blob);
          const a = document.createElement('a');
          a.href = url;
          a.download = `${ledgerData.account.name}_ledger.png`;
          document.body.appendChild(a);
          a.click();
          document.body.removeChild(a);
          URL.revokeObjectURL(url);
          URL.revokeObjectURL(svgUrl);
        }, 'image/png');
      };
      
      img.src = svgUrl;
    } catch (error) {
      console.error('Error exporting image:', error);
      alert('Error exporting image. Please try again.');
    }
  };

  if (loading) {
    return <div className="flex justify-center items-center h-64">Loading ledger...</div>;
  }

  if (!ledgerData) {
    return <div className="flex justify-center items-center h-64">Account not found</div>;
  }

  return (
    <div className="space-y-8">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold text-slate-900">{ledgerData.account.name}</h1>
          <p className="text-slate-600 mt-1">{ledgerData.account.category} Account</p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" onClick={exportToPDF}>
            <FileText className="w-4 h-4 mr-2" />
            Export PDF
          </Button>
          <Button variant="outline" onClick={exportToImage}>
            <ImageIcon className="w-4 h-4 mr-2" />
            Export Image
          </Button>
          <Button variant="outline" onClick={() => navigate('/accounts')}>
            ← Back to Accounts
          </Button>
        </div>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="flex justify-between items-center">
            Ledger Entries
            <Badge variant="outline" className="text-lg font-bold">
              Closing Balance: {formatIndianCurrency(ledgerData.closing_balance)}
            </Badge>
          </CardTitle>
        </CardHeader>
        <CardContent>
          {/* Desktop Table View */}
          <div className="hidden md:block overflow-x-auto">
            <table className="w-full border-collapse ledger-table">
              <thead>
                <tr className="border-b-2">
                  <th className="text-left p-2 font-semibold">Date</th>
                  <th className="text-left p-2 font-semibold">From/To Account</th>
                  <th className="text-left p-2 font-semibold">Narration</th>
                  <th className="text-right p-2 font-semibold">Debit</th>
                  <th className="text-right p-2 font-semibold">Credit</th>
                  <th className="text-right p-2 font-semibold">Balance</th>
                </tr>
              </thead>
              <tbody>
                {ledgerData.ledger_entries.map((entry, index) => (
                  <tr key={index} className="border-b hover:bg-slate-50">
                    <td className="p-2">
                      {new Date(entry.date).toLocaleDateString('en-IN')}
                    </td>
                    <td className="p-2">{entry.other_account}</td>
                    <td className="p-2">{entry.narration}</td>
                    <td className="p-2 text-right">
                      {entry.debit_amount > 0 ? formatIndianCurrency(entry.debit_amount) : '-'}
                    </td>
                    <td className="p-2 text-right">
                      {entry.credit_amount > 0 ? formatIndianCurrency(entry.credit_amount) : '-'}
                    </td>
                    <td className={`p-2 text-right font-semibold ${entry.balance >= 0 ? 'text-emerald-600' : 'text-red-600'}`}>
                      {formatIndianCurrency(entry.balance)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Mobile Card View */}
          <div className="md:hidden space-y-3">
            {ledgerData.ledger_entries.map((entry, index) => (
              <Card key={index} className="p-4 border-l-4 border-l-emerald-500">
                <div className="flex justify-between items-start mb-2">
                  <div className="text-sm font-medium text-slate-600">
                    {new Date(entry.date).toLocaleDateString('en-IN')}
                  </div>
                  <div className={`text-sm font-bold ${entry.balance >= 0 ? 'text-emerald-600' : 'text-red-600'}`}>
                    Balance: {formatIndianCurrency(entry.balance)}
                  </div>
                </div>
                
                <div className="space-y-2">
                  <div className="text-sm">
                    <span className="font-medium text-slate-700">From/To:</span> {entry.other_account}
                  </div>
                  <div className="text-sm">
                    <span className="font-medium text-slate-700">Narration:</span> {entry.narration}
                  </div>
                  
                  <div className="flex justify-between pt-2 border-t">
                    <div className="flex flex-col">
                      <span className="text-xs text-slate-500 uppercase tracking-wide">Debit</span>
                      <span className={`text-sm font-semibold ${entry.debit_amount > 0 ? 'text-emerald-600' : 'text-slate-400'}`}>
                        {entry.debit_amount > 0 ? formatIndianCurrency(entry.debit_amount) : '-'}
                      </span>
                    </div>
                    <div className="flex flex-col text-right">
                      <span className="text-xs text-slate-500 uppercase tracking-wide">Credit</span>
                      <span className={`text-sm font-semibold ${entry.credit_amount > 0 ? 'text-red-600' : 'text-slate-400'}`}>
                        {entry.credit_amount > 0 ? formatIndianCurrency(entry.credit_amount) : '-'}
                      </span>
                    </div>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

// Categories Management Component
const CategoriesPage = () => {
  const [categories, setCategories] = useState([]);
  const [accounts, setAccounts] = useState([]);
  const [categoryStats, setCategoryStats] = useState([]);
  const [showAddCategory, setShowAddCategory] = useState(false);
  const [showEditCategory, setShowEditCategory] = useState(false);
  const [editingCategory, setEditingCategory] = useState(null);
  const [newCategory, setNewCategory] = useState({ name: '' });
  const [editFormData, setEditFormData] = useState({ name: '' });
  const navigate = useNavigate();

  useEffect(() => {
    fetchCategories();
    fetchAccounts();
  }, []);

  useEffect(() => {
    calculateCategoryStats();
  }, [categories, accounts]);

  const fetchCategories = async () => {
    try {
      const bookId = localStorage.getItem('activeBookId') || GlobalState.activeBookId || '1';
      const response = await axios.get(`${API}/categories?bookId=${bookId}`);
      setCategories(response.data);
    } catch (error) {
      console.error('Error fetching categories:', error);
    }
  };

  const fetchAccounts = async () => {
    try {
      const bookId = localStorage.getItem('activeBookId') || GlobalState.activeBookId || '1';
      console.log('Fetching accounts for bookId:', bookId);
      const response = await axios.get(`${API}/accounts?bookId=${bookId}`);
      setAccounts(response.data);
    } catch (error) {
      console.error('Error fetching accounts:', error);
    }
  };

  const calculateCategoryStats = () => {
    const stats = categories.map(category => {
      const categoryAccounts = accounts.filter(acc => acc.category === category.name);
      const totalBalance = categoryAccounts.reduce((sum, acc) => sum + acc.current_balance, 0);
      const accountCount = categoryAccounts.length;
      
      return {
        ...category,
        accounts: categoryAccounts,
        totalBalance,
        accountCount
      };
    });
    setCategoryStats(stats);
  };

  const createCategory = async () => {
    try {
      const bookId = localStorage.getItem('activeBookId') || GlobalState.activeBookId || '1';
      await axios.post(`${API}/categories?bookId=${bookId}`, newCategory);
      setNewCategory({ name: '' });
      setShowAddCategory(false);
      fetchCategories();
    } catch (error) {
      console.error('Error creating category:', error);
    }
  };

  const handleEditCategory = (category) => {
    setEditingCategory(category);
    setEditFormData({ name: category.name });
    setShowEditCategory(true);
  };

  const updateCategory = async () => {
    try {
      console.log('Updating category:', editingCategory.id, editFormData);
      await axios.put(`${API}/categories/${editingCategory.id}`, editFormData);
      setShowEditCategory(false);
      setEditingCategory(null);
      setEditFormData({ name: '' });
      fetchCategories();
      alert('Category updated successfully!');
    } catch (error) {
      console.error('Error updating category:', error);
      alert('Error updating category: ' + error.message);
    }
  };

  const deleteCategory = async (categoryId) => {
    if (window.confirm('Are you sure you want to delete this category?')) {
      try {
        console.log('Deleting category:', categoryId);
        await axios.delete(`${API}/categories/${categoryId}`);
        fetchCategories();
        alert('Category deleted successfully!');
      } catch (error) {
        console.error('Error deleting category:', error);
        if (error.response?.data?.detail?.includes('existing accounts')) {
          alert('Cannot delete category with existing accounts');
        } else {
          alert('Error deleting category: ' + error.message);
        }
      }
    }
  };

  const getCategoryColor = (category) => {
    const colors = {
      Capital: 'bg-purple-100 text-purple-800 border-purple-200',
      Party: 'bg-blue-100 text-blue-800 border-blue-200',
      Cash: 'bg-green-100 text-green-800 border-green-200',
      Other: 'bg-gray-100 text-gray-800 border-gray-200'
    };
    return colors[category] || 'bg-orange-100 text-orange-800 border-orange-200';
  };

  return (
    <div className="space-y-8">
      <div className="flex justify-between items-center">
        <h1 className="text-4xl font-bold text-slate-900">Categories</h1>
        <div className="flex gap-2">
          <Button onClick={() => setShowAddCategory(true)} data-testid="add-category-btn">
            <Plus className="w-4 h-4 mr-2" />
            Add Category
          </Button>
          <Button variant="outline" onClick={() => navigate('/')}>
            ← Back to Dashboard
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {categoryStats.map((category) => (
          <Card key={category.id} className={`${getCategoryColor(category.name)} border-2`}>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <div>
                <CardTitle className="text-xl">{category.name}</CardTitle>
                <p className="text-sm opacity-70">
                  {category.accountCount} accounts • Total: {formatIndianCurrency(category.totalBalance)}
                </p>
              </div>
              <DropdownMenu>
                <DropdownMenuTrigger asChild>
                  <Button variant="ghost" className="h-8 w-8 p-0">
                    <MoreVertical className="h-4 w-4" />
                  </Button>
                </DropdownMenuTrigger>
                <DropdownMenuContent align="end">
                  <DropdownMenuItem onClick={() => handleEditCategory(category)}>
                    <Edit2 className="mr-2 h-4 w-4" />
                    Edit
                  </DropdownMenuItem>
                  <DropdownMenuItem 
                    onClick={() => deleteCategory(category.id)}
                    className="text-red-600"
                  >
                    <Trash2 className="mr-2 h-4 w-4" />
                    Delete
                  </DropdownMenuItem>
                </DropdownMenuContent>
              </DropdownMenu>
            </CardHeader>
            <CardContent>
              {category.accounts.length === 0 ? (
                <p className="text-sm opacity-60">No accounts in this category</p>
              ) : (
                <div className="space-y-2">
                  {category.accounts.map((account) => (
                    <div 
                      key={account.id} 
                      className="flex justify-between items-center p-2 bg-white/50 rounded cursor-pointer hover:bg-white/70"
                      onClick={() => navigate(`/ledger/${account.id}`)}
                    >
                      <span className="font-medium">{account.name}</span>
                      <span className={`font-bold ${account.current_balance >= 0 ? 'text-emerald-600' : 'text-red-600'}`}>
                        {formatIndianCurrency(account.current_balance)}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Add Category Dialog */}
      <Dialog open={showAddCategory} onOpenChange={setShowAddCategory}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Add New Category</DialogTitle>
          </DialogHeader>
          <div className="space-y-4">
            <div>
              <Label htmlFor="category-name">Category Name</Label>
              <Input
                id="category-name"
                placeholder="Enter category name"
                value={newCategory.name}
                onChange={(e) => setNewCategory({ name: e.target.value })}
              />
            </div>
            <Button onClick={createCategory} className="w-full">
              Create Category
            </Button>
          </div>
        </DialogContent>
      </Dialog>

      {/* Edit Category Dialog */}
      <Dialog open={showEditCategory} onOpenChange={setShowEditCategory}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Edit Category</DialogTitle>
          </DialogHeader>
          <div className="space-y-4">
            <div>
              <Label htmlFor="edit-category-name">Category Name</Label>
              <Input
                id="edit-category-name"
                placeholder="Enter category name"
                value={editFormData.name}
                onChange={(e) => setEditFormData({ name: e.target.value })}
              />
            </div>
            <div className="flex gap-2">
              <Button onClick={updateCategory} className="flex-1">
                Save Changes
              </Button>
              <Button variant="outline" onClick={() => setShowEditCategory(false)}>
                Cancel
              </Button>
            </div>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
};

// Settings Component
const SettingsPage = () => {
  const [settings, setSettings] = useState(GlobalState.settings);
  const [tempSettings, setTempSettings] = useState(GlobalState.settings);
  const [books, setBooks] = useState(GlobalState.books);
  const [showCreateBook, setShowCreateBook] = useState(false);
  const [showRecycleBin, setShowRecycleBin] = useState(false);
  const [newBookName, setNewBookName] = useState('');
  const [showClearDataDialog, setShowClearDataDialog] = useState(null);
  const [clearWithSample, setClearWithSample] = useState(true);
  const [recycleBinItems, setRecycleBinItems] = useState([]);
  const navigate = useNavigate();

  const fetchRecycleBinItems = async () => {
    try {
      const bookId = localStorage.getItem('activeBookId') || GlobalState.activeBookId || '1';
      const response = await axios.get(`${API}/recycle-bin?bookId=${bookId}`);
      setRecycleBinItems(response.data);
    } catch (error) {
      console.error('Error fetching recycle bin items:', error);
    }
  };

  const restoreFromRecycleBin = async (itemId) => {
    try {
      await axios.post(`${API}/recycle-bin/${itemId}/restore`);
      alert('Item restored successfully!');
      fetchRecycleBinItems(); // Refresh the list
      setShowRecycleBin(false);
    } catch (error) {
      console.error('Error restoring item:', error);
      alert('Failed to restore item. It may have expired.');
    }
  };

  const permanentlyDeleteFromRecycleBin = async (itemId) => {
    if (window.confirm('Are you sure you want to permanently delete this item? This action cannot be undone.')) {
      try {
        await axios.delete(`${API}/recycle-bin/${itemId}`);
        alert('Item permanently deleted!');
        fetchRecycleBinItems(); // Refresh the list
      } catch (error) {
        console.error('Error deleting item:', error);
        alert('Failed to delete item.');
      }
    }
  };

  const drCrOptions = [
    { value: 'debit-credit', dr: 'Debit', cr: 'Credit' },
    { value: 'to-from', dr: 'From', cr: 'To' }
  ];

  const languageOptions = [
    { value: 'english', label: 'English' },
    { value: 'hindi', label: 'हिंदी' },
    { value: 'hinglish', label: 'Hinglish' }
  ];

  useEffect(() => {
    // Load settings from GlobalState and localStorage
    const savedBookId = localStorage.getItem('activeBookId');
    const savedBookName = localStorage.getItem('activeBook');
    
    if (savedBookId && savedBookName) {
      GlobalState.activeBookId = savedBookId;
      GlobalState.activeBook = savedBookName;
      
      // Update books to reflect active state
      const updatedBooks = GlobalState.books.map(book => ({
        ...book,
        isActive: book.name === savedBookName
      }));
      GlobalState.books = updatedBooks;
      setBooks(updatedBooks);
    }
    
    setSettings(GlobalState.settings);
    setTempSettings(GlobalState.settings);
  }, []);

  const saveAppearanceSettings = () => {
    const newSettings = { 
      ...settings, 
      theme: tempSettings.theme, 
      language: tempSettings.language 
    };
    setSettings(newSettings);
    GlobalState.settings = newSettings;
    
    // Apply theme changes
    if (newSettings.theme === 'dark') {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
    
    alert('Appearance settings saved successfully!');
  };

  const saveTranslationSettings = () => {
    const newSettings = { 
      ...settings, 
      drLabel: tempSettings.drLabel 
    };
    setSettings(newSettings);
    GlobalState.settings = newSettings;
    alert('Translation settings saved successfully!');
  };

  const createNewBook = () => {
    if (newBookName.trim()) {
      const newBook = {
        id: (books.length + 1).toString(),
        name: newBookName,
        isActive: false
      };
      setBooks(prev => [...prev, newBook]);
      setNewBookName('');
      setShowCreateBook(false);
      alert('Book created successfully!');
    }
  };

  const switchBook = (bookId) => {
    setBooks(prev => prev.map(book => ({
      ...book,
      isActive: book.id === bookId
    })));
  };

  const deleteBook = (bookId) => {
    const book = books.find(b => b.id === bookId);
    if (book && book.isActive) {
      alert('Cannot delete the active book. Please switch to another book first.');
      return;
    }
    
    if (window.confirm('Are you sure you want to delete this book? All its data (accounts, transactions, categories) will be permanently lost.')) {
      // Delete book from global state
      const updatedBooks = books.filter(book => book.id !== bookId);
      setBooks(updatedBooks);
      GlobalState.books = updatedBooks;
      
      // Update localStorage if this was saved
      const savedBooks = JSON.parse(localStorage.getItem('allBooks') || '[]');
      const filteredSavedBooks = savedBooks.filter(book => book.id !== bookId);
      localStorage.setItem('allBooks', JSON.stringify(filteredSavedBooks));
      
      alert('Book deleted successfully!');
    }
  };

  const renameBook = (bookId) => {
    const book = books.find(b => b.id === bookId);
    const newName = prompt('Enter new book name:', book.name);
    
    if (newName && newName.trim() && newName !== book.name) {
      const updatedBooks = books.map(book => 
        book.id === bookId ? { ...book, name: newName.trim() } : book
      );
      setBooks(updatedBooks);
      GlobalState.books = updatedBooks;
      
      // Update active book name if this is the active book
      if (book.isActive) {
        GlobalState.activeBook = newName.trim();
        localStorage.setItem('activeBook', newName.trim());
      }
      
      // Update localStorage
      const savedBooks = JSON.parse(localStorage.getItem('allBooks') || '[]');
      const updatedSavedBooks = savedBooks.map(book => 
        book.id === bookId ? { ...book, name: newName.trim() } : book
      );
      localStorage.setItem('allBooks', JSON.stringify(updatedSavedBooks));
      
      alert('Book renamed successfully!');
    }
  };

  const clearBookData = async (bookId, withSample = false) => {
    try {
      const response = await axios.post(`${API}/books/${bookId}/clear?reset_with_sample=${withSample}`);
      
      if (response.data.sample_data_created) {
        alert(`Book data cleared and reset with sample data! Created ${response.data.sample_accounts_created} accounts and ${response.data.sample_categories_created} categories.`);
      } else {
        alert(`Book data cleared successfully! Deleted ${response.data.accounts_deleted} accounts, ${response.data.transactions_deleted} transactions, and ${response.data.categories_deleted} categories.`);
      }
      
      setShowClearDataDialog(null);
      
      // Refresh the page or redirect to force data reload
      window.location.reload();
    } catch (error) {
      console.error('Error clearing book data:', error);
      alert('Failed to clear book data. Please try again.');
    }
  };

  const restoreItem = (itemId) => {
    setRecycleBinItems(prev => prev.filter(item => item.id !== itemId));
    alert('Item restored successfully!');
  };

  const permanentDeleteItem = (itemId) => {
    if (window.confirm('Permanently delete this item? This cannot be undone.')) {
      setRecycleBinItems(prev => prev.filter(item => item.id !== itemId));
      alert('Item permanently deleted!');
    }
  };

  return (
    <div className="space-y-8">
      <div className="flex justify-between items-center">
        <h1 className="text-4xl font-bold text-slate-900">Settings</h1>
        <Button variant="outline" onClick={() => navigate('/')}>
          ← Back to Dashboard
        </Button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Theme Settings */}
        <Card>
          <CardHeader>
            <CardTitle>Appearance</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label>Theme</Label>
              <Select value={tempSettings.theme} onValueChange={(value) => setTempSettings(prev => ({ ...prev, theme: value }))}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="light">Light</SelectItem>
                  <SelectItem value="dark">Dark</SelectItem>
                </SelectContent>
              </Select>
            </div>
            
            <div>
              <Label>Language</Label>
              <Select value={tempSettings.language} onValueChange={(value) => setTempSettings(prev => ({ ...prev, language: value }))}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {languageOptions.map(option => (
                    <SelectItem key={option.value} value={option.value}>
                      {option.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            
            <Button onClick={saveAppearanceSettings} className="w-full bg-emerald-600 hover:bg-emerald-700">
              Save Appearance Settings
            </Button>
          </CardContent>
        </Card>

        {/* Transaction Labels */}
        <Card>
          <CardHeader>
            <CardTitle>Transaction Labels</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <Label>Debit/Credit Labels</Label>
              <Select value={tempSettings.drLabel} onValueChange={(value) => setTempSettings(prev => ({ ...prev, drLabel: value }))}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {drCrOptions.map(option => (
                    <SelectItem key={option.value} value={option.value}>
                      {option.dr} / {option.cr}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
            
            <Button onClick={saveTranslationSettings} className="w-full bg-emerald-600 hover:bg-emerald-700">
              Save Translation Settings
            </Button>
          </CardContent>
        </Card>

        {/* Book Management */}
        <Card>
          <CardHeader>
            <CardTitle>Book Management</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              {books.map(book => (
                <div key={book.id} className="flex justify-between items-center p-2 border rounded">
                  <span 
                    className={`font-medium cursor-pointer ${book.isActive ? 'text-emerald-600' : ''}`}
                    onClick={() => switchBook(book.id)}
                  >
                    {book.name} {book.isActive && '(Active)'}
                  </span>
                  <DropdownMenu>
                    <DropdownMenuTrigger asChild>
                      <Button variant="ghost" size="sm">
                        <MoreVertical className="h-4 w-4" />
                      </Button>
                    </DropdownMenuTrigger>
                    <DropdownMenuContent>
                      <DropdownMenuItem onClick={() => renameBook(book.id)}>
                        <Edit2 className="mr-2 h-4 w-4" />
                        Rename
                      </DropdownMenuItem>
                      <DropdownMenuItem 
                        className="text-orange-600"
                        onClick={() => setShowClearDataDialog(book)}
                      >
                        <AlertCircle className="mr-2 h-4 w-4" />
                        Clear All Data
                      </DropdownMenuItem>
                      <DropdownMenuItem 
                        className="text-red-600"
                        onClick={() => deleteBook(book.id)}
                      >
                        <Trash2 className="mr-2 h-4 w-4" />
                        Delete
                      </DropdownMenuItem>
                    </DropdownMenuContent>
                  </DropdownMenu>
                </div>
              ))}
            </div>
            <Button variant="outline" className="w-full" onClick={() => setShowCreateBook(true)}>
              <Plus className="w-4 h-4 mr-2" />
              Add New Book
            </Button>
          </CardContent>
        </Card>

        {/* Recycle Bin */}
        <Card>
          <CardHeader>
            <CardTitle>Recycle Bin</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-slate-600 mb-4">
              Deleted items are kept for 30 days before permanent deletion.
            </p>
            <Button variant="outline" onClick={() => {
              setShowRecycleBin(true);
              fetchRecycleBinItems();
            }}>
              <Trash2 className="w-4 h-4 mr-2" />
              View Recycle Bin ({recycleBinItems.length} items)
            </Button>
          </CardContent>
        </Card>
      </div>

      {/* Create Book Dialog */}
      <Dialog open={showCreateBook} onOpenChange={setShowCreateBook}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Create New Book</DialogTitle>
          </DialogHeader>
          <div className="space-y-4">
            <div>
              <Label htmlFor="book-name">Book Name</Label>
              <Input
                id="book-name"
                placeholder="Enter book name"
                value={newBookName}
                onChange={(e) => setNewBookName(e.target.value)}
              />
            </div>
            <div className="flex gap-2">
              <Button onClick={createNewBook} className="flex-1">
                Create Book
              </Button>
              <Button variant="outline" onClick={() => setShowCreateBook(false)}>
                Cancel
              </Button>
            </div>
          </div>
        </DialogContent>
      </Dialog>

      {/* Recycle Bin Dialog */}
      <Dialog open={showRecycleBin} onOpenChange={setShowRecycleBin}>
        <DialogContent className="max-w-2xl">
          <DialogHeader>
            <DialogTitle>Recycle Bin</DialogTitle>
          </DialogHeader>
          <div className="space-y-4">
            {recycleBinItems.length === 0 ? (
              <p className="text-slate-500">No items in recycle bin</p>
            ) : (
              <div className="space-y-2">
                {recycleBinItems.map(item => (
                  <div key={item.id} className="flex justify-between items-center p-3 border rounded">
                    <div>
                      <p className="font-medium">{item.name}</p>
                      <p className="text-sm text-slate-500">
                        {item.item_type} • Deleted {new Date(item.deleted_at).toLocaleDateString('en-IN')} • {item.days_left} days left
                      </p>
                    </div>
                    <div className="flex gap-2">
                      <Button size="sm" variant="outline" onClick={() => restoreFromRecycleBin(item.id)}>
                        Restore
                      </Button>
                      <Button size="sm" variant="outline" className="text-red-600" onClick={() => permanentlyDeleteFromRecycleBin(item.id)}>
                        Delete Forever
                      </Button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </DialogContent>
      </Dialog>

      {/* Clear Data Confirmation Dialog */}
      <AlertDialog open={!!showClearDataDialog} onOpenChange={() => setShowClearDataDialog(null)}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Clear All Data</AlertDialogTitle>
            <AlertDialogDescription>
              Are you sure you want to clear all data from "{showClearDataDialog?.name}"? 
              This will permanently delete all accounts, transactions, and categories in this book.
              This action cannot be undone.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <div className="space-y-4 py-4">
            <div className="flex items-center space-x-2">
              <input
                id="reset-sample"
                type="checkbox"
                checked={clearWithSample}
                onChange={(e) => setClearWithSample(e.target.checked)}
                className="w-4 h-4"
              />
              <Label htmlFor="reset-sample" className="text-sm">
                Reset with sample data (recommended for new users)
              </Label>
            </div>
          </div>
          <AlertDialogFooter>
            <AlertDialogCancel>Cancel</AlertDialogCancel>
            <AlertDialogAction 
              onClick={() => clearBookData(showClearDataDialog?.id, clearWithSample)}
              className="bg-red-600 hover:bg-red-700"
            >
              Clear All Data
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
};

// Transactions List Component
const TransactionsPage = () => {
  const [transactions, setTransactions] = useState([]);
  const [filteredTransactions, setFilteredTransactions] = useState([]);
  const [editingTransaction, setEditingTransaction] = useState(null);
  const [showEditDialog, setShowEditDialog] = useState(false);
  const [accounts, setAccounts] = useState([]);
  const [sortBy, setSortBy] = useState('recent');
  const [filterBy, setFilterBy] = useState('all');
  const [searchTerm, setSearchTerm] = useState('');
  const [editFormData, setEditFormData] = useState({
    narration: '',
    debit_account_id: '',
    debit_amount: '',
    credit_account_id: '',
    credit_amount: ''
  });
  const [deleteConfirmTransaction, setDeleteConfirmTransaction] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    fetchTransactions();
    fetchAccounts();
  }, []);

  useEffect(() => {
    handleFilterAndSort();
  }, [transactions, sortBy, filterBy, searchTerm]);

  const fetchTransactions = async () => {
    try {
      const bookId = localStorage.getItem('activeBookId') || GlobalState.activeBookId || '1';
      const response = await axios.get(`${API}/transactions?limit=100&bookId=${bookId}`);
      setTransactions(response.data);
    } catch (error) {
      console.error('Error fetching transactions:', error);
    }
  };

  const fetchAccounts = async () => {
    try {
      const bookId = localStorage.getItem('activeBookId') || GlobalState.activeBookId || '1';
      console.log('Fetching accounts for bookId:', bookId);
      const response = await axios.get(`${API}/accounts?bookId=${bookId}`);
      setAccounts(response.data);
    } catch (error) {
      console.error('Error fetching accounts:', error);
    }
  };

  const handleFilterAndSort = () => {
    let filtered = [...transactions];
    
    // Apply search filter
    if (searchTerm.trim()) {
      filtered = filtered.filter(transaction => 
        transaction.narration.toLowerCase().includes(searchTerm.toLowerCase()) ||
        transaction.entries.some(entry => 
          entry.account_name.toLowerCase().includes(searchTerm.toLowerCase())
        )
      );
    }
    
    // Apply amount filter
    if (filterBy === 'high-amount') {
      filtered = filtered.filter(transaction => transaction.total_debit >= 10000);
    } else if (filterBy === 'low-amount') {
      filtered = filtered.filter(transaction => transaction.total_debit < 10000);
    } else if (filterBy === 'today') {
      const today = new Date().toDateString();
      filtered = filtered.filter(transaction => 
        new Date(transaction.date).toDateString() === today
      );
    } else if (filterBy === 'this-month') {
      const thisMonth = new Date().getMonth();
      const thisYear = new Date().getFullYear();
      filtered = filtered.filter(transaction => {
        const transDate = new Date(transaction.date);
        return transDate.getMonth() === thisMonth && transDate.getFullYear() === thisYear;
      });
    }
    
    // Apply sort
    filtered.sort((a, b) => {
      switch (sortBy) {
        case 'recent':
          return new Date(b.date) - new Date(a.date);
        case 'oldest':
          return new Date(a.date) - new Date(b.date);
        case 'amount-high':
          return b.total_debit - a.total_debit;
        case 'amount-low':
          return a.total_debit - b.total_debit;
        case 'narration':
          return a.narration.localeCompare(b.narration);
        default:
          return 0;
      }
    });
    
    setFilteredTransactions(filtered);
  };

  const handleEditTransaction = (transaction) => {
    const debitEntry = transaction.entries.find(e => e.debit_amount > 0);
    const creditEntry = transaction.entries.find(e => e.credit_amount > 0);
    
    setEditingTransaction(transaction);
    setEditFormData({
      narration: transaction.narration,
      debit_account_id: debitEntry?.account_id || '',
      debit_amount: debitEntry?.debit_amount || '',
      credit_account_id: creditEntry?.account_id || '',
      credit_amount: creditEntry?.credit_amount || ''
    });
    setShowEditDialog(true);
  };

  const handleUpdateTransaction = async () => {
    try {
      await axios.put(`${API}/transactions/${editingTransaction.id}`, {
        ...editFormData,
        debit_amount: parseFloat(editFormData.debit_amount),
        credit_amount: parseFloat(editFormData.credit_amount)
      });
      setShowEditDialog(false);
      setEditingTransaction(null);
      fetchTransactions();
    } catch (error) {
      console.error('Error updating transaction:', error);
      alert('Error updating transaction');
    }
  };

  const handleDeleteTransaction = async (transactionId) => {
    try {
      await axios.delete(`${API}/transactions/${transactionId}`);
      setDeleteConfirmTransaction(null);
      fetchTransactions();
    } catch (error) {
      console.error('Error deleting transaction:', error);
      alert('Error deleting transaction');
    }
  };

  const updateConfirmationLevel = async (transactionId, level) => {
    try {
      await axios.patch(`${API}/transactions/${transactionId}/confirmation?confirmation_level=${level}`);
      fetchTransactions(); // Refresh to show updated colors
    } catch (error) {
      console.error('Error updating confirmation level:', error);
      alert('Error updating confirmation level');
    }
  };

  const handleInputChange = (field, value) => {
    setEditFormData(prev => {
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

  return (
    <div className="space-y-4 sm:space-y-8">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <h1 className="text-2xl sm:text-3xl lg:text-4xl font-bold text-slate-900">All Transactions</h1>
        <div className="flex flex-col sm:flex-row gap-2 w-full sm:w-auto">
          <Button onClick={() => navigate('/add-transaction')} className="w-full sm:w-auto">
            <Plus className="w-4 h-4 mr-2" />
            Add Transaction
          </Button>
          <Button variant="outline" onClick={() => navigate('/')} className="w-full sm:w-auto">
            ← Back to Dashboard
          </Button>
        </div>
      </div>

      {/* Search and Filters - Mobile Optimized */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex flex-col sm:flex-row flex-wrap gap-4">
            <div className="flex-1 min-w-full sm:min-w-64">
              <Input
                placeholder="Search transactions by narration or account..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
            </div>
            
            <div className="flex items-center gap-2">
              <Filter className="w-4 h-4" />
              <Label>Filter:</Label>
              <Select value={filterBy} onValueChange={setFilterBy}>
                <SelectTrigger className="w-40">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All Transactions</SelectItem>
                  <SelectItem value="today">Today</SelectItem>
                  <SelectItem value="this-month">This Month</SelectItem>
                  <SelectItem value="high-amount">High Amount (₹10K+)</SelectItem>
                  <SelectItem value="low-amount">Low Amount (&lt;₹10K)</SelectItem>
                </SelectContent>
              </Select>
            </div>
            
            <div className="flex items-center gap-2">
              <ArrowUpDown className="w-4 h-4" />
              <Label>Sort by:</Label>
              <Select value={sortBy} onValueChange={setSortBy}>
                <SelectTrigger className="w-40">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="recent">Most Recent</SelectItem>
                  <SelectItem value="oldest">Oldest First</SelectItem>
                  <SelectItem value="amount-high">Highest Amount</SelectItem>
                  <SelectItem value="amount-low">Lowest Amount</SelectItem>
                  <SelectItem value="narration">Narration A-Z</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Transaction History ({filteredTransactions.length} of {transactions.length})</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {filteredTransactions.length === 0 ? (
              <p className="text-slate-500">No transactions found</p>
            ) : (
              filteredTransactions.map((transaction) => {
                const confirmationLevel = transaction.confirmation_level || 0;
                const getConfirmationColor = (level) => {
                  switch(level) {
                    case 1: return 'border-l-4 border-l-yellow-500 bg-yellow-50';
                    case 2: return 'border-l-4 border-l-blue-500 bg-blue-50';
                    case 3: return 'border-l-4 border-l-green-500 bg-green-50';
                    default: return 'border-l-4 border-l-gray-200';
                  }
                };
                
                return (
                  <div key={transaction.id} className={`flex justify-between items-center p-4 border rounded-lg hover:shadow-md transition-shadow ${getConfirmationColor(confirmationLevel)}`}>
                    <div className="flex-1">
                      {/* Show separate narrations if they exist, otherwise show general narration */}
                      {transaction.debit_narration || transaction.credit_narration ? (
                        <div className="space-y-1">
                          {transaction.debit_narration && (
                            <p className="font-medium">
                              <span className="text-xs text-gray-500">FROM:</span> {transaction.debit_narration}
                            </p>
                          )}
                          {transaction.credit_narration && (
                            <p className="font-medium">
                              <span className="text-xs text-gray-500">TO:</span> {transaction.credit_narration}
                            </p>
                          )}
                        </div>
                      ) : (
                        <p className="font-medium">{transaction.narration}</p>
                      )}
                      <p className="text-sm text-slate-500">
                        {new Date(transaction.date).toLocaleDateString('en-IN')}
                      </p>
                      <p className="text-sm text-slate-600">
                        {(() => {
                          const debitEntry = transaction.entries.find(e => e.debit_amount > 0);
                          const creditEntry = transaction.entries.find(e => e.credit_amount > 0);
                          return `${debitEntry?.account_name || 'Unknown'} → ${creditEntry?.account_name || 'Unknown'}`;
                        })()}
                      </p>
                    </div>
                    <div className="flex items-center gap-4">
                      <div className="text-right">
                        <p className="font-bold">{formatIndianCurrency(transaction.total_debit)}</p>
                      </div>
                      
                      {/* 3-Tick Confirmation System */}
                      <div className="flex gap-1">
                        <button
                          onClick={() => updateConfirmationLevel(transaction.id, confirmationLevel === 1 ? 0 : 1)}
                          className={`w-6 h-6 rounded border-2 flex items-center justify-center text-xs font-bold transition-colors ${
                            confirmationLevel === 1 ? 'bg-yellow-500 border-yellow-500 text-white' : 'border-yellow-500 text-yellow-500 hover:bg-yellow-50'
                          }`}
                          title="Level 1 Confirmation"
                        >
                          1
                        </button>
                        <button
                          onClick={() => updateConfirmationLevel(transaction.id, confirmationLevel === 2 ? 0 : 2)}
                          className={`w-6 h-6 rounded border-2 flex items-center justify-center text-xs font-bold transition-colors ${
                            confirmationLevel === 2 ? 'bg-blue-500 border-blue-500 text-white' : 'border-blue-500 text-blue-500 hover:bg-blue-50'
                          }`}
                          title="Level 2 Confirmation"
                        >
                          2
                        </button>
                        <button
                          onClick={() => updateConfirmationLevel(transaction.id, confirmationLevel === 3 ? 0 : 3)}
                          className={`w-6 h-6 rounded border-2 flex items-center justify-center text-xs font-bold transition-colors ${
                            confirmationLevel === 3 ? 'bg-green-500 border-green-500 text-white' : 'border-green-500 text-green-500 hover:bg-green-50'
                          }`}
                          title="Level 3 Confirmation"
                        >
                          3
                        </button>
                      </div>
                      
                      <DropdownMenu>
                        <DropdownMenuTrigger asChild>
                          <Button variant="ghost" className="h-8 w-8 p-0">
                            <MoreVertical className="h-4 w-4" />
                          </Button>
                        </DropdownMenuTrigger>
                        <DropdownMenuContent align="end">
                          <DropdownMenuItem onClick={() => handleEditTransaction(transaction)}>
                            <Edit2 className="mr-2 h-4 w-4" />
                            Edit
                          </DropdownMenuItem>
                          <DropdownMenuItem 
                            onClick={() => setDeleteConfirmTransaction(transaction)}
                            className="text-red-600"
                          >
                            <Trash2 className="mr-2 h-4 w-4" />
                            Delete
                          </DropdownMenuItem>
                        </DropdownMenuContent>
                      </DropdownMenu>
                    </div>
                  </div>
                );
              })
            )}
          </div>
        </CardContent>
      </Card>

      {/* Edit Transaction Dialog */}
      <Dialog open={showEditDialog} onOpenChange={setShowEditDialog}>
        <DialogContent className="max-w-2xl">
          <DialogHeader>
            <DialogTitle>Edit Transaction</DialogTitle>
          </DialogHeader>
          <div className="space-y-6">
            <div>
              <Label htmlFor="edit-narration">Narration</Label>
              <Textarea
                id="edit-narration"
                value={editFormData.narration}
                onChange={(e) => handleInputChange('narration', e.target.value)}
              />
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* From Side */}
              <div className="space-y-4 p-4 border border-blue-200 rounded-lg bg-blue-50">
                <h3 className="font-semibold text-blue-800">From Account</h3>
                
                <div>
                  <Label>From Account</Label>
                  <Select value={editFormData.debit_account_id} onValueChange={(value) => handleInputChange('debit_account_id', value)}>
                    <SelectTrigger>
                      <SelectValue />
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
                  <Label>Amount</Label>
                  <Input
                    type="number"
                    step="0.01"
                    value={editFormData.debit_amount}
                    onChange={(e) => handleInputChange('debit_amount', e.target.value)}
                  />
                </div>
              </div>

              {/* To Side */}
              <div className="space-y-4 p-4 border border-green-200 rounded-lg bg-green-50">
                <h3 className="font-semibold text-green-800">To Account</h3>
                
                <div>
                  <Label>To Account</Label>
                  <Select value={editFormData.credit_account_id} onValueChange={(value) => handleInputChange('credit_account_id', value)}>
                    <SelectTrigger>
                      <SelectValue />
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
                  <Label>Amount</Label>
                  <Input
                    type="number"
                    step="0.01"
                    value={editFormData.credit_amount}
                    onChange={(e) => handleInputChange('credit_amount', e.target.value)}
                  />
                </div>
              </div>
            </div>

            <div className="flex gap-2">
              <Button onClick={handleUpdateTransaction} className="flex-1">
                Save Changes
              </Button>
              <Button variant="outline" onClick={() => setShowEditDialog(false)}>
                Cancel
              </Button>
            </div>
          </div>
        </DialogContent>
      </Dialog>

      {/* Delete Confirmation */}
      <AlertDialog open={!!deleteConfirmTransaction} onOpenChange={() => setDeleteConfirmTransaction(null)}>
        <AlertDialogContent>
          <AlertDialogHeader>
            <AlertDialogTitle>Delete Transaction</AlertDialogTitle>
            <AlertDialogDescription>
              Are you sure you want to delete this transaction? This will reverse its effects on account balances and cannot be undone.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel>Cancel</AlertDialogCancel>
            <AlertDialogAction 
              onClick={() => handleDeleteTransaction(deleteConfirmTransaction.id)}
              className="bg-red-600 hover:bg-red-700"
            >
              Delete Transaction
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </div>
  );
};

// Main App Component
function App() {
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  return (
    <div className="App min-h-screen bg-slate-50">
      <BrowserRouter>
        <div className="container mx-auto px-2 sm:px-4 py-4 sm:py-8">
          {/* Mobile-Optimized Navigation */}
          <nav className="mb-4 sm:mb-8">
            {/* Mobile Header */}
            <div className="flex justify-between items-center lg:hidden mb-4">
              <h1 className="text-xl font-bold text-slate-900">
                {localStorage.getItem('activeBook') || GlobalState.activeBook}
              </h1>
              <div className="flex items-center gap-2">
                <BookSelector />
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
                  className="p-2"
                >
                  <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} 
                          d={isMobileMenuOpen ? "M6 18L18 6M6 6l12 12" : "M4 6h16M4 12h16M4 18h16"} />
                  </svg>
                </Button>
              </div>
            </div>

            {/* Desktop Navigation */}
            <div className="hidden lg:flex justify-between items-center">
              <div className="flex gap-4 flex-wrap">
                <CustomNavLink to="/" data-testid="nav-dashboard">
                  Dashboard
                </CustomNavLink>
                <CustomNavLink to="/accounts" data-testid="nav-accounts">
                  Accounts
                </CustomNavLink>
                <CustomNavLink to="/transactions" data-testid="nav-transactions">
                  All Transactions
                </CustomNavLink>
                <CustomNavLink to="/categories" data-testid="nav-categories">
                  Categories
                </CustomNavLink>
                <CustomNavLink to="/settings" data-testid="nav-settings">
                  Settings
                </CustomNavLink>
              </div>
              
              {/* Multi-Book Selector */}
              <BookSelector />
            </div>

            {/* Mobile Menu */}
            {isMobileMenuOpen && (
              <div className="lg:hidden bg-white rounded-lg shadow-lg border p-4 mb-4">
                <div className="flex flex-col gap-2">
                  <CustomNavLink 
                    to="/" 
                    data-testid="nav-dashboard"
                    onClick={() => setIsMobileMenuOpen(false)}
                    className="block py-2 px-3 rounded hover:bg-slate-100"
                  >
                    🏠 Dashboard
                  </CustomNavLink>
                  <CustomNavLink 
                    to="/accounts" 
                    data-testid="nav-accounts"
                    onClick={() => setIsMobileMenuOpen(false)}
                    className="block py-2 px-3 rounded hover:bg-slate-100"
                  >
                    💰 Accounts
                  </CustomNavLink>
                  <CustomNavLink 
                    to="/transactions" 
                    data-testid="nav-transactions"
                    onClick={() => setIsMobileMenuOpen(false)}
                    className="block py-2 px-3 rounded hover:bg-slate-100"
                  >
                    📋 All Transactions
                  </CustomNavLink>
                  <CustomNavLink 
                    to="/categories" 
                    data-testid="nav-categories"
                    onClick={() => setIsMobileMenuOpen(false)}
                    className="block py-2 px-3 rounded hover:bg-slate-100"
                  >
                    📁 Categories
                  </CustomNavLink>
                  <CustomNavLink 
                    to="/settings" 
                    data-testid="nav-settings"
                    onClick={() => setIsMobileMenuOpen(false)}
                    className="block py-2 px-3 rounded hover:bg-slate-100"
                  >
                    ⚙️ Settings
                  </CustomNavLink>
                </div>
              </div>
            )}
          </nav>

          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/add-transaction" element={<AddTransaction />} />
            <Route path="/accounts" element={<AccountsPage />} />
            <Route path="/transactions" element={<TransactionsPage />} />
            <Route path="/categories" element={<CategoriesPage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="/ledger/:accountId" element={<AccountLedger />} />
          </Routes>
        </div>
      </BrowserRouter>
    </div>
  );
}

export default App;