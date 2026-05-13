from rest_framework.permissions import BasePermission

class IsOwnerOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        # Чтение разрешено всем
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return True
        # Редактирование/удаление только автору или админу
        return request.user == obj.creator or request.user.is_staff