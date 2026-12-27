from django.shortcuts import render, get_object_or_404, redirect
from .models import Category, Course, Lesson
from .forms import CourseForm, LessonFormSet
from .decorators import teacher_required


import os
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.conf import settings
from uuid import uuid4
from pathlib import Path
import shutil

def categories_view(request):
    categories = Category.objects.all()
    return render(request, 'courses/categories.html', {'categories': categories})


def category_detail_view(request, slug):
    category = get_object_or_404(Category, slug=slug)
    courses = category.courses.select_related('teacher')
    return render(request, 'courses/category_detail.html', {
        'category': category,
        'courses': courses,
    })


def course_detail_view(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    lessons = course.lessons.all()
    first_lesson = lessons.first()
    return render(request, 'courses/course_detail.html', {
        'course': course,
        'lessons': lessons,
        'active_lesson': first_lesson,
    })


def lesson_detail_view(request, course_id, lesson_id):
    course = get_object_or_404(Course, pk=course_id)
    lesson = get_object_or_404(Lesson, pk=lesson_id, course=course)
    lessons = course.lessons.all()
    return render(request, 'courses/lesson_detail.html', {
        'course': course,
        'lesson': lesson,
        'lessons': lessons,
    })


@teacher_required
def dashboard_view(request):
    courses = Course.objects.filter(teacher=request.user).select_related('category')
    return render(request, 'dashboard/dashboard.html', {'courses': courses})


@teacher_required
def editor_view(request, course_id=None):
    course = get_object_or_404(Course, pk=course_id, teacher=request.user) if course_id else None

    if request.method == 'POST':
        form = CourseForm(request.POST, instance=course)
        formset = LessonFormSet(request.POST, instance=course or Course())

        if form.is_valid():
            saved_course = form.save(commit=False)
            saved_course.teacher = request.user
            saved_course.save()

            formset = LessonFormSet(request.POST, instance=saved_course)
            if formset.is_valid():
                formset.save()
                return redirect('dashboard')
    else:
        form = CourseForm(instance=course)
        formset = LessonFormSet(instance=course or Course())

    return render(request, 'dashboard/editor.html', {
        'form': form,
        'formset': formset,
        'course': course,
    })


# balak thagi default

# @teacher_required
# def delete_view(request, course_id):
#     course = get_object_or_404(Course, pk=course_id, teacher=request.user)
#     if request.method == 'POST':
#         course.delete()
#         return redirect('dashboard')
#     return render(request, 'dashboard/delete_confirm.html', {'course': course})

# ---


# Course image management. Uploaded files are restricted to common image formats.
ALLOWED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
MAX_IMAGE_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MiB per image


@teacher_required
def delete_view(request, course_id):
    course = get_object_or_404(Course, pk=course_id, teacher=request.user)

    if request.method == 'POST':
        folder = Path(settings.MEDIA_ROOT) / f"course_{course.pk}"
        course.delete()
        if folder.exists():
            shutil.rmtree(folder)
        return redirect('dashboard')

    return render(request, 'dashboard/delete_confirm.html', {'course': course})


@teacher_required
@require_POST
def upload_course_image(request, course_id):
    course = get_object_or_404(Course, pk=course_id, teacher=request.user)
    files = request.FILES.getlist("images")
    if not files:
        return JsonResponse({"error": "No images were provided."}, status=400)

    folder = Path(settings.MEDIA_ROOT) / f"course_{course.pk}"
    folder.mkdir(parents=True, exist_ok=True)
    urls = []

    for uploaded_file in files:
        extension = Path(uploaded_file.name).suffix.lower()
        if extension not in ALLOWED_IMAGE_EXTENSIONS:
            return JsonResponse({"error": f"Unsupported image format: {extension or 'unknown'}"}, status=400)
        if uploaded_file.size > MAX_IMAGE_UPLOAD_BYTES:
            return JsonResponse({"error": "Each image must be 5 MiB or smaller."}, status=400)

        filename = f"{uuid4().hex}{extension}"
        destination = folder / filename
        with destination.open("wb") as output_file:
            for chunk in uploaded_file.chunks():
                output_file.write(chunk)
        urls.append(f"{settings.MEDIA_URL}course_{course.pk}/{filename}")

    return JsonResponse({"urls": urls})


@teacher_required
@require_POST
def delete_course_image(request, course_id):
    get_object_or_404(Course, pk=course_id, teacher=request.user)
    filename = request.POST.get("filename", "")
    # Only accept a single generated filename; never allow directory traversal.
    if not filename or Path(filename).name != filename:
        return JsonResponse({"error": "Invalid filename."}, status=400)

    image_path = Path(settings.MEDIA_ROOT) / f"course_{course_id}" / filename
    if image_path.suffix.lower() not in ALLOWED_IMAGE_EXTENSIONS:
        return JsonResponse({"error": "Unsupported image format."}, status=400)
    if image_path.is_file():
        image_path.unlink()
    return JsonResponse({"success": True})


@teacher_required
def list_course_images(request, course_id):
    get_object_or_404(Course, pk=course_id, teacher=request.user)
    folder = Path(settings.MEDIA_ROOT) / f"course_{course_id}"
    if not folder.is_dir():
        return JsonResponse({"urls": []})

    urls = [
        f"{settings.MEDIA_URL}course_{course_id}/{path.name}"
        for path in sorted(folder.iterdir())
        if path.is_file() and path.suffix.lower() in ALLOWED_IMAGE_EXTENSIONS
    ]
    return JsonResponse({"urls": urls})
