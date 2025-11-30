from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.admin.sites import NotRegistered

User = get_user_model()

# Defensive: if some other module already registered User, unregister it first
try:
    admin.site.unregister(User)
except NotRegistered:
    pass

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Custom admin for the project's User model.
    Keeps BaseUserAdmin behaviors but shows fields we care about.
    """
    # If your custom user model doesn't have 'username', this will still work.
    list_display = (
        "id",
        "username" if hasattr(User, "USERNAME_FIELD") and User.USERNAME_FIELD == "username" else "email",
        "email",
        "first_name",
        "last_name",
        "role" if hasattr(User, "role") else "get_role_display",
        "is_staff",
        "is_active",
        "date_joined" if hasattr(User, "date_joined") else None,
    )
    # remove any None that might have been added conditionally
    list_display = tuple(x for x in list_display if x)

    list_filter = ("role", "is_staff", "is_active") if hasattr(User, "role") else ("is_staff", "is_active")
    search_fields = ("email", "first_name", "last_name")
    ordering = ("email",)

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal", {"fields": ("first_name", "last_name")}),
        ("Permissions", {"fields": ("role", "is_active", "is_staff", "is_superuser", "groups", "user_permissions")}) if hasattr(User, "role") else
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
    )

    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": ("email", "password1", "password2")}),
    )

    readonly_fields = tuple(f for f in ("date_joined", "last_login") if hasattr(User, f))
