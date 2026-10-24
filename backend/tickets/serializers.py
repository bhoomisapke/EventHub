import base64
import importlib
from io import BytesIO
from django.conf import settings
from rest_framework import serializers
from .models import Ticket


class TicketSerializer(serializers.ModelSerializer):

    event_title = serializers.CharField(
        source="registration.event.title",
        read_only=True
    )

    event_date = serializers.DateField(
        source="registration.event.date",
        read_only=True
    )

    event_time = serializers.TimeField(
        source="registration.event.time",
        read_only=True
    )

    event_venue = serializers.CharField(
        source="registration.event.venue",
        read_only=True
    )

    event_category = serializers.CharField(
        source="registration.event.category",
        read_only=True
    )

    event_image = serializers.SerializerMethodField()
    qr_code = serializers.SerializerMethodField()

    class Meta:
        model = Ticket

        fields = [
            "id",
            "ticket_number",
            "status",
            "generated_at",
            "event_title",
            "event_date",
            "event_time",
            "event_venue",
            "event_category",
            "event_image",
            "qr_code",
        ]

        read_only_fields = [
            "id",
            "ticket_number",
            "status",
            "generated_at",
            "event_title",
            "event_date",
            "event_time",
            "event_venue",
            "event_category",
            "event_image",
            "qr_code",
        ]
            
    def get_qr_code(self, obj):
        try:
            qrcode = importlib.import_module("qrcode")
        except ImportError:
            return None

        request = self.context.get("request")

        if request:
            download_url = request.build_absolute_uri(
                f"/api/tickets/pass/{obj.ticket_number}/"
            )
        else:
            base_url = getattr(
                settings,
                "EVENTHUB_BASE_URL",
                "http://127.0.0.1:8000",
            ).rstrip("/")

            download_url = (
                f"{base_url}/api/tickets/pass/"
                f"{obj.ticket_number}/"
            )

        # Keep the rest of your existing QR-generation code below.

        qr = qrcode.QRCode(
            version=1,
            box_size=6,
            border=4,
        )
        qr.add_data(download_url)
        qr.make(fit=True)

        image = qr.make_image(
            fill_color="black",
            back_color="white",
        )

        buffer = BytesIO()
        image.save(buffer, format="PNG")

        encoded = base64.b64encode(
            buffer.getvalue()
        ).decode("ascii")

        return f"data:image/png;base64,{encoded}"


    def get_event_image(self, obj):
        event = obj.registration.event

        if not event.image:
            return None

        try:
            url = event.image.url
        except Exception:
            url = str(event.image)

        request = self.context.get("request")

        if request and url.startswith("/"):
            return request.build_absolute_uri(url)

        return url