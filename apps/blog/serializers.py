from rest_framework import serializers

from apps.blog.models import Category, Tag, Comment, Post
from apps.auths.models import User


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "slug")


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ("id", "name", "slug")

class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name")


class CommentSerializer(serializers.ModelSerializer):
    author = AuthorSerializer(read_only = True)

    class Meta:
        model = Comment
        fields = (
            "id",
            "author",
            "body",
            "created_at",
            "updated_at"
        )


class PostSerializer(serializers.ModelSerializer):
    author = AuthorSerializer(read_only = True)
    category = CategorySerializer(read_only = True)
    tags = TagSerializer(many = True, read_only = True)
    comments_count = serializers.IntegerField(read_only = True)

    class Meta:
        model = Post
        fields = (
            "id",
            "title",
            "slug",
            "body",
            "author",
            "category",
            "tags",
            "status",
            "comments_count",
            "created_at",
            "updated_at"
        )


class PostWriteSerializer(serializers.ModelSerializer):
    category = serializers.PrimaryKeyRelatedField(
        queryset = Category.objects.all(),
        required = False,
        allow_null = True
    )
    tags = serializers.PrimaryKeyRelatedField(
        queryset = Tag.objects.all(),
        many = True,
        required = False
    )

    class Meta:
        model = Post
        fields = (
            "title",
            "body",
            "category",
            "tags",
            "status"
        )


class CommentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ("body",)