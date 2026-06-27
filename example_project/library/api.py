import humanoid_crud as hmc
from rest_framework.permissions import AllowAny  # AllowAny here just for test simplicity
from .models import Author



hmc.register(
    model = Author,
    permissions=[AllowAny], 
    search_fields=['title'], 
    ordering_fields=['name'],
    url='author',
    filterset_fields=['department']
)