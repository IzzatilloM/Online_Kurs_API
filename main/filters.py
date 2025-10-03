import django_filters
from .models import Course
from users.models import User

class CourseFilter(django_filters.FilterSet):
    min_price = django_filters.NumberFilter(field_name="price", lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name="price", lookup_expr='lte')
    instructor = django_filters.ModelChoiceFilter(queryset=User.objects.filter(is_instructor=True))
    title = django_filters.CharFilter(field_name="title", lookup_expr='icontains')

    class Meta:
        model = Course
        fields = ['min_price', 'max_price', 'instructor']