from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Usuario
from .models import Tienda


admin.site.register(Tienda)

class UsuarioAdmin(UserAdmin):

    fieldsets = UserAdmin.fieldsets + (
        ('Roles', {
            'fields': ('rol',)
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Roles', {
            'fields': ('rol',)
        }),
    )


admin.site.register(Usuario, UsuarioAdmin)