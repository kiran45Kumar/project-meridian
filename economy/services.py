from django.db import transaction
from .logger import logger
from .models import Wallet, Transaction, Inventory, RewardClaim


class WalletService:

    @staticmethod
    @transaction.atomic
    def credit_wallet(wallet_id, amount, description):

        wallet = Wallet.objects.select_for_update().get(id=wallet_id)

        wallet.balance += amount
        wallet.save()
        logger.info(f"Wallet {wallet_id} credited with amount {amount}. New balance: {wallet.balance}")
        Transaction.objects.create(
            wallet=wallet,
            transaction_type=Transaction.CREDIT,
            amount=amount,
            description=description
        )

        return wallet
    @staticmethod
    @transaction.atomic
    def purchase_item(wallet_id, item_name, amount, quantity):

        wallet = Wallet.objects.select_for_update().get(id=wallet_id)

        if wallet.balance < amount:
            raise ValueError("Insufficient wallet balance.")

        wallet.balance -= amount
        wallet.save()
        logger.info(f"Wallet {wallet_id} debited with amount {amount} for purchasing {item_name}. New balance: {wallet.balance}")
        inventory, created = Inventory.objects.get_or_create(
            wallet=wallet,
            item_name=item_name,
            defaults={"quantity": quantity},
        )

        if not created:
            inventory.quantity += quantity
            inventory.save()

        Transaction.objects.create(
            wallet=wallet,
            transaction_type=Transaction.DEBIT,
            amount=amount,
            description=f"Purchased {item_name}",
        )

        return wallet
    @staticmethod
    @transaction.atomic
    def claim_reward(wallet_id, reward_code):

        wallet = Wallet.objects.get(id=wallet_id)

        if RewardClaim.objects.filter(
            wallet=wallet,
            reward_code=reward_code
        ).exists():
            raise ValueError("Reward already claimed.")

        RewardClaim.objects.create(
            wallet=wallet,
            reward_code=reward_code
        )

        reward_amount = 100

        wallet.balance += reward_amount
        wallet.save()
        logger.info(f"Wallet {wallet_id} credited with reward amount {reward_amount} for claiming reward code {reward_code}. New balance: {wallet.balance}")
        Transaction.objects.create(
            wallet=wallet,
            transaction_type=Transaction.CREDIT,
            amount=reward_amount,
            description=f"Reward: {reward_code}"
        )

        return wallet
    @staticmethod
    def create_wallet(user, balance):

        if Wallet.objects.filter(user=user).exists():
            raise ValueError("Wallet already exists for this user.")

        return Wallet.objects.create(
            user=user,
            balance=balance
        )
    @staticmethod
    @transaction.atomic
    def debit_wallet(wallet_id, amount):

        wallet = Wallet.objects.select_for_update().get(id=wallet_id)

        if wallet.balance < amount:
            raise ValueError("Insufficient wallet balance.")

        wallet.balance -= amount
        wallet.save()
        logger.info(f"Wallet {wallet_id} debited with amount {amount}. New balance: {wallet.balance}")
        Transaction.objects.create(
            wallet=wallet,
            transaction_type=Transaction.DEBIT,
            amount=amount,
            description="Wallet Debited"
        )

        return wallet