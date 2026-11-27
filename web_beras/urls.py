from django.contrib import admin
from django.urls import path
from prediksi.views import halaman_utama

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', halaman_utama, name='halaman_utama'),
]
