from django import forms
from django.forms import inlineformset_factory
from .models import Course, Lesson, Category


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['title', 'description', 'category']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['category'].queryset = Category.objects.all()


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ['title', 'content', 'order']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 10}),
        }


LessonFormSet = inlineformset_factory(
    Course,
    Lesson,
    form=LessonForm,
    fields=['title', 'content', 'order'],
    extra=0, # extra=1,
    can_delete=True,
)