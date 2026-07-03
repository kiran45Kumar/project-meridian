from django.contrib import admin
from django.contrib import admin
from .models import IdempotencyKey, Wallet, Transaction, Inventory, RewardClaim
# Register your models here.



@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "balance", "created_at")
    search_fields = ("user__username",)
    list_filter = ("created_at",)


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "wallet",
        "transaction_type",
        "amount",
        "created_at",
    )
    list_filter = ("transaction_type", "created_at")
    search_fields = ("wallet__user__username",)


@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "wallet",
        "item_name",
        "quantity",
    )
    search_fields = (
        "wallet__user__username",
        "item_name",
    )


@admin.register(RewardClaim)
class RewardClaimAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "wallet",
        "reward_code",
        "claimed_at",
    )
    search_fields = (
        "wallet__user__username",
        "reward_code",
    )

admin.site.register(IdempotencyKey)