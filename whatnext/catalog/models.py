from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator


class MediaType(models.Model):
    class TypeChoices(models.TextChoices):
        BOOK = "Book", "Book",
        MOVIE = "Movie", "Movie",
        GAME = "Game", "Game"
        
    type_name = models.CharField(max_length=20, unique=True, null=False)

    def __str__(self):
        return self.type_name

class MediaItem(models.Model):
    media_type = models.ForeignKey(
        MediaType, on_delete=models.PROTECT,
        related_name="media_items"
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    release_date = models.DateTimeField()
    cover_image = models.ImageField(
        upload_to="media_covers/",
        null=True,
        blank=True
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="submitted_media"
    )


class BookDetails(models.Model):
    media = models.OneToOneField(MediaItem, on_delete=models.CASCADE, related_name="book_details")
    total_pages = models.PositiveIntegerField(null=True, blank=True)

    def __str__(self):
        return f"Book details - {self.media.title}"


class MovieDetails(models.Model):
    media = models.OneToOneField(MediaItem, on_delete=models.CASCADE, related_name="movie_details")
    runtime_minutes = models.PositiveIntegerField(null=True, blank=True)

    def __str__(self):
        return f"Movie details - {self.media.title}"

class GameDetails(models.Model):
    media = models.OneToOneField(MediaItem, on_delete=models.CASCADE, related_name="game_details")
    total_achievements = models.PositiveIntegerField(null=True, blank=True)

    def __str__(self):
        return f"Game details - {self.media.title}"

class GameAchievement(models.Model):
    media = models.ForeignKey(
        MediaItem,
        on_delete=models.CASCADE,
        related_name="achievements"
    )
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['media', 'name'],
                name='unique_game_achievement'
            )
        ]
    def __str__(self):
        return f"{self.media.title} - {self.name}"



class UserMedia(models.Model):
    class Status(models.TextChoices):
        WISHLISTED = "Wishlisted", "Wishlisted"
        IN_PROGRESS = "In Progress", "In Progress"
        ON_HOLD = "On Hold", "On Hold"
        DROPPED = "Dropped", "Dropped"
        COMPLETED = "Completed", "Completed"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="backlog_entries"
    )
    media = models.ForeignKey(
        MediaItem,
        on_delete=models.CASCADE,
        related_name="backlog_entries"
    )


    #separate media type item record (all optional)
    pages_read = models.PositiveIntegerField(null=True, blank=True)

    minutes_watched = models.PositiveIntegerField(null=True, blank=True)

    hours_played = models.DecimalField(max_digits=7, decimal_places=2, null=True, blank=True)

    achievements_unlocked = models.ManyToManyField(
        GameAchievement,
        blank=True,
        related_name="unlocked_by"
    )



    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.WISHLISTED
    )

    rating = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    
    review = models.TextField(blank=True)
    notes = models.TextField(blank=True)

    date_added = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


    class Meta:
        constraints=[
            models.UniqueConstraint(
                fields=['user', 'media'],
                name='unique_user_media'
            )
        ]

    def clean(self):
        from django.core.exceptions import ValidationError

        errors = {}

        # book progress validation
        if self.media.media_type.type_name == "Book":
            if self.pages_read is not None:
                details = getattr(self.media, "book_details", None)

                if details and details.total_pages is not None:
                    if self.pages_read > details.total_pages:
                        errors["pages_read"] = ("Pages read cannot exceed the book's total pages.")
        
        # movie progress
        elif self.media.media_type.type_name == "Movie":
            if self.minutes_watched is not None:
                details = getattr(self.media, "movie_details", None)

                if details and details.runtime_minutes is not None:
                    if self.minutes_watched > details.runtime_minutes:
                        errors["minutes_watched"] = ("Minutes watched cannot exceed the movie's runtime.")

        # game progress
        elif self.media.media_type.type_name == "Game":
            details = getattr(self.media, "game_details", None)

            if details:
                if(
                    self.achievements_unlocked is not None
                    and details.total_achievements is not None
                    and self.achievements_unlocked > details.total_achievements
                ):
                    errors["achievements_unlocked"] = ("Achievements unlocked cannot exceed the game's total achievements.")

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f"{self.user.username} - {self.media.title}"