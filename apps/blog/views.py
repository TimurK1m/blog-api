from rest_framework import status 
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from django.shortcuts import render, get_object_or_404
from django.db.models import Count, Q
from django.utils.text import slugify
from django.core.cache import cache

from apps.blog.tasks import send_new_comment_email
from apps.blog.models import Category, Tag, Post, Comment
from apps.blog.serializers import (
    CategorySerializer,
    TagSerializer,
    PostSerializer,
    PostWriteSerializer,
    CommentCreateSerializer,
    CommentSerializer
)

CACHE_TIMEOUT = 600

CATEGORY_CACHE_KEY = "categories"
TAG_CACHE_KEY = "tags"

# Create your views here.

class CategoryViewSet(ViewSet):
    permission_classes = [AllowAny]

    def list(self, request):
        cached_data = cache.get(CATEGORY_CACHE_KEY)

        if cached_data is not None:
            return Response(cached_data)

        queryset = Category.objects.all().order_by("name")
        serializer = CategorySerializer(queryset, many = True)

        cache.set(
            CATEGORY_CACHE_KEY,
            serializer.data,
            CACHE_TIMEOUT
        )

        return Response(serializer.data)


class TagViewSet(ViewSet):
    permission_classes = [AllowAny]

    def list(self, request):
        cached_data = cache.get(TAG_CACHE_KEY)

        if cached_data is not None:
            return Response(cached_data)

        queryset = Tag.objects.all().order_by("name")
        serializer = TagSerializer(queryset, many = True)

        cache.set(
            TAG_CACHE_KEY,
            serializer.data,
            CACHE_TIMEOUT
        )

        return Response(serializer.data)


class PostPagination(PageNumberPagination):
    page_size = 10


class PostViewSet(ViewSet):
    pagination_class = PostPagination

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [AllowAny()]

        if self.action == "comments" and self.request.method =="GET":
            return [AllowAny()]

        return super().get_permissions()


    def get_queryset(self):
        queryset = Post.objects.select_related(
            "author",
            "category"
        ).prefetch_related(
            "tags"
        ).annotate(
            comments_count = Count("comments")
        )

        if self.action == "retrieve":
            if self.request.user.is_authenticated:
                return queryset.filter(
                    Q(status = Post.Status.PUBLISHED)
                    | Q(author = self.request.user)
                )

            return queryset.filter(status = Post.Status.PUBLISHED)

        return queryset.filter(status=Post.Status.PUBLISHED)

    def list(self, request):
        posts = self.get_queryset().order_by("-created_at")

        category_slug = request.query_params.get("category")

        if category_slug:
            posts = posts.filter(category__slug=category_slug)

        paginator = self.pagination_class()
        page = paginator.paginate_queryset(posts, request)

        serializer = PostSerializer(page, many = True)
        return paginator.get_paginated_response(serializer.data)

    def retrieve(self, request, pk=None):
        post = get_object_or_404(
            self.get_queryset(),
            pk=pk
        )

        serializer = PostSerializer(post)
        return Response(serializer.data)


    def create(self, request):
        serializer = PostWriteSerializer(data = request.data)
        serializer.is_valid(raise_exception=True)

        title = serializer.validated_data["title"]
        base_slug = slugify(title) or "post"
        slug = base_slug
        counter = 2

        while Post.objects.filter(slug = slug).exists():
            slug = f"{base_slug}-{counter}"
            counter+=1

        post = serializer.save(
            author = request.user,
            slug = slug
        )

        post = self.get_post_with_details(post.pk)

        return Response(
            PostSerializer(post).data,
            status = status.HTTP_201_CREATED
        )

    def partial_update(self, request, pk=None):
        post = get_object_or_404(Post, pk=pk)

        if post.author != request.user:
            return Response(
                {"detail": "You do not have permission to edit this post."},
                status = status.HTTP_403_FORBIDDEN
            )

        serializer = PostWriteSerializer(
            post,
            data = request.data,
            partial = True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        post = self.get_post_witj_details(post.pk)

        return Response( PostSerializer(post).data)

    def destroy(self, request, pk = None):
        post = get_object_or_404(Post, pk=pk)

        if post.author != request.user and not request.user.is_staff:
            return Response(
                {"detail": "You do not have permission to delete this post."},
                status = status.HTTP_403_FORBIDDEN
            )

        post.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(
            detail = True,
            methods = ["get", "post"],
            url_path="comments"
    )
    def comments(self, request, pk = None):
        post = get_object_or_404(
            Post,
            pk=pk,
            status = Post.Status.PUBLISHED
        )

        if request.method =="GET":
            comments = Comment.objects.filter(
                post=post
            ).select_related(
                "author"
            ).order_by(
                "created_at"
            )

            serializer = CommentSerializer(
                comments,
                many = True
            )

            return Response(serializer.data)

        serializer = CommentCreateSerializer(
            data = request.data
        )
        serializer.is_valid(raise_exception=True)

        comment = serializer.save(
            post=post,
            author=request.user
        )

        send_new_comment_email.delay(comment.id)

        return Response(
            CommentCreateSerializer(comment).data,
            status= status.HTTP_201_CREATED
        )

    @staticmethod
    def get_post_with_details(post_id):
        return Post.objects.select_related(
            "author",
            "category"
        ).prefetch_related(
            "tags"
        ).annotate(
            comments_count = Count("comments")
        ).get(pk=post_id)