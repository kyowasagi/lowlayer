from django.urls import path
from . import views

urlpatterns = [
    path('categories/', views.categories_view, name='categories'),
    path('categories/<slug:slug>/', views.category_detail_view, name='category_detail'),
    path('courses/<int:course_id>/', views.course_detail_view, name='course_detail'),
    path('courses/<int:course_id>/lessons/<int:lesson_id>/', views.lesson_detail_view, name='lesson_detail'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('dashboard/editor/new/', views.editor_view, name='editor_new'),
    path('dashboard/editor/<int:course_id>/', views.editor_view, name='editor_edit'),
    path('dashboard/delete/<int:course_id>/', views.delete_view, name='delete_course'),

    path("dashboard/editor/<int:course_id>/upload-image/", views.upload_course_image, name="upload_course_image"),
    path("dashboard/editor/<int:course_id>/delete-image/", views.delete_course_image, name="delete_course_image"),

    # remember
    path("dashboard/editor/<int:course_id>/images/", views.list_course_images, name="list_course_images"),
]