from django.shortcuts import render

from courses.models import Course, Category
 

def home_view(request):
    courses = Course.objects.select_related('category', 'teacher').order_by('?')[:3]
    categories = Category.objects.order_by('?')[:4]
    return render(request, 'pages/home.html', {
        'courses': courses,
        'categories': categories,
    })
 
 
def philosophy_view(request):
    return render(request, 'pages/philosophy.html')