from rest_framework import permissions

class IsInstructor(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_instructor

    def has_object_permission(self, request, view, obj):
        if hasattr(obj, 'instructor'):
            return obj.instructor == request.user
        elif hasattr(obj, 'course'):
            return obj.course.instructor == request.user
        return False


class IsEnrolled(permissions.BasePermission):
    def has_permission(self, request, view):
        if 'course_id' in view.kwargs:
            course_id = view.kwargs['course_id']
            return request.user.courses.filter(id=course_id).exists()
        return True