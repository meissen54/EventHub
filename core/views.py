from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count
from functools import wraps
from .models import Profile
from .models import Event, Formation, Registration, Enrollment
from .forms import EventForm, FormationForm
from django.utils import timezone


# =========================
# PAGE D'ACCUEIL
# =========================
def home(request):
    evenements = [
        {
            "titre": "Conférence Tech & Innovation",
            "categorie": "Technologie",
            "date": "24 octobre 2026",
            "lieu": "Tunis, Tunisie",
            "prix": "Gratuit",
            "image": "https://images.unsplash.com/photo-1540575467063-178a50c2df87?auto=format&fit=crop&w=900&q=80",
        },
        {
            "titre": "Atelier créatif",
            "categorie": "Art & Culture",
            "date": "28 octobre 2026",
            "lieu": "Sousse, Tunisie",
            "prix": "20 DT",
            "image": "https://images.unsplash.com/photo-1513364776144-60967b0f800f?auto=format&fit=crop&w=900&q=80",
        },
        {
            "titre": "Rencontre des entrepreneurs",
            "categorie": "Business",
            "date": "2 novembre 2026",
            "lieu": "Sfax, Tunisie",
            "prix": "Gratuit",
            "image": "https://images.unsplash.com/photo-1511795409834-ef04bbd61622?auto=format&fit=crop&w=900&q=80",
        },
    ]

    recherche = request.GET.get("q", "").strip()
    lieu_recherche = request.GET.get("lieu", "").strip()

    evenements = [
        evenement
        for evenement in evenements
        if (
            not recherche
            or recherche.casefold() in evenement["titre"].casefold()
            or recherche.casefold() in evenement["categorie"].casefold()
            or recherche.casefold() in evenement["lieu"].casefold()
        )
        and (
            not lieu_recherche
            or lieu_recherche.casefold() in evenement["lieu"].casefold()
        )
    ]

    contexte = {
        "evenements": evenements,
        "recherche": recherche,
        "lieu_recherche": lieu_recherche,
    }

    return render(request, "core/home.html", contexte)


# =====================================================
# PAGE ORGANISATEUR — CRÉATION D'UN ÉVÉNEMENT
# =====================================================
def create_event(request):
    if request.method == "POST":
        form = EventForm(request.POST)
        if form.is_valid():
            event = form.save(commit=False)
            event.organizer = request.user
            event.save()
            messages.success(request, "L'événement a été créé avec succès.")
            return redirect("home")
    else:
        form = EventForm()

    return render(request, "core/event_create.html", {"form": form})


def formation_create(request):
    return render(request, 'core/formation_create.html')
# =========================
# CONNEXION
# =========================

def login_view(request):
    error = ""

    if request.method == "POST":
        identifier = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        # Rechercher le compte par nom d'utilisateur ou e-mail
        user_obj = User.objects.filter(
            email__iexact=identifier
        ).first()

        if user_obj is None:
            user_obj = User.objects.filter(
                username=identifier
            ).first()

        if user_obj:
            user = authenticate(
                request,
                username=user_obj.username,
                password=password
            )
        else:
            user = None

        if user is not None:
            login(request, user)
            return redirect("dashboard")

        error = "Nom d'utilisateur, e-mail ou mot de passe incorrect."

    return render(request, "core/login.html", {"error": error})


# =========================
# INSCRIPTION
# =========================

def signup_view(request):
    form = UserCreationForm(request.POST or None)

    email = ""
    email_error = ""
    role_error = ""
    selected_role = ""

    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        selected_role = request.POST.get("role", "").strip()

        # Vérifier l'adresse e-mail
        if not email:
            email_error = "Veuillez saisir votre adresse e-mail."
        else:
            try:
                validate_email(email)
                if User.objects.filter(email__iexact=email).exists():
                    email_error = "Cette adresse e-mail est déjà utilisée."
            except ValidationError:
                email_error = "Veuillez saisir une adresse e-mail valide."

        # Vérifier le rôle
        if selected_role not in [
            "participant",
            "organizer",
            "trainer"
        ]:
            role_error = "Veuillez choisir un type de compte valide."

        # Créer le compte et son profil
        if form.is_valid() and not email_error and not role_error:
            user = form.save(commit=False)
            user.email = email
            user.save()

            Profile.objects.create(
                user=user,
                role=selected_role
            )

            # Connecter automatiquement l'utilisateur
            login(request, user)

            return redirect("dashboard")

    contexte = {
        "form": form,
        "email": email,
        "email_error": email_error,
        "role_error": role_error,
        "selected_role": selected_role,
    }

    return render(request, "core/signup.html", contexte)


