from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from catalog.views import home
from catalog.views import enquiry, thanks

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home, name="home"),
    path("enquiry/", enquiry, name="enquiry"),
    path("thanks/", thanks, name="thanks")
]

urlpatterns += static(
    settings.MEDIA_URL,
    document_root=settings.MEDIA_ROOT
)
