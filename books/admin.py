from django.contrib import admin
from .models import Library, Author, Book


@admin.register(Library)
class LibraryAdmin(admin.ModelAdmin):
    list_display = ["name", "address", "phone", "established_date", "created_at"]
    search_fields = ["name", "address"]
    list_filter = ["established_date", "created_at"]


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ["name", "nationality", "library", "birth_date", "created_at"]
    search_fields = ["name", "nationality"]
    list_filter = ["nationality", "library", "created_at"]
    raw_id_fields = ["library"]


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ["title", "author", "isbn", "price", "published_date", "created_at"]
    search_fields = ["title", "isbn", "author__name"]
    list_filter = ["published_date", "created_at"]
    raw_id_fields = ["author"]
