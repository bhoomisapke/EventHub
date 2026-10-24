
from django.urls import path

from .views import (
    MyTicketsView,
    TicketDetailView,
    verify_ticket,
    mark_ticket_used,
    download_ticket_pass,
)

urlpatterns = [
    path("my/", MyTicketsView.as_view(), name="my-tickets"),
    path("<int:pk>/", TicketDetailView.as_view(), name="ticket-detail"),
    path(
        "pass/<str:ticket_number>/",
        download_ticket_pass,
        name="download-ticket-pass",
    ),
    path(
        "verify/<str:ticket_number>/",
        verify_ticket,
        name="verify-ticket",
    ),
    path(
        "verify/<str:ticket_number>/use/",
        mark_ticket_used,
        name="mark-ticket-used",
    ),
]
