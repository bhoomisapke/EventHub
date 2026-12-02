
import React, { useEffect, useState } from "react";
import {
  Search,
  CalendarDays,
  MapPin,
  Pencil,
  Trash2,
  Eye,
  Plus,
  X,
  AlertTriangle,
  CheckCircle,
  XCircle,
} from "lucide-react";
import { useNavigate } from "react-router-dom";
import "./AdminEvents.css";

function AdminEvents() {
  const navigate = useNavigate();

  const [search, setSearch] = useState("");
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Custom delete modal and notification states
  const [selectedEvent, setSelectedEvent] = useState(null);
  const [deleting, setDeleting] = useState(false);
  const [notification, setNotification] = useState(null);

  // Fetch events
  useEffect(() => {
    const fetchEvents = async () => {
      try {
        const response = await fetch(
          "http://127.0.0.1:8000/api/admin/events/"
        );

        if (!response.ok) {
          throw new Error(`Failed to load events (${response.status})`);
        }

        const data = await response.json();
        setEvents(data.events || []);
        setError("");
      } catch (err) {
        console.error("Events API error:", err);
        setError("Unable to load events from database.");
      } finally {
        setLoading(false);
      }
    };

    fetchEvents();
  }, []);

  // Show custom notification
  const showNotification = (type, title, message) => {
    setNotification({ type, title, message });
  };

  // Open custom confirmation modal
  const openDeleteModal = (event) => {
    setSelectedEvent(event);
  };

  // Close custom confirmation modal
  const closeDeleteModal = () => {
    if (deleting) return;
    setSelectedEvent(null);
  };

  // Delete event after user confirms
  const confirmDelete = async () => {
    if (!selectedEvent || deleting) return;

    const eventToDelete = selectedEvent;
    setDeleting(true);

    try {
      const response = await fetch(
        `http://127.0.0.1:8000/api/admin/events/${eventToDelete.id}/delete/`,
        {
          method: "DELETE",
        }
      );

      const data = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(
          data.detail ||
            data.message ||
            `Failed to delete event (${response.status})`
        );
      }

      // Remove the deleted event from the current list
      setEvents((previousEvents) =>
        previousEvents.filter(
          (event) => String(event.id) !== String(eventToDelete.id)
        )
      );

      setSelectedEvent(null);

      showNotification(
        "success",
        "Event Deleted",
        `"${eventToDelete.title}" was deleted successfully.`
      );
    } catch (err) {
      console.error("Delete event error:", err);

      showNotification(
        "error",
        "Delete Failed",
        err.message || "Unable to delete this event. Please try again."
      );
    } finally {
      setDeleting(false);
    }
  };

  // Search events
  const filteredEvents = events.filter((event) => {
    const value = search.toLowerCase();

    return (
      (event.title || "").toLowerCase().includes(value) ||
      (event.organizer || "").toLowerCase().includes(value) ||
      (event.location || "").toLowerCase().includes(value) ||
      (event.category || "").toLowerCase().includes(value)
    );
  });

  // Event status
  const getEventStatus = (status) => {
    if (status === "published") return "Published";
    if (status === "draft") return "Draft";
    if (status === "cancelled") return "Cancelled";
    return status || "Unknown";
  };

  if (loading) {
    return (
      <div className="admin-events-page">
        <div className="admin-dashboard-loading">
          Loading events...
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="admin-events-page">
        <div className="admin-dashboard-error">{error}</div>
      </div>
    );
  }

  return (
    <div className="admin-events-page">
      {/* HEADER */}
      <section className="admin-events-header">
        <div className="admin-events-heading">
          <span className="admin-events-eyebrow">
            EVENT MANAGEMENT
          </span>

          <h1>Events</h1>

          <p>
            View and manage all events created on the
            EventHub platform.
          </p>
        </div>

        <div className="admin-events-total-card">
          <div className="admin-events-total-icon">
            <CalendarDays size={23} />
          </div>

          <div>
            <strong>{events.length}</strong>
            <span>Total Events</span>
          </div>
        </div>
      </section>

      {/* SEARCH + CREATE */}
      <section className="admin-events-toolbar">
        <div className="admin-events-search">
          <Search size={21} />

          <input
            type="text"
            placeholder="Search event, organizer or location..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>

        <button
          type="button"
          className="admin-create-event-btn"
          onClick={() => navigate("/organizer/create-event")}
        >
          <Plus size={18} />
          Create Event
        </button>
      </section>

      {/* EVENTS PANEL */}
      <section className="admin-events-panel">
        <div className="admin-events-panel-header">
          <div>
            <span className="admin-events-panel-label">
              EVENT MANAGEMENT
            </span>

            <h2>All Events</h2>

            <p>Showing {filteredEvents.length} events</p>
          </div>

          <div className="admin-events-panel-icon">
            <CalendarDays size={21} />
          </div>
        </div>

        {/* EVENT GRID */}
        <div className="admin-events-grid">
          {filteredEvents.length > 0 ? (
            filteredEvents.map((event) => (
              <article className="admin-event-card" key={event.id}>
                {/* EVENT IMAGE */}
                <div className="admin-event-image">
                  {event.image ? (
                    <img src={event.image} alt={event.title} />
                  ) : (
                    <>
                      <CalendarDays size={43} />
                      <span>No Event Image</span>
                    </>
                  )}
                </div>

                {/* EVENT CONTENT */}
                <div className="admin-event-content">
                  <div className="admin-event-top">
                    <span
                      className={`admin-event-status ${
                        event.status === "published"
                          ? "event-upcoming"
                          : event.status === "cancelled"
                          ? "event-completed"
                          : ""
                      }`}
                    >
                      {getEventStatus(event.status)}
                    </span>

                    <span className="admin-event-id">
                      #{event.id}
                    </span>
                  </div>

                  <h3>{event.title}</h3>

                  <p className="admin-event-organizer">
                    {event.organizer || "Unknown Organizer"}
                  </p>

                  <div className="admin-event-details">
                    <div>
                      <CalendarDays size={15} />
                      <span>{event.date || "Date not available"}</span>
                    </div>

                    <div>
                      <MapPin size={15} />
                      <span>
                        {event.location || "Location not available"}
                      </span>
                    </div>
                  </div>

                  <div className="admin-event-footer">
                    <div className="admin-participant-count">
                      <strong>{event.participants ?? 0}</strong>
                      <span>Participants</span>
                    </div>

                    <div className="admin-event-actions">
                      {/* VIEW EVENT */}
                      <button
                        type="button"
                        className="admin-event-action view"
                        title="View Event"
                        onClick={() => navigate(`/event/${event.id}`)}
                      >
                        <Eye size={16} />
                      </button>

                      {/* EDIT EVENT */}
                      <button
                        type="button"
                        className="admin-event-action edit"
                        title="Edit Event"
                        onClick={() =>
                          navigate(`/organizer/events/${event.id}/edit`)
                        }
                      >
                        <Pencil size={16} />
                      </button>

                      {/* DELETE EVENT */}
                      <button
                        type="button"
                        className="admin-event-action delete"
                        title="Delete Event"
                        onClick={() => openDeleteModal(event)}
                      >
                        <Trash2 size={16} />
                      </button>
                    </div>
                  </div>
                </div>
              </article>
            ))
          ) : (
            <div className="admin-no-events">
              <CalendarDays size={44} />

              <h3>No Events Found</h3>

              <p>
                {search
                  ? "Try searching with a different keyword."
                  : "There are no events in the database yet."}
              </p>
            </div>
          )}
        </div>
      </section>

      {/* CUSTOM DELETE CONFIRMATION MODAL */}
      {selectedEvent && (
        <div
          className="admin-delete-overlay"
          onClick={(e) => {
            if (e.target === e.currentTarget) {
              closeDeleteModal();
            }
          }}
        >
          <div
            className="admin-delete-modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="admin-delete-title"
          >
            <div className="admin-delete-icon">
              <AlertTriangle size={28} />
            </div>

            <h2 id="admin-delete-title">Delete Event?</h2>

            <p>
              Are you sure you want to delete{" "}
              <strong>{selectedEvent.title}</strong>? This action cannot
              be undone.
            </p>

            <div className="admin-delete-modal-actions">
              <button
                type="button"
                className="admin-delete-cancel"
                onClick={closeDeleteModal}
                disabled={deleting}
              >
                Cancel
              </button>

              <button
                type="button"
                className="admin-delete-confirm"
                onClick={confirmDelete}
                disabled={deleting}
              >
                {deleting ? "Deleting..." : "Yes, Delete"}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* CUSTOM SUCCESS / ERROR NOTIFICATION */}
      {notification && (
        <div
          className={`admin-event-notification ${notification.type}`}
          role="status"
          aria-live="polite"
        >
          <div className="admin-event-notification-icon">
            {notification.type === "success" ? (
              <CheckCircle size={21} />
            ) : (
              <XCircle size={21} />
            )}
          </div>

          <div className="admin-event-notification-content">
            <strong>{notification.title}</strong>
            <p>{notification.message}</p>
          </div>

          <button
            type="button"
            className="admin-event-notification-close"
            aria-label="Close notification"
            onClick={() => setNotification(null)}
          >
            <X size={17} />
          </button>
        </div>
      )}
    </div>
  );
}

export default AdminEvents;