# =========================
# PAGE ÉVÉNEMENTS
# =========================
def events(request):
    return render(request, "core/events.html")


# =========================
# PAGE DÉTAIL D'UN ÉVÉNEMENT
# =========================
def event_detail(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    return render(request, 'core/event_detail.html', {
        'event': event
    })

    # Vérifier le rôle de l'utilisateur
def role_required(role):

    def decorator(view_func):

        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):

            profile = get_object_or_404(
                Profile,
                user=request.user
            )

            if profile.role != role:
                messages.error(
                    request,
                    "Vous n'avez pas accès à cette page."
                )
                return redirect("dashboard")

            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


# Redirection selon le rôle
@login_required
def dashboard(request):

    profile = get_object_or_404(
        Profile,
        user=request.user
    )

    if profile.role == "organizer":
        return redirect("organizer_dashboard")

    elif profile.role == "trainer":
        return redirect("trainer_dashboard")

    elif profile.role == "participant":
        return redirect("participant_dashboard")

    return redirect("home")


# DASHBOARD ORGANISATEUR
@role_required("organizer")
def organizer_dashboard(request):

    events = Event.objects.filter(
        organizer=request.user
    )

    context = {
        "total_events": events.count(),

        "total_participants": Registration.objects.filter(
            event__organizer=request.user,
            status="confirmed"
        ).values("participant").distinct().count(),

        "upcoming_events": events.filter(
            date__gte=timezone.now()
        ).order_by("date")[:5],

        "events": events.order_by("-created_at")[:5],

        # AJOUTER CES DEUX LIGNES
        "dashboard_url": "organizer_dashboard",
        "dashboard_role": "Organisateur",
    }

    return render(
        request,
        "core/organizer_dashboard.html",
        context
    )

# DASHBOARD FORMATEUR

@role_required("trainer")
def trainer_dashboard(request):

    formations = Formation.objects.filter(
        trainer=request.user
    )

    context = {
        "total_formations": formations.count(),

        "total_students": Enrollment.objects.filter(
            formation__trainer=request.user,
            status="confirmed"
        ).values("participant").distinct().count(),

        "formations": formations.order_by("-created_at")[:5],

        # AJOUTER CES DEUX LIGNES
        "dashboard_url": "trainer_dashboard",
        "dashboard_role": "Formateur",
    }

    return render(
        request,
        "core/trainer_dashboard.html",
        context
    )


# DASHBOARD PARTICIPANT

@role_required("participant")
def participant_dashboard(request):

    registered_events = Registration.objects.filter(
        participant=request.user,
        status="confirmed"
    ).select_related("event")

    registered_formations = Enrollment.objects.filter(
        participant=request.user,
        status="confirmed"
    ).select_related("formation")

    context = {
        "total_events": registered_events.count(),

        "total_formations": registered_formations.count(),

        "events": Event.objects.order_by("date")[:6],

        "formations": Formation.objects.order_by("date")[:6],

        "registered_events": registered_events[:5],

        "registered_formations": registered_formations[:5],

        # AJOUTER CES DEUX LIGNES
        "dashboard_url": "participant_dashboard",
        "dashboard_role": "Participant",
    }

    return render(
        request,
        "core/participant_dashboard.html",
        context
    )


# CREATION D'UN EVENEMENT
@role_required("organizer")
def create_event(request):

    if request.method == "POST":
        form = EventForm(request.POST)

        if form.is_valid():
            event = form.save(commit=False)
            event.organizer = request.user
            event.save()

            messages.success(
                request,
                "Votre événement a été créé."
            )

            return redirect("organizer_dashboard")

    else:
        form = EventForm()

    return render(
        request,
        "core/event_create.html",
        {"form": form}
    )


# CREATION D'UNE FORMATION
@role_required("trainer")
def formation_create(request):

    if request.method == "POST":
        form = FormationForm(request.POST)

        if form.is_valid():
            formation = form.save(commit=False)
            formation.trainer = request.user
            formation.save()

            messages.success(
                request,
                "Votre formation a été créée."
            )

            return redirect("trainer_dashboard")

    else:
        form = FormationForm()

    return render(
        request,
        "core/formation_create.html",
        {"form": form}
    )


