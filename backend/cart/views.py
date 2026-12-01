from django.db import transaction
from django.db.models import Prefetch, prefetch_related_objects
from django.shortcuts import get_object_or_404

from rest_framework import serializers, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied

from .models import Cart, CartItem
from .serializer import CartSerializer, AddToCartSerializer

from products.models import ProductImage


# CUSTOMER CART ACCESS
def get_customer_cart(user):
    if user.role != "customer":
        raise PermissionDenied("Only customers can access the cart.")

    cart, created = Cart.objects.get_or_create(user=user)
    return cart


# OPTIMIZED CART QUERY
def get_optimized_cart(cart):

    cart_items = (
        CartItem.objects
        .select_related("variant__product")
        .prefetch_related(
            Prefetch(
                "variant__images",
                queryset=ProductImage.objects.order_by("pk"),
                to_attr="prefetched_cart_images"
            ),
            Prefetch(
                "variant__product__images",
                queryset=ProductImage.objects.filter(
                    variant__isnull=True
                ).order_by("pk"),
                to_attr="prefetched_default_images"
            )
        )
        .order_by("added_at", "id")
    )

    prefetch_related_objects(
        [cart],
        Prefetch("items", queryset=cart_items)
    )

    return cart

# 1. VIEW CART
class CartView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        cart = get_customer_cart(request.user)
        cart = get_optimized_cart(cart)

        serializer = CartSerializer(
            cart,
            context={"request": request}
        )

        return Response(serializer.data, status=status.HTTP_200_OK)


# 2. ADD PRODUCT TO CART
class AddToCartView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        cart = get_customer_cart(request.user)

        serializer = AddToCartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        variant = serializer.validated_data["variant"]
        quantity = serializer.validated_data["quantity"]

        cart_item = CartItem.objects.filter(
            cart=cart,
            variant=variant
        ).first()

        new_quantity = quantity

        if cart_item:
            new_quantity += cart_item.quantity

        if new_quantity > variant.stock:
            return Response(
                {
                    "message": f"Only {variant.stock} items are available."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if cart_item:
            cart_item.quantity = new_quantity
            cart_item.save()
            message = "Cart quantity updated successfully."
        else:
            CartItem.objects.create(
                cart=cart,
                variant=variant,
                quantity=quantity
            )
            message = "Product added to cart successfully."

        cart.save()

        cart = get_optimized_cart(cart)

        return Response(
            {
                "message": message,
                "cart": CartSerializer(
                    cart,
                    context={"request": request}
                ).data
            },
            status=status.HTTP_200_OK
        )


# 3. UPDATE CART ITEM QUANTITY
class CartItemUpdateView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, item_id):
        cart = get_customer_cart(request.user)

        item = get_object_or_404(
            CartItem,
            id=item_id,
            cart=cart
        )

        quantity = serializers.IntegerField(min_value=1).run_validation(
            request.data.get("quantity")
        )

        if quantity > item.variant.stock:
            return Response(
                {
                    "message": f"Only {item.variant.stock} items are available."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        item.quantity = quantity
        item.save()

        cart.save()

        cart = get_optimized_cart(cart)

        return Response(
            {
                "message": "Cart quantity updated successfully.",
                "cart": CartSerializer(
                    cart,
                    context={"request": request}
                ).data
            },
            status=status.HTTP_200_OK
        )


# 4. REMOVE CART ITEM
class CartItemRemoveView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, item_id):
        cart = get_customer_cart(request.user)

        item = get_object_or_404(
            CartItem,
            id=item_id,
            cart=cart
        )

        item.delete()
        cart.save()

        return Response(
            {"message": "Product removed from cart successfully."},
            status=status.HTTP_200_OK
        )