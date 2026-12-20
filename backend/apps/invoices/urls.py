from django.urls import path
from . import views

urlpatterns = [
    path("invoices/", views.invoice_list, name="invoice_list"),
    path("invoices/ocr/", views.invoice_ocr_placeholder, name="invoice_ocr"),  # I-4 预留，固定路径在动态前
    path("invoices/<int:pk>/", views.invoice_detail, name="invoice_detail"),
]
