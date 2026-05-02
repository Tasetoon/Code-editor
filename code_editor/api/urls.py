from django.urls import path
from . import views
from .views import DocumentView, PingView, GuestView

urlpatterns = [
    path('ping/', PingView.as_view(), name='api-ping'),
    path('get_document/<str:room_id>/',DocumentView.as_view(), name='get_document'),
    path('save_document/', DocumentView.as_view(), name='save_document'),
    path('get_guests/<int:room_id>/',GuestView.as_view(), name='get_guests'),
    path('add_guest/', GuestView.as_view(), name='add_guest'),
    path('update_position/<str:name>/', GuestView.as_view(), name='update_position'),
    path('delete_guest/<str:name>/', GuestView.as_view(), name='delete_guest'),

]