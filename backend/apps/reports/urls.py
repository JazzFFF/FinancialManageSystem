from django.urls import path
from . import views

urlpatterns = [
    path("reports/dashboard/", views.dashboard, name="reports_dashboard"),
    path("reports/monthly-summary/", views.monthly_summary, name="reports_monthly"),
    path("reports/yearly-summary/", views.yearly_summary, name="reports_yearly"),
    path("reports/category-breakdown/", views.category_breakdown, name="reports_category_breakdown"),
    path("reports/export/excel/", views.export_excel, name="reports_export_excel"),
    path("reports/export/pdf/", views.export_pdf, name="reports_export_pdf"),
]
