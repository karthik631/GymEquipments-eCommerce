from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import UserChangeForm, UserCreationForm
from django import forms
from django.db import models
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from .models import Category, Product, Order, Feedback

User = get_user_model()

class UserAdminForm(forms.ModelForm):
    class Meta:
        model = User
        fields = '__all__'

class UserAdmin(BaseUserAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    formfield_overrides = {
        models.ImageField: {'widget': forms.FileInput(attrs={'accept': 'image/*'})},
    }
    list_display = ('username', 'email', 'usertype', 'is_staff', 'is_superuser')
    list_filter = ('usertype', 'is_staff', 'is_superuser')
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'email', 'phone', 'image')}),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
        }),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
        ('User Type', {'fields': ('usertype',)}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'usertype'),
        }),
    )
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('username',)
    filter_horizontal = ('groups', 'user_permissions',)

# Unregister the default User model if it's already registered
admin.site.unregister(Group)
# Register the custom user model
admin.site.register(User, UserAdmin)

# Register other models
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'get_product_count')
    search_fields = ('name',)
    list_per_page = 20
    readonly_fields = ('created_at', 'updated_at')
    
    def get_queryset(self, request):
        return super().get_queryset(request)
    
    def get_product_count(self, obj):
        return Product.objects.filter(category=obj.name).count()
    get_product_count.short_description = 'Products'


class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'stock', 'is_available', 'created_at')
    list_filter = ('is_available', 'created_at')
    search_fields = ('name', 'description')
    list_editable = ('price', 'stock', 'is_available')
    list_per_page = 20
    prepopulated_fields = {}
    fieldsets = (
        ('Product Information', {
            'fields': ('name', 'category', 'description', 'image')
        }),
        ('Pricing & Inventory', {
            'fields': ('price', 'stock', 'is_available')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at', 'updated_at')

class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'product', 'quantity', 'ordered_at')
    list_filter = ('ordered_at', 'user')
    search_fields = ('user__username', 'product__name')
    list_per_page = 20

class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at', 'truncated_message')
    search_fields = ('user__username', 'message')
    list_per_page = 20
    
    @admin.display(description='Message')
    def truncated_message(self, obj):
        return obj.message[:50] + '...' if len(obj.message) > 50 else obj.message

# Register models with their admin classes
admin.site.register(Category, CategoryAdmin)
admin.site.register(Product, ProductAdmin)
admin.site.register(Order, OrderAdmin)
admin.site.register(Feedback, FeedbackAdmin)