from django import forms
from .models import Player, Game, GameWord


class PlayerCreationForm(forms.ModelForm):
    class Meta:
        model = Player
        fields = []

    def save(self, commit=True):
        player = super().save(commit=False)
        if commit:
            player.save()
        return player


class GuessForm(forms.Form):
    letter = forms.CharField(
        max_length=1,
        min_length=1,
        widget=forms.TextInput(attrs={
            'class': 'form-control letter-input',
            'placeholder': 'Enter a letter',
            'autocomplete': 'off',
            'autofocus': True,
        }),
        label='Your Guess'
    )

    def clean_letter(self):
        letter = self.cleaned_data['letter'].lower()
        if not letter.isalpha():
            raise forms.ValidationError("Please enter a valid letter.")
        return letter
