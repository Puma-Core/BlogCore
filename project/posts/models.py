from typing import Any

from django.db import models
from django.utils.text import slugify

from posts.query_set import PostQuerySet


class Post(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    unique_name = models.SlugField(max_length=200, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)
    author = models.ForeignKey(
        "profiles.PublicProfile",
        on_delete=models.CASCADE,
        related_name="posts",
    )
    draft = models.BooleanField(default=False)
    objects = PostQuerySet.as_manager()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("author", "unique_name"),
                name="post_author_unique_name",
            ),
        ]

    def save(self, *args: Any, **kwargs: Any) -> None:
        self.unique_name = slugify(self.title)
        is_new = self._state.adding
        published_from_draft = not self.draft and not is_new and self.published_at is None
        if self.draft:
            self.published_at = None
        self.full_clean()
        super().save(*args, **kwargs)
        if is_new and not self.draft:
            self.published_at = self.created_at
            Post.objects.filter(pk=self.pk).update(published_at=self.created_at)
        elif published_from_draft:
            self.published_at = self.updated_at
            Post.objects.filter(pk=self.pk).update(published_at=self.updated_at)

    def __str__(self) -> str:
        return str(self.title)
