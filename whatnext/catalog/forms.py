from django import forms
from .models import MediaItem, UserMedia, BookDetails, MovieDetails, GameDetails, GameAchievement

# shared catalog info
class MediaItemForm(forms.ModelForm):
    class Meta:
        model = MediaItem
        fields = ['media_type', 'title', 'description','release_date','cover_image']
        widgets = {
            "release_date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 3}),
        }

# user's personal rating, review, & notes

class UserMediaForm(forms.ModelForm):
    class Meta:
        model = UserMedia

        fields = [
            'rating',
            'review',
            'notes',
            'pages_read',
            'minutes_watched',
            'hours_played',
            'achievements_unlocked'
        ]

        widgets = {
            "rating": forms.HiddenInput(),
            "review": forms.Textarea(attrs={
                "rows": 4,
                "placeholder": "Write your review..."
            }),
            "notes": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": "Add your personal notes..."
            }),
            "achievements_unlocked": forms.CheckboxSelectMultiple(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance and self.instance.pk:
            if self.instance.media.media_type.type_name == "Game":
                self.fields['achievements_unlocked'].queryset = (
                    GameAchievement.objects.filter(
                        game_details__media=self.instance.media
                    )
                )
            else:
                self.fields.pop("achievements_unlocked", None)


class BookDetailsForm(forms.ModelForm):
    class Meta:
        model = BookDetails
        fields = ['total_pages']


class MovieDetailsForm(forms.ModelForm):
    class Meta:
        model = MovieDetails
        fields = ['runtime_minutes']


# individual game achievements
class GameAchievementForm(forms.ModelForm):
    class Meta:
        model = GameAchievement
        fields = ['name', 'description']
        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control form-control-sm",
                "placeholder": "Achievement name"
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control form-control-sm",
                "rows": 2,
                "placeholder": "Achievement description"
            }),
        }

# allow admins to manage multiple achievements for one game
GameAchievementFormSet = forms.inlineformset_factory(
    GameDetails,
    GameAchievement,
    form=GameAchievementForm,
    extra=1,
    can_delete=True
)