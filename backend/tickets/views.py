
from django.db import transaction

from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Ticket
from .serializers import TicketSerializer
from .permissions import IsOrganizerOrAdmin

from django.http import HttpResponse
from django.shortcuts import get_object_or_404

from reportlab.lib import colors  # type: ignore[reportMissingImports]
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


class MyTicketsView(generics.ListAPIView):
    serializer_class = TicketSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Ticket.objects.filter(
            registration__student=self.request.user
        ).select_related(
            "registration__event"
        )


class TicketDetailView(generics.RetrieveAPIView):
    serializer_class = TicketSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Ticket.objects.filter(
            registration__student=self.request.user
        ).select_related(
            "registration__event"
        )


@api_view(["GET"])
@permission_classes([IsOrganizerOrAdmin])
def verify_ticket(request, ticket_number):
    ticket = Ticket.objects.filter(
        ticket_number=ticket_number
    ).select_related(
        "registration__event",
        "registration__student",
    ).first()

    if ticket is None:
        return Response(
            {
                "valid": False,
                "message": "Ticket not found.",
            },
            status=status.HTTP_404_NOT_FOUND,
        )

    student = ticket.registration.student
    event = ticket.registration.event

    is_valid = ticket.status == "valid"

    return Response({
        "valid": is_valid,
        "ticket_number": ticket.ticket_number,
        "status": ticket.status,
        "event_title": event.title,
        "student_name": student.name or student.email,
        "event_date": event.date,
        "event_venue": event.venue,
        "message": (
            "Ticket is valid."
            if is_valid
            else f"Ticket is {ticket.status}."
        ),
    })


@api_view(["POST"])
@permission_classes([IsOrganizerOrAdmin])
def mark_ticket_used(request, ticket_number):
    with transaction.atomic():
        ticket = (
            Ticket.objects.select_for_update()
            .filter(ticket_number=ticket_number)
            .select_related(
                "registration__event",
                "registration__student",
            )
            .first()
        )

        if ticket is None:
            return Response(
                {
                    "valid": False,
                    "message": "Ticket not found.",
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        if ticket.status == "used":
            return Response(
                {
                    "valid": False,
                    "status": "used",
                    "message": "This ticket has already been used.",
                },
                status=status.HTTP_409_CONFLICT,
            )

        if ticket.status != "valid":
            return Response(
                {
                    "valid": False,
                    "status": ticket.status,
                    "message": f"This ticket is {ticket.status}.",
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        ticket.status = "used"
        ticket.save(update_fields=["status"])

        student = ticket.registration.student
        event = ticket.registration.event

        return Response({
            "valid": True,
            "message": "Ticket verified and marked as used.",
            "ticket_number": ticket.ticket_number,
            "status": ticket.status,
            "event_title": event.title,
            "student_name": student.name or student.email,
        })

def download_ticket_pass(request, ticket_number):
    ticket = get_object_or_404(
        Ticket.objects.select_related(
            "registration__event",
            "registration__student",
        ),
        ticket_number=ticket_number,
    )

    registration = ticket.registration
    student = registration.student
    event = registration.event

    response = HttpResponse(
        content_type="application/pdf"
    )
    response["Content-Disposition"] = (
        f'attachment; filename="EventHub-{ticket.ticket_number}.pdf"'
    )
    response["Cache-Control"] = "no-store"

    pdf = SimpleDocTemplate(
        response,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
    )

    styles = getSampleStyleSheet()
    story = []

    story.append(
        Paragraph(
            "EventHub - Participant Verification Pass",
            styles["Title"],
        )
    )
    story.append(Spacer(1, 8 * mm))

    story.append(
        Paragraph(
            "EVENT INFORMATION",
            styles["Heading2"],
        )
    )

    event_data = [
        ["Event Name", str(event.title)],
        ["Event Date", str(event.date)],
        ["Event Time", str(getattr(event, "time", "Not specified"))],
        ["Venue", str(getattr(event, "venue", "Not specified"))],
        ["Category", str(getattr(event, "category", "College Event"))],
    ]

    story.append(
        Table(
            event_data,
            colWidths=[45 * mm, 115 * mm],
            style=TableStyle([
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EEE7FF")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
                ("PADDING", (0, 0), (-1, -1), 8),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]),
        )
    )

    story.append(Spacer(1, 8 * mm))
    story.append(
        Paragraph(
            "PARTICIPANT INFORMATION",
            styles["Heading2"],
        )
    )

    student_data = [
        ["Participant Name", str(student.name or "Not available")],
        ["Student ID", str(student.student_id or "Not available")],
        ["Department", str(student.department or "Not available")],
        ["Registration Email", str(student.email)],
    ]

    story.append(
        Table(
            student_data,
            colWidths=[45 * mm, 115 * mm],
            style=TableStyle([
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#FCE7F3")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
                ("PADDING", (0, 0), (-1, -1), 8),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]),
        )
    )

    story.append(Spacer(1, 8 * mm))
    story.append(
        Paragraph(
            "TICKET VERIFICATION",
            styles["Heading2"],
        )
    )

    ticket_data = [
        ["Ticket Number", str(ticket.ticket_number)],
        ["Ticket Status", str(ticket.get_status_display())],
        ["Generated At", str(ticket.generated_at)],
    ]

    story.append(
        Table(
            ticket_data,
            colWidths=[45 * mm, 115 * mm],
            style=TableStyle([
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E0F2FE")),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
                ("PADDING", (0, 0), (-1, -1), 8),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]),
        )
    )

    story.append(Spacer(1, 10 * mm))
    story.append(
        Paragraph(
            "This document contains participant and event information. "
            "Confirm the ticket number and current status through "
            "the authorized EventHub verification system before "
            "accepting the participant.",
            styles["BodyText"],
        )
    )

    pdf.build(story)

    return response
