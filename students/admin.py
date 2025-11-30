from django.contrib import admin
from django.contrib.admin.sites import NotRegistered
from .models import Child


# Defensive unregister (avoids AlreadyRegistered errors)
try:
    admin.site.unregister(Child)
except NotRegistered:
    pass


@admin.register(Child)
class ChildAdmin(admin.ModelAdmin):
    """
    Defensive admin for Child model:
    - Uses safe getters so list_display never references missing fields.
    - Falls back to splitting a single 'name' or 'full_name' field if present.
    """

    # show id plus safe getters for first/last name, age, parent, created_at
    list_display = ("id", "get_first_name", "get_last_name", "get_age", "get_parent", "get_created_at")
    list_filter = ("age", "created_at")  # these will silently be ignored if missing at runtime
    search_fields = ("first_name", "last_name", "parent__email", "parent__first_name")
    ordering = ("-created_at",)

    readonly_fields = ("created_at",)

    # ---------- safe accessors used in list_display ----------
    def get_first_name(self, obj):
        # direct fields
        if hasattr(obj, "first_name") and getattr(obj, "first_name"):
            return getattr(obj, "first_name")
        # a single 'name' or 'full_name' -> split
        for alias in ("name", "full_name"):
            if hasattr(obj, alias):
                val = getattr(obj, alias)
                if val:
                    return str(val).split()[0]
        # fallback
        return "<unknown>"

    get_first_name.short_description = "First name"
    get_first_name.admin_order_field = "first_name"

    def get_last_name(self, obj):
        if hasattr(obj, "last_name") and getattr(obj, "last_name"):
            return getattr(obj, "last_name")
        for alias in ("name", "full_name"):
            if hasattr(obj, alias):
                val = getattr(obj, alias)
                if val:
                    parts = str(val).split()
                    return parts[-1] if len(parts) > 1 else ""
        return ""

    get_last_name.short_description = "Last name"
    get_last_name.admin_order_field = "last_name"

    def get_age(self, obj):
        return getattr(obj, "age", None)
    get_age.short_description = "Age"
    get_age.admin_order_field = "age"

    def get_parent(self, obj):
        # If parent is a FK named 'parent' or 'guardian' etc.
        for fk in ("parent", "guardian", "user"):
            if hasattr(obj, fk):
                val = getattr(obj, fk)
                return val
        return None
    get_parent.short_description = "Parent"

    def get_created_at(self, obj):
        return getattr(obj, "created_at", None)
    get_created_at.short_description = "Created at"
    get_created_at.admin_order_field = "created_at"
