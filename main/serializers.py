from rest_framework import serializers
from .models import *
from users.models import User
from django.db.models import Avg


class CourseSerializer(serializers.ModelSerializer):
    instructor_name = serializers.ReadOnlyField(source='instructor.email')
    is_enrolled = serializers.SerializerMethodField()
    average_rating = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = ['id', 'title', 'description', 'price', 'instructor', 'instructor_name', 'created_at', 'average_rating', 'is_enrolled']
        read_only_fields = ['created_at']

    def get_is_enrolled(self, obj):
        user = self.context['request'].user
        if user.is_authenticated:
            return obj.enrolled_students.filter(id=user.id).exists()
        return False

    def get_average_rating(self, obj):
        avg = obj.reviews.aggregate(Avg('rating'))['rating__avg']
        return round(avg, 1) if avg else None


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ['id', 'course', 'title', 'content', 'created_at']
        read_only_fields = ['created_at']


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['id', 'course', 'amount', 'status', 'payment_date']
        read_only_fields = ['payment_date', 'status']


class ReviewSerializer(serializers.ModelSerializer):
    user_email = serializers.ReadOnlyField(source='user.email')

    class Meta:
        model = Review
        fields = ['id', 'course', 'user', 'user_email', 'rating', 'comment', 'created_at']
        read_only_fields = ['user', 'created_at']

    def validate(self, data):
        course = data['course']
        user = self.context['request'].user
        if not course.enrolled_students.filter(id=user.id).exists():
            raise serializers.ValidationError("Faqat kursga yozilgan foydalanuvchilar izoh qoldirishi mumkin.")
        return data


class StudentSerializer(serializers.ModelSerializer):
    user_email = serializers.ReadOnlyField(source='user.email')

    class Meta:
        model = Student
        fields = ['user', 'user_email', 'joined_at']