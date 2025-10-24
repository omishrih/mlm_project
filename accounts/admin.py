# accounts/admin.py

from django.contrib import admin
from django.urls import path, reverse
from django.shortcuts import redirect
from django.utils.html import format_html
from .models import User, Commission

# -----------------------------
# Custom User Admin
# -----------------------------
@admin.register(User, site=admin.site)
class UserAdmin(admin.ModelAdmin):
    list_display = ("username", "email", "referral_code", "referrer_link", "rank", "wallet_balance")
    search_fields = ("username", "email", "referral_code")
    list_filter = ("rank",)

    def referrer_link(self, obj):
        if obj.referrer:
            return format_html(
                '<a href="/admin/accounts/user/{}/change/">{}</a>',
                obj.referrer.id,
                obj.referrer.username
            )
        return "-"
    referrer_link.short_description = "Referrer"

# -----------------------------
# Commission Admin
# -----------------------------
@admin.register(Commission, site=admin.site)
class CommissionAdmin(admin.ModelAdmin):
    list_display = ("user", "from_user_link", "level", "amount", "created_date")
    list_filter = ("level",)
    search_fields = ("user__username", "from_user__username")

    def from_user_link(self, obj):
        if obj.from_user:
            return format_html(
                '<a href="/admin/accounts/user/{}/change/">{}</a>',
                obj.from_user.id,
                obj.from_user.username
            )
        return "-"
    from_user_link.short_description = "From User"

# -----------------------------
# Proxy model for Register User
# -----------------------------
class AccountRegisterProxy(User):
    class Meta:
        proxy = True
        verbose_name = "Register User"
        verbose_name_plural = "Register User"

@admin.register(AccountRegisterProxy)
class AccountRegisterAdmin(admin.ModelAdmin):
    def get_model_perms(self, request):
        return {'add': True, 'change': False, 'delete': False}

    def changelist_view(self, request, extra_context=None):
        return redirect(reverse('accounts:register'))

    def add_view(self, request, form_url='', extra_context=None):
        return redirect(reverse('accounts:register'))

# -----------------------------
# Proxy model for Downline Tree
# -----------------------------
# Proxy model for Downline Tree
class DownlineProxy(User):
    class Meta:
        proxy = True
        verbose_name = "Downline Tree"
        verbose_name_plural = "Downline Tree"

@admin.register(DownlineProxy)
class DownlineAdmin(admin.ModelAdmin):
    def get_model_perms(self, request):
        # Show in sidebar
        return {'view': True}  # Only view permission needed

    def changelist_view(self, request, extra_context=None):
        # Immediately redirect to your actual downline page
        return redirect(reverse('accounts:downline'))
# -----------------------------
# Custom AdminSite
# -----------------------------
class MyAdminSite(admin.AdminSite):
    site_header = "MLM Admin Portal"
    site_title = "MLM Admin"
    index_title = "Welcome to MLM System"

    # Force access for authenticated users
    def has_permission(self, request):
        return request.user.is_authenticated

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('register-user/', self.admin_view(self.register_user_view), name='register_user'),
            path('downline-tree/', self.admin_view(self.downline_tree_view), name='downline_tree'),
        ]
        return custom_urls + urls

    def register_user_view(self, request):
        return redirect('/accounts/register/')

    def downline_tree_view(self, request):
        return redirect('/accounts/downline/')

# -----------------------------
# Instantiate Custom AdminSite
# -----------------------------
admin_site = MyAdminSite(name='myadmin')

# Register models to custom admin site
admin_site.register(User, UserAdmin)
admin_site.register(Commission, CommissionAdmin)
admin_site.register(AccountRegisterProxy, AccountRegisterAdmin)
admin_site.register(DownlineProxy, DownlineAdmin)
