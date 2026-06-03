from flask import Blueprint, request, jsonify
from utils.auth import token_required
from utils.validators import validate_amount
from services.transaction_service import TransactionService
from models import Wallet, Transaction

transactions_bp = Blueprint('transactions', __name__, url_prefix='/api/transactions')

@transactions_bp.route('/deposit', methods=['POST'])
@token_required
def create_deposit(user_id):
    """Create deposit transaction"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        amount = data.get('amount')
        payment_method = data.get('payment_method', 'bank')
        description = data.get('description', '')
        
        # Validate amount
        if not amount or not validate_amount(amount):
            return jsonify({'error': 'Invalid amount'}), 400
        
        # Create deposit
        transaction, error = TransactionService.create_deposit(
            user_id, 
            float(amount),
            payment_method,
            description
        )
        
        if error:
            return jsonify({'error': error}), 400
        
        return jsonify({
            'message': 'Deposit transaction created',
            'transaction': transaction.to_dict()
        }), 201
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@transactions_bp.route('/withdrawal', methods=['POST'])
@token_required
def create_withdrawal(user_id):
    """Create withdrawal transaction"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        amount = data.get('amount')
        payment_method = data.get('payment_method', 'bank')
        description = data.get('description', '')
        
        # Validate amount
        if not amount or not validate_amount(amount):
            return jsonify({'error': 'Invalid amount'}), 400
        
        # Create withdrawal
        transaction, error = TransactionService.create_withdrawal(
            user_id,
            float(amount),
            payment_method,
            description
        )
        
        if error:
            return jsonify({'error': error}), 400
        
        return jsonify({
            'message': 'Withdrawal transaction created',
            'transaction': transaction.to_dict()
        }), 201
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@transactions_bp.route('/list', methods=['GET'])
@token_required
def list_transactions(user_id):
    """List user transactions"""
    try:
        transaction_type = request.args.get('type')
        status = request.args.get('status')
        limit = min(int(request.args.get('limit', 50)), 100)
        offset = int(request.args.get('offset', 0))
        
        transactions, total = TransactionService.get_user_transactions(
            user_id,
            transaction_type,
            status,
            limit,
            offset
        )
        
        return jsonify({
            'transactions': [t.to_dict() for t in transactions],
            'total': total,
            'limit': limit,
            'offset': offset
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@transactions_bp.route('/<transaction_id>', methods=['GET'])
@token_required
def get_transaction(user_id, transaction_id):
    """Get transaction details"""
    try:
        transaction = Transaction.query.filter_by(
            id=transaction_id,
            user_id=user_id
        ).first()
        
        if not transaction:
            return jsonify({'error': 'Transaction not found'}), 404
        
        return jsonify(transaction.to_dict()), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@transactions_bp.route('/wallet/balance', methods=['GET'])
@token_required
def get_balance(user_id):
    """Get wallet balance"""
    try:
        wallet = Wallet.query.filter_by(user_id=user_id).first()
        
        if not wallet:
            wallet = Wallet(user_id=user_id)
            from models import db
            db.session.add(wallet)
            db.session.commit()
        
        return jsonify(wallet.to_dict()), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Admin routes
@transactions_bp.route('/admin/<transaction_id>/approve', methods=['POST'])
def approve_transaction(transaction_id):
    """Approve transaction (Admin only)"""
    try:
        # In production, verify admin token
        transaction, error = TransactionService.approve_transaction(transaction_id)
        
        if error:
            return jsonify({'error': error}), 400
        
        return jsonify({
            'message': 'Transaction approved',
            'transaction': transaction.to_dict()
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@transactions_bp.route('/admin/<transaction_id>/complete', methods=['POST'])
def complete_transaction(transaction_id):
    """Mark transaction as completed (Admin only)"""
    try:
        # In production, verify admin token
        transaction, error = TransactionService.complete_transaction(transaction_id)
        
        if error:
            return jsonify({'error': error}), 400
        
        return jsonify({
            'message': 'Transaction completed',
            'transaction': transaction.to_dict()
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@transactions_bp.route('/admin/<transaction_id>/reject', methods=['POST'])
def reject_transaction(transaction_id):
    """Reject transaction (Admin only)"""
    try:
        # In production, verify admin token
        data = request.get_json() or {}
        reason = data.get('reason', '')
        
        transaction, error = TransactionService.reject_transaction(transaction_id, reason)
        
        if error:
            return jsonify({'error': error}), 400
        
        return jsonify({
            'message': 'Transaction rejected',
            'transaction': transaction.to_dict()
        }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
