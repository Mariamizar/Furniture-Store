from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Order, OrderItem
from .serializers import OrderSerializer, OrderCreateSerializer
from cart.models import Cart, CartItem
from django.core.mail import send_mail


def send_order_confirmation_email(order):
    subject = f'Order Confirmation - #{order.order_number}'
    message = f'''
    Thank you for your order!

    Order Number: {order.order_number}
    Total Amount: ${order.total_amount}
    Status: {order.status}

    We will notify you when your order ships.
    '''


    send_mail(
        subject,
        message,
        'noreply@furniturestore.com',
        [order.user.email],
        fail_silently=True,
    )

class OrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)


class OrderDetailView(generics.RetrieveAPIView):
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)


@api_view(['POST'])
def create_order(request):
    cart = Cart.objects.filter(user=request.user).first()
    if not cart or cart.items.count() == 0:
        return Response({'error': 'Cart is empty'}, status=status.HTTP_400_BAD_REQUEST)

    serializer = OrderCreateSerializer(data=request.data)
    if serializer.is_valid():
        order = serializer.save(
            user=request.user,
            total_amount=cart.get_total_price()
        )


        for cart_item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                quantity=cart_item.quantity,
                price=cart_item.product.price
            )


        cart.items.all().delete()
        send_order_confirmation_email(order)

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)