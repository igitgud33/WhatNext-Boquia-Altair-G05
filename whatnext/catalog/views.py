from django.shortcuts import render, redirect
from django.contrib import messages
from .models import MediaItem, MediaType, UserMedia, GameDetails, GameAchievement
from .forms import MediaItemForm, UserMediaForm, BookDetailsForm, MovieDetailsForm, GameAchievementFormSet
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from django.views.decorators.http import require_POST


# checks user role on media management
def can_manage_media(user, media):
    return user.role == "ADMIN" or media.created_by_id == user.id


# Create your views here.

def media_list(request):
    media_items = MediaItem.objects.select_related("media_type").all()

    search_query = request.GET.get("q", "").strip()
    selected_media_type = request.GET.get("media_type", "").strip()

    if search_query:
        media_items = media_items.filter(title__icontains=search_query)

    if selected_media_type:
        media_items = media_items.filter(
            media_type__type_name=selected_media_type
        )

    media_types = MediaType.objects.all().order_by("type_name")

    return render(request, "catalog/media_list.html", {
        "media_items": media_items,
        "media_types": media_types,
        "search_query": search_query,
        "selected_media_type": selected_media_type,
    })


@login_required
def media_details(request, media_id):
    media = get_object_or_404(
        MediaItem.objects.select_related("media_type"),
        id=media_id
    )

    # Get this user's backlog entry, if one exists
    entry = UserMedia.objects.filter(
        user=request.user,
        media=media
    ).first()

    # Get type-specific details
    media_type = media.media_type.type_name

    if media_type == "Book":
        type_details = getattr(media, "book_details", None)

    elif media_type == "Movie":
        type_details = getattr(media, "movie_details", None)

    elif media_type == "Game":
        type_details = getattr(media, "game_details", None)

    else:
        type_details = None

    achievements = (
        type_details.achievements.all()
        if media_type == "Game" and type_details
        else None
    )

    return render(request, "catalog/media_details.html", {
        "media": media,
        "entry": entry,
        "type_details": type_details,
        "achievements": achievements,
    })


@login_required
def add_media(request):
    # admin only 
    if request.user.role != "ADMIN":
        messages.error(request, "You do not have permission to add media.")
        return redirect("catalog:media_list")

    if request.method == "POST":
        form = MediaItemForm(request.POST, request.FILES)

        if form.is_valid():
            media = form.save(commit=False)
            media.created_by = request.user
            media.save()

            media_type = media.media_type.type_name

            if media_type == "Book":
                details_form = BookDetailsForm(request.POST)

            elif media_type == "Movie":
                details_form = MovieDetailsForm(request.POST)

            elif media_type == "Game":
                GameDetails.objects.create(media=media)
                messages.success(request, "Media successfully added!")
                return redirect("catalog:media_list")

            else:
                messages.error(request, "Invalid media type.")
                media.delete()
                return redirect("catalog:add_media")

            if details_form.is_valid():
                details = details_form.save(commit=False)
                details.media = media
                details.save()

                messages.success(request, "Media successfully added!")
                return redirect("catalog:media_list")

            media.delete()

    else:
        form = MediaItemForm()

    return render(request, "catalog/admin/add_media.html", {
        "form": form
    })

