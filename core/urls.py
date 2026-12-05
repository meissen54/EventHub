from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),

    path("login/", views.login_view, name="login"),
    path("accounts/signup/", views.signup_view, name="signup"),

    path("events/", views.events, name="events"),
    path("event-detail/", views.event_detail, name="event_detail"),

    path(
        "manage/events/create/",
        views.create_event,
        name="create_event"
    ),
 path(
    'manage/formations/create/',
    views.formation_create,
    name='formation_create'
),
]