from django.conf.urls import include
from django.urls import re_path
from django.contrib import admin
from django.contrib.auth.decorators import login_required

from dujour.menuadmin.views import MenuAdminIndexView, MenuAdminRestaurantView, MenuAdminMenuView, CreateItemAndRegionView, \
	UpdateItemAndRegionView, DeleteItemAndRegionView, LoadRegionView

urlpatterns = [
    re_path(r'^$', login_required(MenuAdminIndexView.as_view()), name='menu_admin_index'),
    re_path(r'^restaurant/(?P<restaurant_id>[0-9]+)/$', login_required(MenuAdminRestaurantView.as_view()), name='menu_admin_restaurant'),
    re_path(r'^menu/(?P<pk>[0-9]+)/$', login_required(MenuAdminMenuView.as_view()), name='menu_admin_menu'),
    re_path(r'^create_item_and_region/$', login_required(CreateItemAndRegionView.as_view()), name='menu_admin_create_item_and_region'),
    re_path(r'^update_item_and_region/$', login_required(UpdateItemAndRegionView.as_view()), name='menu_admin_update_item_and_region'),
    re_path(r'^delete_item_and_region/$', login_required(DeleteItemAndRegionView.as_view()), name='menu_admin_delete_item_and_region'),
    re_path(r'^load_region/$', login_required(LoadRegionView.as_view()), name='menu_admin_load_region'),
]
