from rest_framework.permissions import BasePermission


class IsVisitOwnerOrStaff(BasePermission):
    def has_object_permission(self, request, view, obj):
        if obj.patient == request.user:
            return True
        if request.method == 'DELETE':
            return request.user.has_perm('medical.delete_visit')
        return request.user.is_staff
