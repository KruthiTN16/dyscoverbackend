from django.contrib import admin
from .models import Child

@admin.register(Child)
class ChildAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "parent", "age", "grade", "school", "created_at")
    search_fields = ("name", "parent__email", "parent__first_name", "parent__last_name")
    list_filter = ("grade",)
    readonly_fields = ("created_at",)
