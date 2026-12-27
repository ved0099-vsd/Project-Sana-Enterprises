from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("enquiry/", views.enquiry, name="enquiry"),
    path("thanks/", views.thanks, name="thanks"),
    path("products/<int:pk>/", views.product_detail, name="product_detail"),
    path("review/", views.review, name="review"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("dashboard/quote/<int:pk>/", views.quote_pdf, name="quote_pdf"),
    path("dashboard/sale/<int:pk>/", views.invoice_pdf, name="invoice_pdf"),
    path("dashboard/export/", views.export_enquiries, name="export_enquiries"),
]


