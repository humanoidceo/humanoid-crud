from django.contrib import admin
from django.urls import path

from library import api  # running this import triggers humanoid_crud.register() calls
import humanoid_crud

urlpatterns = [
    path('admin/', admin.site.urls),
] + humanoid_crud.urls
