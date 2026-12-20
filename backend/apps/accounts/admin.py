from django.contrib import admin
from .models import Account, Category, Tag, Transaction, TransactionTag, Attachment


@admin.register(Account)
class AccountAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "account_type", "initial_balance", "is_active", "is_default")
    list_filter = ("account_type", "is_active")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "user", "category_type", "sort_order")
    list_filter = ("category_type",)


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name", "user")


class TransactionTagInline(admin.TabularInline):
    model = TransactionTag
    extra = 0


class AttachmentInline(admin.TabularInline):
    model = Attachment
    extra = 0


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "account", "amount", "transaction_type", "transaction_date")
    list_filter = ("transaction_type", "transaction_date")
    inlines = [TransactionTagInline, AttachmentInline]


@admin.register(Attachment)
class AttachmentAdmin(admin.ModelAdmin):
    list_display = ("id", "transaction", "name", "created_at")
