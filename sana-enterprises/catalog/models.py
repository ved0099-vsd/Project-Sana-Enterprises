from decimal import Decimal
from django.core.validators import MaxValueValidator
from django.db import models
from django.utils import timezone


class Product(models.Model):
    name = models.CharField(max_length=200)
    category = models.CharField(max_length=100)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    image = models.ImageField(upload_to="products/", blank=True, null=True)
    stock = models.PositiveIntegerField(default=0)
    featured = models.BooleanField(default=False)
    bestseller = models.BooleanField(default=False)
    discount = models.PositiveSmallIntegerField(default=0, validators=[MaxValueValidator(100)], help_text="Percentage off, from 0 to 100.")

    @property
    def final_price(self):
        if self.price is None:
            return None
        return (self.price * (100 - self.discount) / 100).quantize(Decimal("0.01"))

    def __str__(self):
        return self.name


class Enquiry(models.Model):
    STATUS_CHOICES = [
        ("new", "New"),
        ("contacted", "Contacted"),
        ("completed", "Completed"),
    ]
    KIND_CHOICES = [("enquiry", "Enquiry"), ("quote", "Quote request")]
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    kind = models.CharField(max_length=20, choices=KIND_CHOICES, default="enquiry")
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    follow_up = models.DateField(null=True, blank=True)

    def __str__(self):
        return self.name


class Project(models.Model):
    title = models.CharField(max_length=200)
    location = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="projects/")

    def __str__(self):
        return self.title


class Review(models.Model):
    name = models.CharField(max_length=100)
    rating = models.PositiveSmallIntegerField(choices=[(n, str(n)) for n in range(1, 6)])
    comment = models.TextField(max_length=1000)
    approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Sale(models.Model):
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    total = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField(default=timezone.localdate)

    def __str__(self):
        return f"{self.product} - {self.date}"



class ProductPhoto(models.Model):
    product = models.ForeignKey(Product, related_name="photos", on_delete=models.CASCADE)
    image = models.ImageField(upload_to="product-gallery/")
    caption = models.CharField(max_length=150, blank=True)

    def __str__(self):
        return self.caption or self.product.name
