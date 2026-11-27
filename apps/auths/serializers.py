from django.contrib.auth.password_validation import validate_password

from rest_framework import serializers

from apps.auths.models import User


class RegisterSerializer(serializers.ModelSerializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only = True)

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "first_name",
            "last_name",
            "password"
        )

        read_only_fields = ("id",)

    def validate_email(self, value):
        email = value.lower()

        if User.objects.filter(email__iexact = email).exists():
            raise serializers.ValidationError(
                "A user with this email already exist"
            )

        return email

    def validate_password(self, value):
        validate_password(value)
        return value

    def create(self, validate_data):
        password = validate_data.pop("password")

        return User.objects.create_user(
            password = password,
            **validate_data
        )


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "first_name",
            "last_name"
        )

        read_only_fields = ("id", "email")


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only = True)

    def validate(self, attrs):
        email = attrs["email"].lower()
        password = attrs["password"]

        user = User.objects.filter(email__iexact=email).first()

        if (
            user is None
            or not user.check_password(password)
            or not user.is_active
        ):
            raise serializers.ValidationError(
                "Invalid email or password"
            )

        attrs["user"] = user
        return attrs