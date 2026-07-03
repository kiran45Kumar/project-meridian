from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404  
from .serializers import CreditWalletSerializer, InventorySerializer, PurchaseSerializer, RewardClaimSerializer, TransactionSerializer, WalletCreateSerializer, WalletSerializer, WalletTransactionSerializer
from .services import WalletService
from .models import Inventory, Wallet


class CreditWalletAPIView(APIView):

    def post(self, request, wallet_id):

        serializer = CreditWalletSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        wallet = WalletService.credit_wallet(
            wallet_id=wallet_id,
            amount=serializer.validated_data["amount"],
            description=serializer.validated_data["description"]
        )

        return Response(
            {
                "message": "Wallet credited successfully",
                "balance": wallet.balance
            },
            status=status.HTTP_200_OK
        )

class PurchaseAPIView(APIView):

    def post(self, request, wallet_id):

        serializer = PurchaseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:

            wallet = WalletService.purchase_item(
                wallet_id=wallet_id,
                item_name=serializer.validated_data["item_name"],
                amount=serializer.validated_data["amount"],
                quantity=serializer.validated_data["quantity"],
            )

            return Response(
                {
                    "message": "Purchase successful",
                    "balance": wallet.balance,
                },
                status=status.HTTP_200_OK,
            )

        except ValueError as e:

            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )
class WalletDetailAPIView(APIView):

    def get(self, request, wallet_id):

        wallet = get_object_or_404(Wallet, id=wallet_id)

        serializer = WalletSerializer(wallet)

        return Response(serializer.data)
class ClaimRewardAPIView(APIView):

    def post(self, request, wallet_id):

        serializer = RewardClaimSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:

            wallet = WalletService.claim_reward(
                wallet_id=wallet_id,
                reward_code=serializer.validated_data["reward_code"]
            )

            return Response(
                {
                    "message": "Reward claimed successfully.",
                    "balance": wallet.balance
                },
                status=status.HTTP_200_OK
            )

        except ValueError as e:

            return Response(
                {
                    "error": str(e)
                },
                status=status.HTTP_400_BAD_REQUEST
            )
class WalletCreateAPIView(APIView):

    def post(self, request):

        serializer = WalletCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:

            wallet = WalletService.create_wallet(
                user=serializer.validated_data["user"],
                balance=serializer.validated_data["balance"]
            )

            return Response(
                WalletSerializer(wallet).data,
                status=status.HTTP_201_CREATED
            )

        except ValueError as e:

            return Response(
                {"error": str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
class DebitWalletAPIView(APIView):

    def post(self, request, wallet_id):

        serializer = WalletTransactionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:

            wallet = WalletService.debit_wallet(
                wallet_id,
                serializer.validated_data["amount"]
            )

            return Response(
                {
                    "message": "Wallet debited successfully",
                    "balance": wallet.balance
                },
                status=status.HTTP_200_OK
            )

        except ValueError as e:

            return Response(
                {
                    "error": str(e)
                },
                status=status.HTTP_400_BAD_REQUEST
            )

class TransactionListAPIView(APIView):

    def get(self, request, wallet_id):

        wallet = get_object_or_404(Wallet, id=wallet_id)

        transactions = wallet.transactions.order_by("-created_at")

        serializer = TransactionSerializer(transactions, many=True)

        return Response(serializer.data)

class InventoryAPIView(APIView):

    def get(self, request):
        inventory = Inventory.objects.all()
        serializer = InventorySerializer(inventory, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = InventorySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)