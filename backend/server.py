from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone, timedelta
from enum import Enum


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Enums and Models
class AccountCategory(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    bookId: str = "1"  # Default to book 1
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AccountCategoryCreate(BaseModel):
    name: str

class Account(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    category: str
    current_balance: float = 0.0
    opening_balance: float = 0.0
    opening_balance_type: str = "Dr"  # "Dr" or "Cr"
    bookId: str = "1"  # Default to book 1
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AccountCreate(BaseModel):
    name: str
    category: str
    opening_balance: float = 0.0
    opening_balance_type: str = "Dr"

class TransactionEntry(BaseModel):
    account_id: str
    account_name: str
    debit_amount: float = 0.0
    credit_amount: float = 0.0

class Transaction(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    date: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    narration: str
    debit_narration: Optional[str] = None  # Separate narration for debit account
    credit_narration: Optional[str] = None  # Separate narration for credit account
    entries: List[TransactionEntry]
    total_debit: float
    total_credit: float
    bookId: str = "1"  # Default to book 1
    confirmation_level: int = 0  # 0=unconfirmed, 1=level1, 2=level2, 3=level3
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class TransactionCreate(BaseModel):
    narration: str
    debit_narration: Optional[str] = None  # Optional separate narration for debit account
    credit_narration: Optional[str] = None  # Optional separate narration for credit account
    debit_account_id: str
    debit_amount: float
    credit_account_id: str
    credit_amount: float
    date: Optional[datetime] = None

class Summary(BaseModel):
    total_debit: float
    total_credit: float
    net_difference: float
    cash_balance: float
    total_accounts: int
    total_transactions: int

class RecycleBinItem(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    original_id: str  # Original ID of the deleted item
    item_type: str  # "account", "transaction", "category"
    name: str  # Name/description of the deleted item
    data: dict  # Original data of the deleted item
    deleted_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    bookId: str = "1"
    expires_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc) + timedelta(days=30))

class RecycleBinItemResponse(BaseModel):
    id: str
    original_id: str
    item_type: str
    name: str
    deleted_at: datetime
    expires_at: datetime
    days_left: int

# Helper functions
def prepare_for_mongo(data):
    """Convert datetime objects to ISO strings for MongoDB storage"""
    if isinstance(data.get('date'), datetime):
        data['date'] = data['date'].isoformat()
    if isinstance(data.get('created_at'), datetime):
        data['created_at'] = data['created_at'].isoformat()
    return data

def parse_from_mongo(item):
    """Convert ISO strings back to datetime objects from MongoDB"""
    if isinstance(item.get('date'), str):
        item['date'] = datetime.fromisoformat(item['date'].replace('Z', '+00:00'))
    if isinstance(item.get('created_at'), str):
        item['created_at'] = datetime.fromisoformat(item['created_at'].replace('Z', '+00:00'))
    return item

# Account Categories Routes
@api_router.post("/categories", response_model=AccountCategory)
async def create_category(category_data: AccountCategoryCreate, bookId: str = "1"):
    category_dict = category_data.dict()
    category_dict['bookId'] = bookId
    category = AccountCategory(**category_dict)
    category_dict = prepare_for_mongo(category.dict())
    await db.categories.insert_one(category_dict)
    return category

@api_router.get("/categories", response_model=List[AccountCategory])
async def get_categories(bookId: str = "1"):
    # First migrate any categories without bookId to book "1"
    await db.categories.update_many(
        {"bookId": {"$exists": False}},
        {"$set": {"bookId": "1"}}
    )
    
    # Get custom categories from database for this book
    custom_categories = await db.categories.find({"bookId": bookId}).to_list(length=None)
    categories = [AccountCategory(**parse_from_mongo(cat)) for cat in custom_categories]
    
    # Add default categories if they don't exist for this book
    default_cats = ["Capital", "Party", "Cash", "Other"]
    existing_names = [cat.name for cat in categories]
    
    for default_cat in default_cats:
        if default_cat not in existing_names:
            default_category = AccountCategory(name=default_cat, bookId=bookId)
            default_dict = prepare_for_mongo(default_category.dict())
            await db.categories.insert_one(default_dict)
            categories.append(default_category)
    
    return categories

@api_router.put("/categories/{category_id}", response_model=AccountCategory)
async def update_category(category_id: str, category_data: AccountCategoryCreate):
    category = await db.categories.find_one({"id": category_id})
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    old_name = category["name"]
    update_data = category_data.dict()
    
    # Update category
    await db.categories.update_one({"id": category_id}, {"$set": update_data})
    
    # If name changed, update all accounts with this category
    if old_name != category_data.name:
        await db.accounts.update_many(
            {"category": old_name},
            {"$set": {"category": category_data.name}}
        )
    
    updated_category = await db.categories.find_one({"id": category_id})
    return AccountCategory(**parse_from_mongo(updated_category))

@api_router.delete("/categories/{category_id}")
async def delete_category(category_id: str):
    # Check if category is used by any accounts
    account_count = await db.accounts.count_documents({"category": category_id})
    if account_count > 0:
        raise HTTPException(status_code=400, detail="Cannot delete category with existing accounts")
    
    category = await db.categories.find_one({"id": category_id})
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    await db.categories.delete_one({"id": category_id})
    return {"message": "Category deleted successfully"}

# Account Routes
@api_router.post("/accounts", response_model=Account)
async def create_account(account_data: AccountCreate, bookId: str = "1"):
    account_dict = account_data.dict()
    
    # Add book ID
    account_dict['bookId'] = bookId
    
    # Apply opening balance to current balance based on type
    if account_data.opening_balance_type == "Dr":
        account_dict['current_balance'] = account_data.opening_balance
    else:  # Cr
        account_dict['current_balance'] = -account_data.opening_balance
    
    account = Account(**account_dict)
    account_dict = prepare_for_mongo(account.dict())
    await db.accounts.insert_one(account_dict)
    return account

@api_router.get("/accounts", response_model=List[Account])
async def get_accounts(bookId: str = "1"):
    # First migrate any accounts without bookId to book "1"
    await db.accounts.update_many(
        {"bookId": {"$exists": False}},
        {"$set": {"bookId": "1"}}
    )
    
    accounts = await db.accounts.find({"bookId": bookId}).to_list(length=None)
    return [Account(**parse_from_mongo(account)) for account in accounts]

@api_router.get("/accounts/{account_id}", response_model=Account)
async def get_account(account_id: str):
    account = await db.accounts.find_one({"id": account_id})
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    return Account(**parse_from_mongo(account))

@api_router.put("/accounts/{account_id}", response_model=Account)
async def update_account(account_id: str, account_data: AccountCreate):
    account = await db.accounts.find_one({"id": account_id})
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    old_name = account["name"]
    update_data = account_data.dict()
    
    # Update account
    await db.accounts.update_one({"id": account_id}, {"$set": update_data})
    
    # If name changed, update all transactions with this account
    if old_name != account_data.name:
        await db.transactions.update_many(
            {"entries.account_id": account_id},
            {"$set": {"entries.$.account_name": account_data.name}}
        )
    
    updated_account = await db.accounts.find_one({"id": account_id})
    return Account(**parse_from_mongo(updated_account))

@api_router.delete("/accounts/{account_id}")
async def delete_account(account_id: str):
    # Check if account exists
    account = await db.accounts.find_one({"id": account_id})
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    # Check if account is used in any transactions
    transaction_count = await db.transactions.count_documents({
        "$or": [
            {"entries.account_id": account_id}
        ]
    })
    
    if transaction_count > 0:
        raise HTTPException(status_code=400, detail="Cannot delete account with existing transactions")
    
    # Store in recycle bin before deleting
    recycle_item = RecycleBinItem(
        original_id=account_id,
        item_type="account",
        name=account["name"],
        data=account,
        bookId=account.get("bookId", "1")
    )
    await db.recycle_bin.insert_one(prepare_for_mongo(recycle_item.dict()))
    
    await db.accounts.delete_one({"id": account_id})
    return {"message": "Account moved to recycle bin"}

# Transaction Routes
@api_router.post("/transactions", response_model=Transaction)
async def create_transaction(transaction_data: TransactionCreate, bookId: str = "1"):
    # Validate accounts exist
    debit_account = await db.accounts.find_one({"id": transaction_data.debit_account_id})
    credit_account = await db.accounts.find_one({"id": transaction_data.credit_account_id})
    
    if not debit_account:
        raise HTTPException(status_code=404, detail="Debit account not found")
    if not credit_account:
        raise HTTPException(status_code=404, detail="Credit account not found")
    
    # Validate debit and credit amounts are equal
    if transaction_data.debit_amount != transaction_data.credit_amount:
        raise HTTPException(status_code=400, detail="Debit and credit amounts must be equal")
    
    # Create transaction entries
    # FROM account (debit_account_id) gets CREDIT entry (money going out, balance decreases)
    # TO account (credit_account_id) gets DEBIT entry (money coming in, balance increases)
    entries = [
        TransactionEntry(
            account_id=transaction_data.debit_account_id,
            account_name=debit_account["name"],
            debit_amount=0.0,
            credit_amount=transaction_data.debit_amount
        ),
        TransactionEntry(
            account_id=transaction_data.credit_account_id,
            account_name=credit_account["name"],
            debit_amount=transaction_data.credit_amount,
            credit_amount=0.0
        )
    ]
    
    # Create transaction
    transaction = Transaction(
        narration=transaction_data.narration,
        debit_narration=transaction_data.debit_narration,
        credit_narration=transaction_data.credit_narration,
        entries=entries,
        total_debit=transaction_data.debit_amount,
        total_credit=transaction_data.credit_amount,
        bookId=bookId,
        date=transaction_data.date or datetime.now(timezone.utc)
    )
    
    # Save transaction
    transaction_dict = prepare_for_mongo(transaction.dict())
    await db.transactions.insert_one(transaction_dict)
    
    # Update account balances
    # FROM account (debit_account_id) decreases
    await db.accounts.update_one(
        {"id": transaction_data.debit_account_id},
        {"$inc": {"current_balance": -transaction_data.debit_amount}}
    )
    
    # TO account (credit_account_id) increases  
    await db.accounts.update_one(
        {"id": transaction_data.credit_account_id},
        {"$inc": {"current_balance": transaction_data.credit_amount}}
    )
    
    return transaction

@api_router.get("/transactions", response_model=List[Transaction])
async def get_transactions(limit: int = 100, bookId: str = "1"):
    # First migrate any transactions without bookId to book "1" 
    await db.transactions.update_many(
        {"bookId": {"$exists": False}},
        {"$set": {"bookId": "1"}}
    )
    
    transactions = await db.transactions.find({"bookId": bookId}).sort("date", -1).limit(limit).to_list(length=None)
    return [Transaction(**parse_from_mongo(transaction)) for transaction in transactions]

# Update transaction confirmation level
@api_router.patch("/transactions/{transaction_id}/confirmation")
async def update_transaction_confirmation(transaction_id: str, confirmation_level: int):
    if confirmation_level not in [0, 1, 2, 3]:
        raise HTTPException(status_code=400, detail="Confirmation level must be 0, 1, 2, or 3")
    
    result = await db.transactions.update_one(
        {"id": transaction_id},
        {"$set": {"confirmation_level": confirmation_level}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    return {"message": "Transaction confirmation level updated", "confirmation_level": confirmation_level}

@api_router.get("/transactions/{transaction_id}", response_model=Transaction)
async def get_transaction(transaction_id: str):
    transaction = await db.transactions.find_one({"id": transaction_id})
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return Transaction(**parse_from_mongo(transaction))

@api_router.put("/transactions/{transaction_id}", response_model=Transaction)
async def update_transaction(transaction_id: str, transaction_data: TransactionCreate):
    # Get the existing transaction
    existing_transaction = await db.transactions.find_one({"id": transaction_id})
    if not existing_transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    # Reverse the old transaction's effect on accounts
    for entry in existing_transaction["entries"]:
        account_id = entry["account_id"]
        if entry["debit_amount"] > 0:
            # This account had money coming IN, reverse by decreasing balance
            await db.accounts.update_one(
                {"id": account_id},
                {"$inc": {"current_balance": -entry["debit_amount"]}}
            )
        if entry["credit_amount"] > 0:
            # This account had money going OUT, reverse by increasing balance
            await db.accounts.update_one(
                {"id": account_id},
                {"$inc": {"current_balance": entry["credit_amount"]}}
            )
    
    # Validate new accounts exist
    debit_account = await db.accounts.find_one({"id": transaction_data.debit_account_id})
    credit_account = await db.accounts.find_one({"id": transaction_data.credit_account_id})
    
    if not debit_account:
        raise HTTPException(status_code=404, detail="Debit account not found")
    if not credit_account:
        raise HTTPException(status_code=404, detail="Credit account not found")
    
    # Validate amounts are equal
    if transaction_data.debit_amount != transaction_data.credit_amount:
        raise HTTPException(status_code=400, detail="Debit and credit amounts must be equal")
    
    # Create new transaction entries
    # FROM account (debit_account_id) gets CREDIT entry (money going out, balance decreases)
    # TO account (credit_account_id) gets DEBIT entry (money coming in, balance increases)
    entries = [
        TransactionEntry(
            account_id=transaction_data.debit_account_id,
            account_name=debit_account["name"],
            debit_amount=0.0,
            credit_amount=transaction_data.debit_amount
        ),
        TransactionEntry(
            account_id=transaction_data.credit_account_id,
            account_name=credit_account["name"],
            debit_amount=transaction_data.credit_amount,
            credit_amount=0.0
        )
    ]
    
    # Update transaction
    update_data = {
        "narration": transaction_data.narration,
        "debit_narration": transaction_data.debit_narration,
        "credit_narration": transaction_data.credit_narration,
        "entries": [entry.dict() for entry in entries],
        "total_debit": transaction_data.debit_amount,
        "total_credit": transaction_data.credit_amount,
        "date": (transaction_data.date or datetime.now(timezone.utc)).isoformat()
    }
    
    await db.transactions.update_one({"id": transaction_id}, {"$set": update_data})
    
    # Apply new transaction's effect on accounts
    await db.accounts.update_one(
        {"id": transaction_data.debit_account_id},
        {"$inc": {"current_balance": -transaction_data.debit_amount}}
    )
    
    await db.accounts.update_one(
        {"id": transaction_data.credit_account_id},
        {"$inc": {"current_balance": transaction_data.credit_amount}}
    )
    
    # Return updated transaction
    updated_transaction = await db.transactions.find_one({"id": transaction_id})
    return Transaction(**parse_from_mongo(updated_transaction))

@api_router.delete("/transactions/{transaction_id}")
async def delete_transaction(transaction_id: str):
    # Get the existing transaction
    existing_transaction = await db.transactions.find_one({"id": transaction_id})
    if not existing_transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    # Store in recycle bin before deleting
    recycle_item = RecycleBinItem(
        original_id=transaction_id,
        item_type="transaction",
        name=existing_transaction.get("narration", "Transaction"),
        data=existing_transaction,
        bookId=existing_transaction.get("bookId", "1")
    )
    await db.recycle_bin.insert_one(prepare_for_mongo(recycle_item.dict()))
    
    # Reverse the transaction's effect on accounts
    for entry in existing_transaction["entries"]:
        account_id = entry["account_id"]
        if entry["debit_amount"] > 0:
            # This account had money coming IN, reverse by decreasing balance
            await db.accounts.update_one(
                {"id": account_id},
                {"$inc": {"current_balance": -entry["debit_amount"]}}
            )
        if entry["credit_amount"] > 0:
            # This account had money going OUT, reverse by increasing balance
            await db.accounts.update_one(
                {"id": account_id},
                {"$inc": {"current_balance": entry["credit_amount"]}}
            )
    
    # Delete the transaction
    await db.transactions.delete_one({"id": transaction_id})
    return {"message": "Transaction moved to recycle bin"}

# Account Ledger Route
@api_router.get("/accounts/{account_id}/ledger")
async def get_account_ledger(account_id: str):
    account = await db.accounts.find_one({"id": account_id})
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    # Get all transactions involving this account
    transactions = await db.transactions.find({
        "entries.account_id": account_id
    }).sort("date", 1).to_list(length=None)
    
    ledger_entries = []
    running_balance = float(account.get("opening_balance", 0))
    
    # Add opening balance entry if it exists
    if account.get("opening_balance", 0) != 0:
        ledger_entries.append({
            "date": str(account.get("created_at", "")),
            "narration": "Opening Balance",
            "other_account": "",
            "debit_amount": float(account["opening_balance"]) if account.get("opening_balance_type") == "Dr" else 0.0,
            "credit_amount": float(account["opening_balance"]) if account.get("opening_balance_type") == "Cr" else 0.0,
            "balance": running_balance
        })
    
    for transaction in transactions:
        # Parse transaction to avoid ObjectId issues
        transaction = parse_from_mongo(transaction)
        transaction_entry = None
        other_account_name = ""
        
        # Find the entry for this account and the other account
        for entry in transaction["entries"]:
            if entry["account_id"] == account_id:
                transaction_entry = entry
            else:
                other_account_name = entry["account_name"]
        
        if transaction_entry:
            # Update running balance
            debit_amount = float(transaction_entry.get("debit_amount", 0))
            credit_amount = float(transaction_entry.get("credit_amount", 0))
            
            if debit_amount > 0:
                running_balance += debit_amount
            if credit_amount > 0:
                running_balance -= credit_amount
            
            # Determine which narration to show based on account type
            narration_to_show = str(transaction["narration"])  # Default narration
            
            # If separate narrations exist, use account-specific one
            if credit_amount > 0 and transaction.get("debit_narration"):
                # This account has credit entry, it's the FROM account (debit_account_id), show debit_narration
                narration_to_show = str(transaction["debit_narration"])
            elif debit_amount > 0 and transaction.get("credit_narration"):
                # This account has debit entry, it's the TO account (credit_account_id), show credit_narration
                narration_to_show = str(transaction["credit_narration"])
            
            ledger_entries.append({
                "transaction_id": str(transaction["id"]),
                "date": str(transaction["date"]),
                "narration": narration_to_show,
                "other_account": str(other_account_name),
                "debit_amount": debit_amount,
                "credit_amount": credit_amount,
                "balance": running_balance
            })
    
    return {
        "account": Account(**parse_from_mongo(account)).dict(),
        "ledger_entries": ledger_entries,
        "closing_balance": running_balance
    }

# Summary Routes
@api_router.get("/summary", response_model=Summary)
async def get_summary(bookId: str = "1"):
    # Get all accounts for this book
    all_accounts = await db.accounts.find({"bookId": bookId}).to_list(length=None)
    
    # Calculate total debit and credit from account balances (including opening balances)
    total_debit = 0
    total_credit = 0
    
    for account in all_accounts:
        current_balance = float(account.get("current_balance", 0))
        if current_balance > 0:
            total_debit += current_balance
        else:
            total_credit += abs(current_balance)
    
    net_difference = total_debit - total_credit
    
    # Get cash accounts balance for this book (sum of ALL cash category accounts)
    cash_accounts = await db.accounts.find({"category": "Cash", "bookId": bookId}).to_list(length=None)
    cash_balance = sum(float(account.get("current_balance", 0)) for account in cash_accounts)
    
    # Get counts for this book
    total_accounts = await db.accounts.count_documents({"bookId": bookId})
    total_transactions = await db.transactions.count_documents({"bookId": bookId})
    
    return Summary(
        total_debit=total_debit,
        total_credit=total_credit,
        net_difference=net_difference,
        cash_balance=cash_balance,
        total_accounts=total_accounts,
        total_transactions=total_transactions
    )

# Legacy categories endpoint removed (now using /api/categories with full CRUD)

# Root route
@api_router.get("/")
async def root():
    return {"message": "Bookkeeping API is running"}

# Delete book route
@api_router.delete("/books/{book_id}")
async def delete_book(book_id: str):
    if book_id == "1":
        raise HTTPException(status_code=400, detail="Cannot delete the default book")
    
    # Delete all accounts, transactions, and categories for this book
    accounts_deleted = await db.accounts.delete_many({"bookId": book_id})
    transactions_deleted = await db.transactions.delete_many({"bookId": book_id})
    categories_deleted = await db.categories.delete_many({"bookId": book_id})
    
    return {
        "message": f"Book {book_id} deleted successfully",
        "accounts_deleted": accounts_deleted.deleted_count,
        "transactions_deleted": transactions_deleted.deleted_count,
        "categories_deleted": categories_deleted.deleted_count
    }

# Clear book data route
@api_router.post("/books/{book_id}/clear")
async def clear_book_data(book_id: str, reset_with_sample: bool = False):
    # Delete all accounts, transactions, and categories for this book
    accounts_deleted = await db.accounts.delete_many({"bookId": book_id})
    transactions_deleted = await db.transactions.delete_many({"bookId": book_id})
    categories_deleted = await db.categories.delete_many({"bookId": book_id})
    
    result = {
        "message": f"Book {book_id} data cleared successfully",
        "accounts_deleted": accounts_deleted.deleted_count,
        "transactions_deleted": transactions_deleted.deleted_count,
        "categories_deleted": categories_deleted.deleted_count
    }
    
    # If reset with sample data is requested, create sample accounts and transactions
    if reset_with_sample:
        # Create sample categories
        sample_categories = [
            {"id": str(uuid.uuid4()), "name": "Capital", "bookId": book_id, "created_at": datetime.now(timezone.utc)},
            {"id": str(uuid.uuid4()), "name": "Party", "bookId": book_id, "created_at": datetime.now(timezone.utc)},
            {"id": str(uuid.uuid4()), "name": "Cash", "bookId": book_id, "created_at": datetime.now(timezone.utc)},
            {"id": str(uuid.uuid4()), "name": "Bank", "bookId": book_id, "created_at": datetime.now(timezone.utc)},
        ]
        
        for category in sample_categories:
            await db.categories.insert_one(prepare_for_mongo(category))
        
        # Create sample accounts
        sample_accounts = [
            {
                "id": str(uuid.uuid4()),
                "name": "Cash in Hand",
                "category": "Cash",
                "opening_balance": 50000.0,
                "opening_balance_type": "Dr",
                "current_balance": 50000.0,
                "bookId": book_id,
                "created_at": datetime.now(timezone.utc)
            },
            {
                "id": str(uuid.uuid4()),
                "name": "SBI Bank Account",
                "category": "Bank",
                "opening_balance": 100000.0,
                "opening_balance_type": "Dr",
                "current_balance": 100000.0,
                "bookId": book_id,
                "created_at": datetime.now(timezone.utc)
            },
            {
                "id": str(uuid.uuid4()),
                "name": "Rajesh Kumar",
                "category": "Party",
                "opening_balance": 0.0,
                "opening_balance_type": "Dr",
                "current_balance": 0.0,
                "bookId": book_id,
                "created_at": datetime.now(timezone.utc)
            },
            {
                "id": str(uuid.uuid4()),
                "name": "Owner Capital",
                "category": "Capital",
                "opening_balance": 150000.0,
                "opening_balance_type": "Cr",
                "current_balance": 150000.0,
                "bookId": book_id,
                "created_at": datetime.now(timezone.utc)
            }
        ]
        
        for account in sample_accounts:
            await db.accounts.insert_one(prepare_for_mongo(account))
        
        result["sample_data_created"] = True
        result["sample_accounts_created"] = len(sample_accounts)
        result["sample_categories_created"] = len(sample_categories)
    
    return result

# Recycle Bin Routes
@api_router.get("/recycle-bin", response_model=List[RecycleBinItemResponse])
async def get_recycle_bin(bookId: str = "1"):
    # Get all non-expired recycle bin items
    current_time = datetime.now(timezone.utc)
    items = await db.recycle_bin.find({
        "bookId": bookId,
        "expires_at": {"$gt": current_time.isoformat()}
    }).sort("deleted_at", -1).to_list(length=None)
    
    result = []
    for item in items:
        parsed_item = parse_from_mongo(item)
        days_left = (parsed_item["expires_at"] - current_time).days
        result.append(RecycleBinItemResponse(
            id=item["id"],
            original_id=item["original_id"],
            item_type=item["item_type"],
            name=item["name"],
            deleted_at=parsed_item["deleted_at"],
            expires_at=parsed_item["expires_at"],
            days_left=max(0, days_left)
        ))
    
    return result

@api_router.post("/recycle-bin/{item_id}/restore")
async def restore_from_recycle_bin(item_id: str):
    # Get the recycle bin item
    recycle_item = await db.recycle_bin.find_one({"id": item_id})
    if not recycle_item:
        raise HTTPException(status_code=404, detail="Recycle bin item not found")
    
    # Check if not expired
    current_time = datetime.now(timezone.utc)
    expires_at = datetime.fromisoformat(recycle_item["expires_at"].replace('Z', '+00:00'))
    if expires_at <= current_time:
        raise HTTPException(status_code=400, detail="Item has expired and cannot be restored")
    
    # Restore the item based on its type
    if recycle_item["item_type"] == "account":
        await db.accounts.insert_one(recycle_item["data"])
    elif recycle_item["item_type"] == "transaction":
        # Restore transaction and update account balances
        transaction_data = recycle_item["data"]
        await db.transactions.insert_one(transaction_data)
        
        # Re-apply transaction effects on accounts
        for entry in transaction_data["entries"]:
            account_id = entry["account_id"]
            if entry["debit_amount"] > 0:
                await db.accounts.update_one(
                    {"id": account_id},
                    {"$inc": {"current_balance": -entry["debit_amount"]}}
                )
            if entry["credit_amount"] > 0:
                await db.accounts.update_one(
                    {"id": account_id},
                    {"$inc": {"current_balance": entry["credit_amount"]}}
                )
    
    # Remove from recycle bin
    await db.recycle_bin.delete_one({"id": item_id})
    
    return {"message": f"{recycle_item['item_type'].capitalize()} restored successfully"}

@api_router.delete("/recycle-bin/{item_id}")
async def permanently_delete_from_recycle_bin(item_id: str):
    result = await db.recycle_bin.delete_one({"id": item_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Recycle bin item not found")
    
    return {"message": "Item permanently deleted"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()