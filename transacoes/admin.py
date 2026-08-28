from django.contrib import admin

from .models import Transacao


@admin.register(Transacao)
class TransacaoAdmin(admin.ModelAdmin):
    list_display = ('descricao', 'valor', 'tipo', 'data')
    list_filter = ('tipo', 'data')
    search_fields = ('descricao',)
    date_hierarchy = 'data'
