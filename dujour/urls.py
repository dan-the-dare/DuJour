from django.conf.urls import include
from django.urls import re_path
from django.contrib import admin
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.conf.urls.static import static

from dujour.mainsite.views import OrderFormView

urlpatterns = [
    re_path(r'^$', login_required(OrderFormView.as_view()), name='home'),
    re_path(r'^menuadmin/', include('dujour.menuadmin.urls')),
    re_path(r'^orders/', include('dujour.orders.urls')),
    re_path(r'^admin/', admin.site.urls),
    re_path(r'^accounts/', include('allauth.urls')),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
