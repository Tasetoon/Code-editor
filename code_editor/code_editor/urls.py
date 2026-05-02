"""
URL configuration for code_editor project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from django.contrib import admin
from django.urls import path, include
from editor import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index_page),
    path('room/<str:room_id>/', views.room_view, name='room_view'),
    path('rooms_list', views.rooms_list, name='rooms_list'),
    path('create-room/', views.create_room, name='create_room'),
    path('delete_room/<int:room_id>', views.delete_room, name='delete_room'),
    path('save-document/', views.save_document, name='save_document'),
    path('download/<int:room_id>/<str:format>/', views.download_code_document, name='download_code_document'),
    path('users/register/', views.register_view, name='register'),
    path("logout/", views.logout_view, name="logout"),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("about/", views.about_view, name="about"),
    path('api/', include('api.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_URL)
else:
    pass