from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect

def root(request):
    if request.user.is_authenticated:
        return redirect('academics:dashboard')
    return redirect('users:login')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', root, name='root'),
    path('users/', include('users.urls')),
    path('academics/', include('academics.urls')),
    path('analytics/', include('analytics_app.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
