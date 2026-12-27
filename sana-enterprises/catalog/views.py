import csv
import logging
from django.contrib.admin.views.decorators import staff_member_required
from django.core.mail import send_mail
from django.db.models import Q, Sum
from django.db.models.functions import TruncMonth
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.views.decorators.http import require_http_methods
from .models import Product, Enquiry, Project, Review, Sale
from .forms import EnquiryForm, ReviewForm

logger = logging.getLogger(__name__)


def home(request):
    query = request.GET.get("q", "").strip()
    category = request.GET.get("category", "")
    sort = request.GET.get("sort", "name")
    order = {"name": "name", "price": "price", "-price": "-price"}.get(sort, "name")
    products = Product.objects.all().order_by(order)
    if query:
        products = products.filter(Q(name__icontains=query) | Q(category__icontains=query))
    if category:
        products = products.filter(category=category)
    categories = Product.objects.order_by("category").values_list("category", flat=True).distinct()
    return render(request, "catalog/home.html", {
        "products": products, "categories": categories, "query": query,
        "selected_category": category,
        "sort": sort,
        "featured": Product.objects.filter(featured=True)[:12],
        "projects": Project.objects.order_by("-id"),
        "reviews": Review.objects.filter(approved=True).order_by("-created_at"),
    })


@require_http_methods(["GET", "POST"])
def enquiry(request):
    initial = {}
    if request.GET.get("kind") == "quote":
        initial["kind"] = "quote"
    product_id = request.GET.get("product", "")
    if product_id.isdigit() and Product.objects.filter(pk=product_id).exists():
        initial["product"] = product_id
    form = EnquiryForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        entry = form.save()
        try:
            send_mail(
                "New Sana Enterprises enquiry",
                f"Name: {entry.name}\nPhone: {entry.phone}\nEmail: {entry.email}\n"
                f"Type: {entry.get_kind_display()}\nMessage: {entry.message}",
                None, ["sanaenterprise28@gmail.com"], fail_silently=False,
            )
        except Exception:
            logger.error("Notification failed for enquiry %s", entry.pk)
        return redirect("thanks")
    return render(request, "catalog/enquiry.html", {"form": form})


def thanks(request):
    return render(request, "catalog/thanks.html")


@require_http_methods(["GET", "POST"])
def review(request):
    form = ReviewForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("thanks")
    return render(request, "catalog/review.html", {"form": form})


@staff_member_required
def dashboard(request):
    months = Sale.objects.order_by("date").annotate(month=TruncMonth("date")).values("month").annotate(
        revenue=Sum("total"), units=Sum("quantity")
    ).order_by("-month")
    return render(request, "catalog/dashboard.html", {
        "months": months, "enquiry_count": Enquiry.objects.count(),
        "new_count": Enquiry.objects.filter(status="new").count(),
        "products": Product.objects.all(),
        "enquiries": Enquiry.objects.select_related("product").order_by("-created_at")[:50],
        "history": Enquiry.objects.filter(phone__icontains=request.GET["phone"]).order_by("-created_at") if request.GET.get("phone") else [],
        "phone_query": request.GET.get("phone", ""),
        "sales": Sale.objects.select_related("product").order_by("-date")[:50],
        "followups": Enquiry.objects.filter(follow_up__isnull=False).exclude(status="completed").order_by("follow_up"),
        "low_stock": Product.objects.filter(stock__lte=5),
    })


def csv_cell(value):
    text = str(value or "")
    return "'" + text if text.lstrip().startswith(("=", "+", "-", "@")) else text


@staff_member_required
def export_enquiries(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="enquiries.csv"'
    response.write("\ufeff")
    writer = csv.writer(response)
    writer.writerow(["Name", "Phone", "Email", "Message", "Status", "Type", "Date"])
    for e in Enquiry.objects.order_by("-created_at"):
        writer.writerow([csv_cell(v) for v in (
            e.name, e.phone, e.email, e.message, e.get_status_display(),
            e.get_kind_display(), e.created_at.isoformat()
        )])
    return response


from django.shortcuts import get_object_or_404

def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)
    return render(request, "catalog/product.html", {
        "product": product,
        "related": Product.objects.filter(category=product.category).exclude(pk=pk)[:4],
    })


@staff_member_required
def quote_pdf(request, pk):
    from io import BytesIO
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4
    entry = get_object_or_404(Enquiry, pk=pk)
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    pdf.setTitle(f"Sana quote {entry.pk}")
    pdf.setFont("Helvetica-Bold", 19)
    pdf.drawString(45, height - 55, "Sana Enterprises - Quotation")
    pdf.setFont("Helvetica", 11)
    lines = [
        f"Quote reference: {entry.pk}",
        f"Customer: {entry.name}",
        f"Phone: {entry.phone}",
        f"Product: {entry.product.name if entry.product else 'To be confirmed'}",
        f"Quantity: {entry.quantity}",
    ]
    if entry.product and entry.product.final_price is not None:
        lines += [
            f"Unit price: INR {entry.product.final_price}",
            f"Estimated total: INR {entry.product.final_price * entry.quantity}",
        ]
    else:
        lines.append("Price: To be confirmed")
    lines += ["Estimate only. Final price and availability to be confirmed.",
              "Contact: 99233 24850", "sanaenterprise28@gmail.com"]
    y = height - 95
    for line in lines:
        pdf.drawString(45, y, line[:95])
        y -= 24
    pdf.save()
    response = HttpResponse(buffer.getvalue(), content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="quote-{entry.pk}.pdf"'
    return response


@staff_member_required
def invoice_pdf(request, pk):
    from io import BytesIO
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4
    sale = get_object_or_404(Sale, pk=pk)
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    pdf.setFont("Helvetica-Bold", 19)
    pdf.drawString(45, 780, "Sana Enterprises - Sales record")
    pdf.setFont("Helvetica", 11)
    lines = [f"Record: {sale.pk}", f"Date: {sale.date}",
             f"Product: {sale.product.name}", f"Quantity: {sale.quantity}",
             f"Total: INR {sale.total}", "Contact: 99233 24850"]
    for i, line in enumerate(lines):
        pdf.drawString(45, 740 - 24 * i, line[:95])
    pdf.save()
    response = HttpResponse(buffer.getvalue(), content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="sale-{sale.pk}.pdf"'
    return response
