from django.conf.urls import include
from django.urls import re_path
from django.contrib import admin
from django.contrib.auth.decorators import login_required
from django.views.generic import RedirectView

from dujour.orders.views import GraphicalOrderEntryView, TextOrderEntryView, AutoFillOrderEntryView, \
    HistoryOrderEntryView, CartView, UpdateOrderView, DeleteOrderView, ListOrdersView, \
    GraphicalListRestaurantsView

urlpatterns = [
    re_path(r'^$', login_required(RedirectView.as_view(pattern_name='graphical_list_restaurants'))),
    re_path(r'^graphical/$', login_required(GraphicalListRestaurantsView.as_view()), name='graphical_list_restaurants'),
    re_path(r'^graphical/(?P<restaurant_id>[0-9]+)/$', login_required(GraphicalOrderEntryView.as_view()), name='graphical_place_order'),
    re_path(r'^text/$', login_required(TextOrderEntryView.as_view()), name='text_place_order'),
    re_path(r'^autofill/$', login_required(AutoFillOrderEntryView.as_view()), name='autofill_place_order'),
    re_path(r'^history/$', login_required(HistoryOrderEntryView.as_view()), name='history_place_order'),
    re_path(r'^cart/$', login_required(CartView.as_view()), name='cart'),
    re_path(r'^update/(?P<pk>[0-9]+)/$', login_required(UpdateOrderView.as_view()), name='update_order'),
    re_path(r'^delete/(?P<pk>[0-9]+)/$', login_required(DeleteOrderView.as_view()), name='delete_order'),
    re_path(r'^list/$', login_required(ListOrdersView.as_view()), name='list_orders'),
]
