from decimal import Decimal

from django.contrib.auth.models import User
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from .models import Wallet, RewardClaim

class WalletAPITestCase(APITestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username="kiran",
            password="12345"
        )

        self.wallet = Wallet.objects.create(
            user=self.user,
            balance=Decimal("1000.00")
        )
    def test_credit_wallet(self):

        url = f"/api/wallets/{self.wallet.id}/credit/"

        response = self.client.post(
            url,
            {
                "amount": 500,
                "description": "Bonus"
            },
            format="json",
            HTTP_IDEMPOTENCY_KEY="credit-test-1"
        )

        self.wallet.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.wallet.balance, Decimal("1500.00"))
    def test_debit_wallet(self):

        url = f"/api/wallets/{self.wallet.id}/debit/"

        response = self.client.post(
            url,
            {
                "amount": 300
            },
            format="json"
        )

        self.wallet.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.wallet.balance, Decimal("700.00"))
    def test_debit_insufficient_balance(self):

        url = f"/api/wallets/{self.wallet.id}/debit/"

        response = self.client.post(
            url,
            {
                "amount": 5000
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.data["error"],
            "Insufficient wallet balance."
        )
    def test_purchase_item(self):

        url = f"/api/wallets/{self.wallet.id}/purchase/"

        response = self.client.post(
            url,
            {
                "item_name": "Sword",
                "amount": 300,
                "quantity": 1
            },
            format="json",
            HTTP_IDEMPOTENCY_KEY="purchase-test-1"
        )

        self.wallet.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.wallet.balance, Decimal("700.00"))
    def test_claim_reward(self):

        url = f"/api/wallets/{self.wallet.id}/claim-reward/"

        response = self.client.post(
            url,
            {
                "wallet_id": self.wallet.id,
                "reward_code": "WELCOME100"
            },
            format="json"
        )

        self.wallet.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(self.wallet.balance, Decimal("1100.00"))

    def test_duplicate_reward(self):

        RewardClaim.objects.create(
            wallet=self.wallet,
            reward_code="WELCOME100"
        )

        url = f"/api/wallets/{self.wallet.id}/claim-reward/"

        response = self.client.post(
            url,
            {
                "wallet_id": self.wallet.id,
                "reward_code": "WELCOME100"
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.data["error"],
            "Reward already claimed."
        )
    def test_create_wallet(self):

        new_user = User.objects.create_user(
            username="john",
            password="12345"
        )

        url = "/api/wallets/"

        response = self.client.post(
            url,
            {
                "user": new_user.id,
                "balance": 1000
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Wallet.objects.filter(user=new_user).exists()
        )
    def test_transaction_history(self):

        self.client.post(
            f"/api/wallets/{self.wallet.id}/credit/",
            {
                "amount": 500,
                "description": "Bonus"
            },
            format="json",
            HTTP_IDEMPOTENCY_KEY="history-credit"
        )

        url = f"/api/wallets/{self.wallet.id}/transactions/"

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)