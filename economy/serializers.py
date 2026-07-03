from rest_framework import serializers
from decimal import Decimal
from .models import Inventory, RewardClaim, Transaction, Wallet


class CreditWalletSerializer(serializers.Serializer):
    amount = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=Decimal("0.01")
    )

    description = serializers.CharField(
        max_length=255
    )
    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Amount must be greater than zero."
            )
        return value

class PurchaseSerializer(serializers.Serializer):

    item_name = serializers.CharField(max_length=150)

    amount = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=Decimal("0.01")
    )

    quantity = serializers.IntegerField(
        min_value=1,
        default=1
    )

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Amount must be greater than zero."
            )
        return value

class TransactionSerializer(serializers.ModelSerializer):

    class Meta:
        model = Transaction
        fields = (
            "id",
            "transaction_type",
            "amount",
            "description",
            "created_at",
        )


class InventorySerializer(serializers.ModelSerializer):

    class Meta:
        model = Inventory
        fields = (
            "wallet",
            "item_name",
            "quantity",
        )


class RewardClaimSerializer(serializers.ModelSerializer):

    class Meta:
        model = RewardClaim
        fields = (
            "id",
            "reward_code",
            "claimed_at",
        )


class WalletSerializer(serializers.ModelSerializer):

    transactions = TransactionSerializer(many=True, read_only=True)
    inventory = InventorySerializer(many=True, read_only=True)
    reward_claims = RewardClaimSerializer(many=True, read_only=True)

    class Meta:
        model = Wallet
        fields = (
            "id",
            "user",
            "balance",
            "transactions",
            "inventory",
            "reward_claims",
        )
class RewardClaimSerializer(serializers.Serializer):

    reward_code = serializers.CharField(max_length=100)

class WalletCreateSerializer(serializers.ModelSerializer):

    class Meta:
        model = Wallet
        fields = ["user", "balance"]
class WalletTransactionSerializer(serializers.Serializer):
    amount = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        min_value=0.01
    )