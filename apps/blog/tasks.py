from celery import shared_task
from django.core.mail import send_mail
from django.db.models import F

from apps.blog.models import Comment


@shared_task
def send_new_comment_email(comment_id: int)-> None:
    try:
        comment = Comment.objects.select_related(
            "author",
            "post",
            "post__author"
        ).get(id = comment_id)
    except Comment.DoesNotExist:
        return

    post = comment.post
    post_author = post.author
    comment_author = comment.author

    if comment_author == post_author:
        return

    subject = f'New comment on "{post.title}"'

    message = (
        f"{comment_author.first_name} {comment_author.last_name} "
        f"left new comment:\n\n"
        f"{comment.body}"
    )

    send_mail(
        subject=subject,
        message = message,
        from_email=None,
        recipient_list=[post_author.email],
        fail_silently=False,
    )