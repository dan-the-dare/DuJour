from django import forms

from dujour.restaurants.models import Menu, MenuItem, MenuItemRegion


def _require_exists(model, pk, label):
    if not model.objects.filter(pk=pk).exists():
        raise forms.ValidationError('Unknown %s.' % label)
    return pk

class CreateItemAndRegionForm(forms.Form):
    menu_id = forms.IntegerField()
    sw_lat = forms.FloatField()
    sw_lng = forms.FloatField()
    ne_lat = forms.FloatField()
    ne_lng = forms.FloatField()
    menu_item_name = forms.CharField(max_length=255)
    menu_item_price = forms.DecimalField()

    def clean_menu_id(self):
        return _require_exists(Menu, self.cleaned_data['menu_id'], 'menu')

    def create_item_and_region(self):
        menu = Menu.objects.get(pk=self.cleaned_data['menu_id'])
        menu_item, menu_item_created = MenuItem.objects.get_or_create(menu=menu, name=self.cleaned_data['menu_item_name'],
                                                                      price=self.cleaned_data['menu_item_price'])
        menu_item_region = MenuItemRegion.objects.create(menu_item=menu_item, sw_lng=self.cleaned_data['sw_lng'],
                                                         sw_lat=self.cleaned_data['sw_lat'], ne_lng=self.cleaned_data['ne_lng'], 
                                                         ne_lat=self.cleaned_data['ne_lat'])
        return menu_item_region.id

class UpdateItemAndRegionForm(forms.Form):
    region_id = forms.IntegerField()
    sw_lat = forms.FloatField()
    sw_lng = forms.FloatField()
    ne_lat = forms.FloatField()
    ne_lng = forms.FloatField()
    menu_item_name = forms.CharField(max_length=255)
    menu_item_price = forms.DecimalField()

    def clean_region_id(self):
        return _require_exists(MenuItemRegion, self.cleaned_data['region_id'], 'region')

    def update_item_and_region(self):
        menu_item_region = MenuItemRegion.objects.get(pk=self.cleaned_data['region_id'])
        menu_item = menu_item_region.menu_item

        menu_item.name = self.cleaned_data['menu_item_name']
        menu_item.price = self.cleaned_data['menu_item_price']
        menu_item.save()

        menu_item_region.sw_lng = self.cleaned_data['sw_lng']
        menu_item_region.sw_lat = self.cleaned_data['sw_lat']
        menu_item_region.ne_lng = self.cleaned_data['ne_lng']
        menu_item_region.ne_lat = self.cleaned_data['ne_lat']
        menu_item_region.save()

class DeleteItemAndRegionForm(forms.Form):
    region_id = forms.IntegerField()

    def clean_region_id(self):
        return _require_exists(MenuItemRegion, self.cleaned_data['region_id'], 'region')

    def delete_item_and_region(self):
        menu_item_region = MenuItemRegion.objects.get(pk=self.cleaned_data['region_id'])
        menu_item = menu_item_region.menu_item
        menu_item_region.delete()
        menu_item.delete()
