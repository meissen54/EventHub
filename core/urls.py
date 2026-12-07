from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("", views.home, name="home"),

    path("login/", views.login_view, name="login"),
    path("accounts/signup/", views.signup_view, name="signup"),

    path("events/", views.events, name="events"),
   path(
    "event-detail/<int:event_id>/",
    views.event_detail,
    name="event_detail"
),
path("chatbot/", views.chatbot_api, name="chatbot_api"),
  # Dashboard
    path("dashboard/", views.dashboard, name="dashboard"),

    path(
        "organizer/dashboard/",
        views.organizer_dashboard,
        name="organizer_dashboard"
    ),

    path(
        "trainer/dashboard/",
        views.trainer_dashboard,
        name="trainer_dashboard"
    ),

    path(
        "participant/dashboard/",
        views.participant_dashboard,
        name="participant_dashboard"
    ),

    # Organisateur
    path(
        "manage/events/create/",
        views.create_event,
        name="create_event"
    ),

    path(
        "organizer/my-events/",
        views.my_events,
        name="my_events"
    ),

    # Formateur
    path(
        "manage/formations/create/",
        views.formation_create,
        name="formation_create"
    ),

    path(
        "trainer/my-formations/",
        views.my_formations,
        name="my_formations"
    ),

    # Participant
    path(
        "participant/my-registrations/",
        views.my_registrations,
        name="my_registrations"
    ),

    path(
        "participant/register-event/<int:event_id>/",
        views.register_event,
        name="register_event"
    ),

    path(
        "participant/register-formation/<int:formation_id>/",
        views.register_formation,
        name="register_formation"
    ),
    path("profile/", views.profile_view, name="profile"),
path("logout/", views.logout_view, name="logout"),

path(
    "manage-participants/<str:activity_type>/<int:activity_id>/",
    views.manage_participants,
    name="manage_participants"
),

]
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )