from rest_framework import generics, filters, status
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db.models import Avg
from .filters import CourseFilter
from .models import *
from .serializers import *
from .permissions import IsInstructor
from users.models import User

class CourseListView(generics.ListCreateAPIView):
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = CourseFilter
    search_fields = ['title', 'description', 'instructor__email']
    ordering_fields = ['price', 'created_at', 'average_rating']
    ordering = ['-created_at']

    def get_queryset(self):
        return Course.objects.annotate(
            average_rating=Avg('reviews__rating')
        )

    def perform_create(self, serializer):
        if not self.request.user.is_instructor:
            raise PermissionDenied("Faqat instruktorlar kurs yarata oladi.")
        serializer.save(instructor=self.request.user)

class CourseDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [IsInstructor()]
        return [IsAuthenticated()]



class LessonListCreateView(generics.ListCreateAPIView):
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        course_id = self.kwargs['course_id']
        course = get_object_or_404(Course, id=course_id)
        if self.request.user == course.instructor or course.enrolled_students.filter(id=self.request.user.id).exists():
            return Lesson.objects.filter(course_id=course_id)
        return Lesson.objects.none()

    def perform_create(self, serializer):
        course = get_object_or_404(Course, id=self.kwargs['course_id'])
        if course.instructor != self.request.user:
            raise PermissionDenied("Faqat kurs instruktori dars qo'sha oladi.")
        serializer.save(course=course)

class LessonDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [IsInstructor]



class PaymentCreateView(generics.CreateAPIView):
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        course = get_object_or_404(Course, id=kwargs['course_id'])
        if course.price == 0:
            return Response({"error": "Bepul kurs uchun to'lov kerak emas."}, status=status.HTTP_400_BAD_REQUEST)


        payment = Payment.objects.create(
            user=request.user,
            course=course,
            amount=course.price,
            status='completed'
        )
        serializer = self.get_serializer(payment)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class PaymentListView(generics.ListAPIView):
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Payment.objects.filter(user=self.request.user)



# courses/views.py

class EnrollView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, course_id):
        course = get_object_or_404(Course, id=course_id)

        if course.enrolled_students.filter(id=request.user.id).exists():
            return Response({"message": "Siz allaqachon ushbu kursga yozilgansiz."}, status=status.HTTP_400_BAD_REQUEST)

        if course.price == 0:
            course.enrolled_students.add(request.user)
            return Response({"message": "Siz bepul kursga muvaffaqiyatli yozildingiz."}, status=status.HTTP_200_OK)

        if not Payment.objects.filter(
            user=request.user,
            course=course,
            status='completed'
        ).exists():
            return Response(
                {"error": "Kurs uchun to'lov qilinmagan."},
                status=status.HTTP_400_BAD_REQUEST
            )

        course.enrolled_students.add(request.user)
        return Response({"message": "Siz kursga muvaffaqiyatli yozildingiz."}, status=status.HTTP_200_OK)


class CourseStudentsView(generics.ListAPIView):
    serializer_class = StudentSerializer
    permission_classes = [IsInstructor]

    def get_queryset(self):
        course = get_object_or_404(Course, id=self.kwargs['course_id'])
        if course.instructor != self.request.user:
            self.permission_denied(self.request)
        return course.enrolled_students.all()



class ReviewListCreateView(generics.ListCreateAPIView):
    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        course_id = self.kwargs['course_id']
        return Review.objects.filter(course_id=course_id)

    def perform_create(self, serializer):
        course = get_object_or_404(Course, id=self.kwargs['course_id'])
        serializer.save(user=self.request.user, course=course)