@login_required
def manage_participants(request, activity_type, activity_id):

    profile = get_object_or_404(Profile, user=request.user)

    if activity_type == "event" and profile.role == "organizer":

        activity = get_object_or_404(
            Event,
            id=activity_id,
            organizer=request.user
        )

        participants = Registration.objects.filter(
            event=activity,
            status="confirmed"
        ).select_related("participant")

    elif activity_type == "formation" and profile.role == "trainer":

        activity = get_object_or_404(
            Formation,
            id=activity_id,
            trainer=request.user
        )

        participants = Enrollment.objects.filter(
            formation=activity,
            status="confirmed"
        ).select_related("participant")

    else:
        messages.error(request, "Accès non autorisé.")
        return redirect("dashboard")

    return render(
        request,
        "core/manage_participants.html",
        {
            "activity": activity,
            "participants": participants,
            "dashboard_url": (
                "organizer_dashboard"
                if profile.role == "organizer"
                else "trainer_dashboard"
            ),
            "dashboard_role": (
                "Organisateur"
                if profile.role == "organizer"
                else "Formateur"
            )
        }
    )



@login_required
def profile_view(request):

    profile = get_object_or_404(
        Profile,
        user=request.user
    )

    # Inscriptions du participant
    registrations = Registration.objects.filter(
        participant=request.user
    ).select_related("event")

    enrollments = Enrollment.objects.filter(
        participant=request.user
    ).select_related("formation")

    # Événements créés par l'organisateur
    created_events = Event.objects.filter(
        organizer=request.user
    ).order_by("-created_at")

    # Formations créées par le formateur
    created_formations = Formation.objects.filter(
        trainer=request.user
    ).order_by("-created_at")

    return render(
        request,
        "core/profile.html",
        {
            "profile": profile,
            "dashboard_url": {
                "organizer": "organizer_dashboard",
                "trainer": "trainer_dashboard",
                "participant": "participant_dashboard"
            }.get(profile.role, "home"),
            "dashboard_role": profile.get_role_display(),

            # Activités
            "registrations": registrations,
            "enrollments": enrollments,
            "created_events": created_events,
            "created_formations": created_formations,
        }
    )


# MES EVENEMENTS
@role_required("organizer")
def my_events(request):

    events = Event.objects.filter(
        organizer=request.user
    ).order_by("-created_at")

    return render(
        request,
        "core/my_events.html",
        {"events": events}
    )


# MES FORMATIONS
@role_required("trainer")
def my_formations(request):

    formations = Formation.objects.filter(
        trainer=request.user
    ).order_by("-created_at")

    return render(
        request,
        "core/my_formations.html",
        {"formations": formations}
    )


# INSCRIPTIONS DU PARTICIPANT
@role_required("participant")
def my_registrations(request):

    registrations = Registration.objects.filter(
        participant=request.user
    ).select_related("event")

    enrollments = Enrollment.objects.filter(
        participant=request.user
    ).select_related("formation")

    return render(
        request,
        "core/my_registrations.html",
        {
            "registrations": registrations,
            "enrollments": enrollments
        }
    )


# INSCRIPTION A UN EVENEMENT
@role_required("participant")
def register_event(request, event_id):

    if request.method != "POST":
        return redirect("events")

    event = get_object_or_404(Event, pk=event_id)

    if Registration.objects.filter(
        participant=request.user,
        event=event,
        status="confirmed"
    ).exists():
        messages.warning(request, "Vous êtes déjà inscrit.")
        return redirect("event_detail", event_id=event.id)

    if event.registrations.filter(status="confirmed").count() >= event.capacity:
        messages.error(request, "Cet événement est complet.")
        return redirect("event_detail", event_id=event.id)

    registration, created = Registration.objects.get_or_create(
        participant=request.user,
        event=event,
        defaults={"status": "confirmed"}
    )

    if not created:
        registration.status = "confirmed"
        registration.save()

    messages.success(request, "Inscription réussie !")
    return redirect("my_registrations")

@login_required
def logout_view(request):
    logout(request)
    return redirect('home')
# INSCRIPTION A UNE FORMATION
@role_required("participant")
def register_formation(request, formation_id):

    if request.method != "POST":
        return redirect("participant_dashboard")

    formation = get_object_or_404(
        Formation,
        pk=formation_id
    )

    if Enrollment.objects.filter(
        participant=request.user,
        formation=formation,
        status="confirmed"
    ).exists():
        messages.warning(request, "Vous êtes déjà inscrit.")
        return redirect("my_registrations")

    if formation.enrollments.filter(status="confirmed").count() >= formation.capacity:
        messages.error(request, "Cette formation est complète.")
        return redirect("participant_dashboard")

    enrollment, created = Enrollment.objects.get_or_create(
        participant=request.user,
        formation=formation,
        defaults={"status": "confirmed"}
    )

    if not created:
        enrollment.status = "confirmed"
        enrollment.save()

    messages.success(request, "Inscription réussie !")
    return redirect("my_registrations")
