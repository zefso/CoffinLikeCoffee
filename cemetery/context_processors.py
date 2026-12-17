from .permissions import is_admin, is_manager


def roles(request):
    user = getattr(request, "user", None)
    return {
        "is_manager": is_manager(user),
        "is_admin": is_admin(user),
    }