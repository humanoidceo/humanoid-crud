"""
HumanoidCRUD — a one-line CRUD registrar built on top of DRF's mixins/generics.

Goal: you should never have to write a Serializer, a ViewSet, or a router.register()
line by hand for the common case. Everything is inferred from the model, with
optional overrides for when you need more control.

Usage (the entire API, in your urls.py, api.py, or apps.py):

    import humanoid_crud
    humanoid_crud.register(Book)

That's it. GET/POST /books/, GET/PUT/PATCH/DELETE /books/<pk>/ all work.

Overrides when you need them:

    humanoid_crud.register(
        Book,
        fields=["title", "author", "price"],   # restrict serializer fields
        read_only_fields=["created_at"],
        permissions=[IsAuthenticatedOrReadOnly],
        search_fields=["title", "author"],
        ordering_fields=["price", "created_at"],
        lookup="slug",                          # use a non-pk field in the URL
        url="library-books",                    # custom URL segment
    )
"""
from __future__ import annotations

from rest_framework import serializers, viewsets, permissions as drf_permissions
from rest_framework.routers import DefaultRouter

# A single shared router. Every call to register() adds to this.
# The project's urls.py just does: urlpatterns += humanoid_crud.urls
router = DefaultRouter()

# Keep track of what's registered, mostly useful for introspection/debugging.
_registry: dict[str, dict] = {}


def _default_url_name(model) -> str:
    """books, not book — DRF routers expect a plural-ish URL segment."""
    name = model._meta.model_name  # e.g. "book"
    return name if name.endswith("s") else f"{name}s"


def _make_serializer(model, *, fields=None, read_only_fields=None, extra_kwargs=None):
    """Build a ModelSerializer class on the fly. This is the auto-inferred part."""
    meta_attrs = {
        "model": model,
        "fields": fields or "__all__",
    }
    if read_only_fields:
        meta_attrs["read_only_fields"] = read_only_fields
    if extra_kwargs:
        meta_attrs["extra_kwargs"] = extra_kwargs

    Meta = type("Meta", (), meta_attrs)
    serializer_cls = type(
        f"{model.__name__}AutoSerializer",
        (serializers.ModelSerializer,),
        {"Meta": Meta},
    )
    return serializer_cls


def _make_viewset(
    model,
    serializer_cls,
    *,
    queryset=None,
    permissions=None,
    search_fields=None,
    ordering_fields=None,
    filterset_fields=None,
    lookup="pk",
):
    """Build a ModelViewSet — this is the part that replaces hand-stacked mixins."""
    from rest_framework import filters as drf_filters

    attrs = {
        "queryset": queryset if queryset is not None else model.objects.all(),
        "serializer_class": serializer_cls,
        "lookup_field": lookup,
        "permission_classes": permissions or [drf_permissions.AllowAny],
    }

    filter_backends = []

    if search_fields:
        attrs["search_fields"] = search_fields
        filter_backends.append(drf_filters.SearchFilter)
    if ordering_fields:
        attrs["ordering_fields"] = ordering_fields
        filter_backends.append(drf_filters.OrderingFilter)
    if filterset_fields:
        # django-filter is an optional dependency — only import if actually used.
        try:
            from django_filters.rest_framework import DjangoFilterBackend
        except ImportError as exc:
            raise ImportError(
                "filterset_fields requires django-filter. "
                "Install it with: pip install django-filter"
            ) from exc
        attrs["filterset_fields"] = filterset_fields
        filter_backends.append(DjangoFilterBackend)

    if filter_backends:
        attrs["filter_backends"] = filter_backends

    viewset_cls = type(
        f"{model.__name__}AutoViewSet",
        (viewsets.ModelViewSet,),
        attrs,
    )
    return viewset_cls


def register(
    model,
    *,
    fields=None,
    read_only_fields=None,
    extra_kwargs=None,
    queryset=None,
    permissions=None,
    search_fields=None,
    ordering_fields=None,
    filterset_fields=None,
    lookup="pk",
    url=None,
    serializer_class=None,
    viewset_class=None,
):
    """
    Register full CRUD for `model` in one call.

    Required:
        model: a Django model class.

    Everything else is optional. If you don't pass anything, you get a
    sensible default: all fields exposed, AllowAny permissions, pk lookup,
    URL inferred from the model name.

    Escape hatches:
        serializer_class / viewset_class: pass your own hand-written class
        if auto-inference isn't enough for this one model. HumanoidCRUD will
        still handle the router registration for you.
    """
    url_name = url or _default_url_name(model)

    serializer_cls = serializer_class or _make_serializer(
        model,
        fields=fields,
        read_only_fields=read_only_fields,
        extra_kwargs=extra_kwargs,
    )

    viewset_cls = viewset_class or _make_viewset(
        model,
        serializer_cls,
        queryset=queryset,
        permissions=permissions,
        search_fields=search_fields,
        ordering_fields=ordering_fields,
        filterset_fields=filterset_fields,
        lookup=lookup,
    )

    router.register(url_name, viewset_cls, basename=url_name)

    _registry[url_name] = {
        "model": model,
        "serializer": serializer_cls,
        "viewset": viewset_cls,
    }

    return viewset_cls  # handy if caller wants to extend it further
