from django import forms
from .models import MediaItem, UserMedia, BookDetails, MovieDetails, GameDetails

# shared catalog info
class MediaItemForm(forms.ModelForm):
    class Meta:
        model = MediaItem
        fields = ['media_type', 'title', 'description', 'release_date', 'cover_image']
        widgets = {
            "release_date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 3}),
        }

# user's personal rating, review, & notes
class UserMediaForm(forms.ModelForm):
    class Meta:
        model = UserMedia
        
        # ensures user only access these fields
        fields = ['rating', 'review', 'notes', 'pages_read', 'minutes_watched', 'hours_played', 'achievements_unlocked']
        widgets = {
            "rating": forms.HiddenInput(),
            "review": forms.Textarea(attrs={
                "rows": 4,
                "placeholder": "Write your review..."
            }),
            "notes": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": "Add your personal notes..."

            })
        }

class BookDetailsForm(forms.ModelForm):
    class Meta:
        model = BookDetails
        fields = ['total_pages']


class MovieDetailsForm(forms.ModelForm):
    class Meta:
        model = MovieDetails
        fields = ['runtime_minutes']


class GameDetailsForm(forms.ModelForm):
    class Meta:
        model = GameDetails
        fields = ['estimated_hours', 'total_achievements']
    