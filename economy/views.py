from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404  
from .serializers import CreditWalletSerializer, InventorySerializer, PurchaseSerializer, RewardClaimSerializer, TransactionSerializer, WalletCreateSerializer, WalletSerializer, WalletTransactionSerializer
from .services import WalletService
from .models import Inventory, Wallet, IdempotencyKey
from django.db import transaction
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiTypes

@extend_schema(
    summary="Credit Wallet",
    parameters=[
        OpenApiParameter(
            name="Idempotency-Key",
            type=OpenApiTypes.STR,
            location=OpenApiParameter.HEADER,
            required=True,
            description="Unique key to prevent duplicate credit requests.",
        )
    ],
    request=CreditWalletSerializer,
    description="Credits money into the wallet and records a transaction.",
    tags=["Wallet"],
)
class CreditWalletAPIView(APIView):

    def post(self, request, wallet_id):
        idempotency_key = request.headers.get("Idempotency-Key")

        if not idempotency_key:
            return Response(
                {"error": "Idempotency-Key header is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        existing = IdempotencyKey.objects.filter(key=idempotency_key).first()

        if existing:
            return Response(
                existing.response,
                status=existing.status_code
            )

        serializer = CreditWalletSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        with transaction.atomic():

            wallet = WalletService.credit_wallet(
                wallet_id=wallet_id,
                amount=serializer.validated_data["amount"],
                description=serializer.validated_data["description"]
            )

            response_data = {
                "message": "Wallet credited successfully",
                "balance": float(wallet.balance)
            }

            IdempotencyKey.objects.create(
                key=idempotency_key,
                endpoint=request.path,
                response=response_data,
                status_code=status.HTTP_200_OK
            )

        return Response(
            response_data,
            status=status.HTTP_200_OK
        )

@extend_schema(
    summary="Purchase Item",
    request=PurchaseSerializer,
    parameters=[
        OpenApiParameter(
            name="Idempotency-Key",
            type=OpenApiTypes.STR,
            location=OpenApiParameter.HEADER,
            required=True,
            description="Unique key to prevent duplicate purchase requests.",
        )
    ],
    description="Purchases an item from the inventory and updates the wallet balance.",
    tags=["Wallet"],
)
class PurchaseAPIView(APIView):

    def post(self, request, wallet_id):

        idempotency_key = request.headers.get("Idempotency-Key")

        if not idempotency_key:
            return Response(
                {"error": "Idempotency-Key header is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        existing = IdempotencyKey.objects.filter(
            key=idempotency_key
        ).first()

        if existing:
            return Response(
                existing.response,
                status=existing.status_code
            )

        serializer = PurchaseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:

            wallet = WalletService.purchase_item(
                wallet_id=wallet_id,
                item_name=serializer.validated_data["item_name"],
                amount=serializer.validated_data["amount"],
                quantity=serializer.validated_data["quantity"],
            )

            response_data = {
                "message": "Purchase successful",
                "balance": float(wallet.balance),
            }

            IdempotencyKey.objects.create(
                key=idempotency_key,
                response=response_data,
                status_code=status.HTTP_200_OK,
            )

            return Response(
                response_data,
                status=status.HTTP_200_OK,
            )

        except ValueError as e:

            error_data = {
                "error": str(e)
            }

            IdempotencyKey.objects.create(
                key=idempotency_key,
                response=error_data,
                status_code=status.HTTP_400_BAD_REQUEST,
            )

            return Response(
                error_data,
                status=status.HTTP_400_BAD_REQUEST,
            )
@extend_schema(
    summary="Get Wallet Details",
    request=WalletSerializer,
    description="Retrieves the details of a specific wallet.",
    tags=["Wallet"],
)
class WalletDetailAPIView(APIView):

    def get(self, request, wallet_id):

        wallet = get_object_or_404(Wallet, id=wallet_id)

        serializer = WalletSerializer(wallet)

        return Response(serializer.data)
    
@extend_schema(
    summary="Claim Reward",
    request=RewardClaimSerializer,
    description="Claims a reward for the wallet and updates the balance.",
    tags=["Rewards"],
)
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
@extend_schema(
    summary="Create Wallet",
    request=WalletCreateSerializer,
    description="Creates a new wallet for a user.",
    tags=["Wallet"],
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
@extend_schema(
    summary="Debit Wallet",
    request=WalletTransactionSerializer,
    description="Debits money from the wallet and records a transaction.",
    tags=["Wallet"],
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
@extend_schema(
    summary="List Transactions",
    request=TransactionSerializer,
    description="Retrieves a list of transactions for a specific wallet.",
    tags=["Transaction"],
) 
class TransactionListAPIView(APIView):

    def get(self, request, wallet_id):

        wallet = get_object_or_404(Wallet, id=wallet_id)

        transactions = wallet.transactions.order_by("-created_at")

        serializer = TransactionSerializer(transactions, many=True)

        return Response(serializer.data)

@extend_schema(
    summary="Create and List Inventory Items",
    request = InventorySerializer,
    description="Creates a new inventory item or retrieves a list of inventory items for a specific wallet.",
    tags=["Inventory"],
)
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