from django.urls import path

from .views import *

urlpatterns = [
    path(
    "wallets/<int:wallet_id>/credit/",
    CreditWalletAPIView.as_view(),
    name="credit-wallet",
    ),
    path(
    "wallets/<int:wallet_id>/purchase/",
    PurchaseAPIView.as_view(),
    name="purchase-item",
    ),
    path(
    "wallets/<int:wallet_id>/",
    WalletDetailAPIView.as_view(),
    name="wallet-detail",
    ),
    path(
    "wallets/<int:wallet_id>/claim-reward/",
    ClaimRewardAPIView.as_view(),
    name="claim-reward",
    ),
    path(
    "wallets/",
    WalletCreateAPIView.as_view(),
    name="create-wallet",
    ),
    path(
    "wallets/<int:wallet_id>/debit/",
    DebitWalletAPIView.as_view(),
    name="wallet-debit",
    ),
    path(
    "wallets/<int:wallet_id>/transactions/",
    TransactionListAPIView.as_view(),
    name="wallet-transactions",
    ),
    path(
        "inventory/",
        InventoryAPIView.as_view(),
        name="inventory",
    ),
]