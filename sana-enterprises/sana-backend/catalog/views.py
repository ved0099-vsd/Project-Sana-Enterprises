# Create your views here.
from django.shortcuts import render, redirect
from .models import Product
from .forms import EnquiryForm
from django.core.mail import send_mail
from django.db.models import Q
from .models import Product, Project


def home(request):
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")

    products = Product.objects.all()

    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(category__icontains=query)
        )

    if category:
        products = products.filter(category=category)

    categories = Product.objects.order_by(
        "category"
    ).values_list("category", flat=True).distinct()

    return render(request, "catalog/home.html", {
        "products": products,
        "categories": categories,
        "projects": Project.objects.all().order_by("-id"),
        "query": query,
        "selected_category": category,
    })

def enquiry(request):
    if request.method == "POST":
        form = EnquiryForm(request.POST)

        if form.is_valid():
            entry = form.save()

            send_mail(
                subject="New Sana Enterprises Enquiry",
                message=(
                    f"Name: {entry.name}\n"
                    f"Phone: {entry.phone}\n"
                    f"Email: {entry.email}\n"
                    f"Message: {entry.message}"
                ),
                from_email=None,
                recipient_list=["sanaenterprise28@gmail.com"],
                fail_silently=False,
            )

            return redirect("thanks")
    
    else:
        form = EnquiryForm()

    return render(request, "catalog/enquiry.html", {"form": form})


def thanks(request):
    return render(request, "catalog/thanks.html")