# edit media view
@login_required
def edit_media(request, media_id):
    media = get_object_or_404(MediaItem, id=media_id)

    if not can_manage_media(request.user, media):
        messages.error(request, "You do not have permission to edit this media.")
        return redirect("catalog:media_list")

    media_type = media.media_type.type_name

    # Determine the appropriate details form
    if media_type == "Book":
        details_form_class = BookDetailsForm
        details_instance = getattr(media, "book_details", None)

    elif media_type == "Movie":
        details_form_class = MovieDetailsForm
        details_instance = getattr(media, "movie_details", None)
    
    elif media_type == "Game":
        details_form_class = None
        details_instance, _ = GameDetails.objects.get_or_create(media=media)

    else:
        details_form_class = None
        details_instance = None

    # Achievement formset only for games
    if media_type == "Game":
        achievement_formset = GameAchievementFormSet(
            request.POST if request.method == "POST" else None,
            instance=details_instance
        )
    else:
        achievement_formset = None

    if request.method == "POST":
        form = MediaItemForm(
            request.POST,
            request.FILES,
            instance=media
        )

        details_form = details_form_class(
            request.POST,
            instance=details_instance
        ) if details_form_class else None

        details_valid = (
            details_form is None or details_form.is_valid()
        )

        achievements_valid = (
            achievement_formset is None
            or achievement_formset.is_valid()
        )

        if form.is_valid() and details_valid and achievements_valid:

            from django.db import transaction

            with transaction.atomic():
                form.save()

                if details_form:
                    details = details_form.save(commit=False)
                    details.media = media
                    details.save()

                if achievement_formset:
                    achievement_formset.save()

            messages.success(request, "Media successfully updated!")
            return redirect("catalog:media_list")

    else:
        form = MediaItemForm(instance=media)

        details_form = details_form_class(
            instance=details_instance
        ) if details_form_class else None

    return render(request, "catalog/admin/edit_media.html", {
        "form": form,
        "details_form": details_form,
        "achievement_formset": achievement_formset,
        "media": media
    })



# delete media view
@login_required
def delete_media(request, media_id):
    media = get_object_or_404(MediaItem, id=media_id)

    if not can_manage_media(request.user, media):
        messages.error(request, "You do not have permission to delete this media.")
        return redirect("catalog:media_list")
    
    if request.method == "POST":
        media.delete()
        messages.success(request, "Media successfully deleted!")
        return redirect("catalog:media_list")

    return render(request, "catalog/admin/delete_media.html", {
        "media":media,
    })


# add to backlog message
@login_required
@require_POST

def add_to_backlog(request, media_id):
    media = get_object_or_404(MediaItem, id=media_id)

    entry, created = UserMedia.objects.get_or_create(
        user = request.user,
        media = media
    )

    if created:
        messages.success(request, "Added to your backlog!")
    else:
        messages.info(request, "This item already exists in your backlog.")

    return redirect("catalog:media_list")

# backlog page
@login_required
def my_backlog(request):
    backlog_items = UserMedia.objects.filter(
        user=request.user
    ).select_related("media", "media__media_type")

    selected_status = request.GET.get("status", "").strip()

    if selected_status:
        backlog_items = backlog_items.filter(status=selected_status)

    return render(request, "catalog/my_backlog.html", {
        "backlog_items": backlog_items,
        "status_choices": UserMedia.Status.choices,
        "selected_status": selected_status,
    })

# update status
@login_required
@require_POST

def update_backlog_status(request, entry_id):
    entry = get_object_or_404(
        UserMedia,
        id=entry_id,
        user=request.user
    )

    new_status = request.POST.get("status")

    valid_statuses = UserMedia.Status.values

    if new_status in valid_statuses:
        entry.status = new_status
        entry.save()
        messages.success(request, "Backlog status updated!")
    else:
        messages.error(request, "Invalid status selected.")

    return redirect("catalog:my_backlog")

# remove from backlog (deletes only user's UserMedia entry)
@login_required
@require_POST
def remove_from_backlog(request, entry_id):
    entry = get_object_or_404(
        UserMedia,
        id=entry_id,
        user=request.user
    )

    entry.delete()
    messages.success(request, "Media removed from your backlog.")

    return redirect("catalog:my_backlog")


# edit user media
@login_required
def edit_user_media(request, entry_id):
    
    # ensures users only edit their own entries
    entry = get_object_or_404(UserMedia, id=entry_id, user=request.user)

    if request.method == "POST":
        # saving won't change shared catalog item
        form = UserMediaForm(request.POST, instance=entry)

        if form.is_valid():
            form.save()
            messages.success(request, "Your personal input has been updated")
            return redirect("catalog:my_backlog")
    
    else:
        # existing ratings & reviews appear when reopening form
        form = UserMediaForm(instance=entry)

    return render(request, "catalog/user/edit_user_media.html", {
        "form": form,
        "entry": entry
    })
