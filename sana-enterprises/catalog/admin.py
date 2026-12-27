from django.contrib import admin
from .models import Product, Enquiry, Project, Review, Sale, ProductPhoto


class ProductPhotoInline(admin.TabularInline):
    model = ProductPhoto
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    inlines = [ProductPhotoInline]
    list_display = ("name", "category", "price", "stock", "featured")
    list_filter = ("category",)
    search_fields = ("name", "category")


@admin.register(Enquiry)
class EnquiryAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "kind", "status", "created_at", "follow_up")
    list_filter = ("status", "kind", "created_at")
    search_fields = ("name", "phone")
    list_editable = ("status",)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("name", "rating", "approved", "created_at")
    list_filter = ("approved", "rating")
    list_editable = ("approved",)


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ("product", "quantity", "total", "date")
    list_filter = ("date",)
    date_hierarchy = "date"


admin.site.register(Project)

