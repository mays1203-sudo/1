from models import db, User, Transaction, Wallet, TransactionType, TransactionStatus
from datetime import datetime
import uuid

class TransactionService:
    """Service for handling transactions"""
    
    FEE_RATE = 0.01  # 1% fee
    MIN_AMOUNT = 0.01
    MAX_AMOUNT = 1000000
    
    @staticmethod
    def calculate_fee(amount, fee_rate=None):
        """Calculate transaction fee"""
        if fee_rate is None:
            fee_rate = TransactionService.FEE_RATE
        return round(amount * fee_rate, 2)
    
    @staticmethod
    def create_deposit(user_id, amount, payment_method='bank', description=''):
        """Create a deposit transaction"""
        try:
            # Validate amount
            if amount < TransactionService.MIN_AMOUNT or amount > TransactionService.MAX_AMOUNT:
                return None, f"Amount must be between {TransactionService.MIN_AMOUNT} and {TransactionService.MAX_AMOUNT}"
            
            # Get or create wallet
            wallet = Wallet.query.filter_by(user_id=user_id).first()
            if not wallet:
                wallet = Wallet(user_id=user_id)
                db.session.add(wallet)
            
            # Create transaction
            fee = TransactionService.calculate_fee(amount)
            transaction = Transaction(
                user_id=user_id,
                transaction_type=TransactionType.DEPOSIT,
                amount=amount,
                fee=fee,
                status=TransactionStatus.PENDING,
                payment_method=payment_method,
                description=description or 'Deposit',
                reference_id=str(uuid.uuid4())
            )
            
            db.session.add(transaction)
            db.session.commit()
            
            return transaction, None
        except Exception as e:
            db.session.rollback()
            return None, str(e)
    
    @staticmethod
    def create_withdrawal(user_id, amount, payment_method='bank', description=''):
        """Create a withdrawal transaction"""
        try:
            # Validate amount
            if amount < TransactionService.MIN_AMOUNT or amount > TransactionService.MAX_AMOUNT:
                return None, f"Amount must be between {TransactionService.MIN_AMOUNT} and {TransactionService.MAX_AMOUNT}"
            
            # Check user balance
            user = User.query.get(user_id)
            if not user or user.balance < amount:
                return None, "Insufficient balance"
            
            # Get or create wallet
            wallet = Wallet.query.filter_by(user_id=user_id).first()
            if not wallet:
                wallet = Wallet(user_id=user_id)
                db.session.add(wallet)
            
            # Create transaction
            fee = TransactionService.calculate_fee(amount)
            transaction = Transaction(
                user_id=user_id,
                transaction_type=TransactionType.WITHDRAWAL,
                amount=amount,
                fee=fee,
                status=TransactionStatus.PENDING,
                payment_method=payment_method,
                description=description or 'Withdrawal',
                reference_id=str(uuid.uuid4())
            )
            
            # Freeze balance
            user.balance -= (amount + fee)
            wallet.frozen_balance += (amount + fee)
            
            db.session.add(transaction)
            db.session.commit()
            
            return transaction, None
        except Exception as e:
            db.session.rollback()
            return None, str(e)
    
    @staticmethod
    def approve_transaction(transaction_id):
        """Approve pending transaction"""
        try:
            transaction = Transaction.query.get(transaction_id)
            if not transaction:
                return None, "Transaction not found"
            
            if transaction.status != TransactionStatus.PENDING:
                return None, f"Transaction status is {transaction.status}"
            
            user = User.query.get(transaction.user_id)
            wallet = Wallet.query.filter_by(user_id=transaction.user_id).first()
            
            transaction.status = TransactionStatus.PROCESSING
            transaction.updated_at = datetime.utcnow()
            
            if transaction.transaction_type == TransactionType.DEPOSIT:
                # Add to user balance
                net_amount = transaction.amount - transaction.fee
                user.balance += net_amount
                if wallet:
                    wallet.total_deposited += transaction.amount
                    wallet.current_balance += net_amount
            
            elif transaction.transaction_type == TransactionType.WITHDRAWAL:
                # Deduct from frozen balance
                if wallet:
                    wallet.frozen_balance -= (transaction.amount + transaction.fee)
                    wallet.total_withdrawn += transaction.amount
            
            db.session.commit()
            return transaction, None
        except Exception as e:
            db.session.rollback()
            return None, str(e)
    
    @staticmethod
    def complete_transaction(transaction_id):
        """Mark transaction as completed"""
        try:
            transaction = Transaction.query.get(transaction_id)
            if not transaction:
                return None, "Transaction not found"
            
            if transaction.status != TransactionStatus.PROCESSING:
                return None, f"Transaction status is {transaction.status}"
            
            transaction.status = TransactionStatus.COMPLETED
            transaction.completed_at = datetime.utcnow()
            transaction.updated_at = datetime.utcnow()
            
            db.session.commit()
            return transaction, None
        except Exception as e:
            db.session.rollback()
            return None, str(e)
    
    @staticmethod
    def reject_transaction(transaction_id, reason=''):
        """Reject pending transaction"""
        try:
            transaction = Transaction.query.get(transaction_id)
            if not transaction:
                return None, "Transaction not found"
            
            if transaction.status != TransactionStatus.PENDING:
                return None, f"Transaction status is {transaction.status}"
            
            user = User.query.get(transaction.user_id)
            wallet = Wallet.query.filter_by(user_id=transaction.user_id).first()
            
            transaction.status = TransactionStatus.FAILED
            transaction.description = f"Rejected: {reason}"
            transaction.updated_at = datetime.utcnow()
            
            # Refund if withdrawal
            if transaction.transaction_type == TransactionType.WITHDRAWAL:
                user.balance += (transaction.amount + transaction.fee)
                if wallet:
                    wallet.frozen_balance -= (transaction.amount + transaction.fee)
            
            db.session.commit()
            return transaction, None
        except Exception as e:
            db.session.rollback()
            return None, str(e)
    
    @staticmethod
    def get_user_transactions(user_id, transaction_type=None, status=None, limit=50, offset=0):
        """Get user transactions with filters"""
        query = Transaction.query.filter_by(user_id=user_id)
        
        if transaction_type:
            query = query.filter_by(transaction_type=transaction_type)
        if status:
            query = query.filter_by(status=status)
        
        total = query.count()
        transactions = query.order_by(Transaction.created_at.desc()).limit(limit).offset(offset).all()
        
        return transactions, total
