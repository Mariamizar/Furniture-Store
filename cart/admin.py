from django.contrib import admin
from .models import Cart, CartItem


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['user', 'get_total_items_count', 'get_total_price', 'updated_at']
    list_filter = ['user']
    inlines = [CartItemInline]

    def get_total_items_count(self, obj):
        return obj.get_total_items_count()

    get_total_items_count.short_description = 'Total Items'

    def get_total_price(self, obj):
        return obj.get_total_price()

    get_total_price.short_description = 'Total Price'