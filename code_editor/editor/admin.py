from django.contrib import admin
from .models import Room, Guest, Document


class RoomAdmin(admin.ModelAdmin):
    pass

class GuestAdmin(admin.ModelAdmin):
    pass

class DocumentAdmin(admin.ModelAdmin):
    pass

admin.site.register(Room, RoomAdmin)
admin.site.register(Guest, GuestAdmin)
admin.site.register(Document, DocumentAdmin)


# Register your models here.
