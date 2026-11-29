from django.shortcuts import render
from django.conf import settings

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from apps.auths.serializers import (
    RegisterSerializer,
    LoginSerializer,
    UserProfileSerializer
)

# Create your views here.
class UserViewSet(ViewSet):

    @action(
        detail = False,
        methods = ["post"],
        permission_classes = [AllowAny],
        url_path="register",
    )
    def register(self,request):
        serializer = RegisterSerializer(data = request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.save()

        return Response(
            UserProfileSerializer(user).data,
            status = status.HTTP_201_CREATED
        )

    @action(
        detail = False,
        methods = ["post"],
        permission_classes = [AllowAny],
        url_path = "login",
    )
    def login(self, request):
        serializer = LoginSerializer(data = request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data["user"]

        refresh = RefreshToken.for_user(user)
        access = refresh.access_token

        return Response(
            UserProfileSerializer(user).data,
            status = status.HTTP_200_OK,
            headers={
                settings.ACCESS_TOKEN_HEADER: str(access),
                settings.REFRESH_TOKEN_HEADER: str(refresh)
            }
        )

    @action(
        detail=False,
        methods=["get","patch"],
        url_path="me"
    )
    def me(self, request):
        if request.method == "GET":
            serializer = UserProfileSerializer(request.user)
            return Response(serializer.data)

        serializer = UserProfileSerializer(
            request.user,
            data = request.data,
            partial = True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data)


class HeaderTokenRefreshView(TokenRefreshView):
    permission_classes = [AllowAny]

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)

        if response.status_code == status.HTTP_200_OK:
            access_token = response.data.pop("access", None)

            if access_token:
                response.headers[settings.ACCESS_TOKEN_HEADER] = access_token

        response.data = {}

        return response