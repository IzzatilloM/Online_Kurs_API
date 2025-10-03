from django.urls import path, include
from . import views

urlpatterns = [
    path('course/', views.CourseListView.as_view(), name='course'),
    path('course-detail/<int:pk>/', views.CourseDetailView.as_view(), name='course-detail'),

    # Lessons
    path('lesson-list/<int:course_id>/lessons/', views.LessonListCreateView.as_view(), name='lesson-list'),
    path('lessons/<int:pk>/', views.LessonDetailView.as_view(), name='lesson-detail'),

    # Payments
    path('payment-create/<int:course_id>/pay/', views.PaymentCreateView.as_view(), name='payment-create'),
    path('payments/', views.PaymentListView.as_view(), name='payment-list'),

    # Enroll
    path('enroll/<int:course_id>/', views.EnrollView.as_view(), name='enroll'),

    # Students
    path('course-students/<int:course_id>/', views.CourseStudentsView.as_view(), name='course-students'),

    # Reviews
    path('review-list/<int:course_id>/', views.ReviewListCreateView.as_view(), name='review-list'),
]