from django.urls import path
from . import views

urlpatterns = [
    path("accounts/", views.account_list, name="account_list"),
    path("accounts/<int:pk>/", views.account_detail, name="account_detail"),
    path("categories/", views.category_list, name="category_list"),
    path("categories/<int:pk>/", views.category_detail, name="category_detail"),
    path("transactions/", views.transaction_list, name="transaction_list"),
    path("transactions/transfer/", views.transfer, name="transfer"),
    path("transactions/<int:pk>/attachments/", views.transaction_attachments, name="transaction_attachments"),
    path("transactions/<int:pk>/", views.transaction_detail, name="transaction_detail"),
    path("tags/", views.tag_list, name="tag_list"),
]
