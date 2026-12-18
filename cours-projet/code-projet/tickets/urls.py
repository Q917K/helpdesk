from django.urls import path
from . import views
from django.views.generic import RedirectView
urlpatterns = [
    path("", views.TicketListView.as_view(), name="ticket_list"),
    path("new/", views.TicketCreateView.as_view(), name="ticket_create"),
    path("<int:pk>/", views.TicketDetailView.as_view(), name="ticket_detail"),
    path("<int:pk>/message/", views.add_message, name="ticket_add_message"),
    path("<int:pk>/status/", views.change_status, name="ticket_change_status"),
    path("", RedirectView.as_view(pattern_name="ticket_list")),
]


