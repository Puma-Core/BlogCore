from datetime import timedelta

import pytest
from django.urls import Resolver404, resolve
from django.utils import timezone
from rest_framework.test import APIRequestFactory, force_authenticate

from posts.models import Post
from posts.views import PublicProfilePostViewSet


list_view = PublicProfilePostViewSet.as_view({"get": "list"})
detail_view = PublicProfilePostViewSet.as_view({"get": "retrieve"})


def create_persisted_profile(public_profile_factory, user_factory, **overrides):
    user = user_factory(username=overrides.pop("user_username"))
    profile = public_profile_factory(user=user, **overrides)
    user.save()
    profile.save()
    return profile


def create_published_post(author, *, title, content, created_at):
    post = Post(title=title, content=content, author=author, draft=False)
    post.save()
    Post.objects.filter(pk=post.pk).update(
        created_at=created_at, published_at=created_at
    )
    post.refresh_from_db()
    return post


def ordered_titles(response):
    return [item["title"] for item in response.data["results"]]


@pytest.mark.django_db
def test_anonymous_get_lists_only_the_requested_author_posts(
    public_profile_factory, user_factory
) -> None:
    author = create_persisted_profile(
        public_profile_factory,
        user_factory,
        user_username="ada-user",
        public_username="ada",
        first_name="Ada",
        last_name="Lovelace",
    )
    other_author = create_persisted_profile(
        public_profile_factory,
        user_factory,
        user_username="grace-user",
        public_username="grace",
    )
    post = Post(
        title="Analytical Engine",
        content="a" * 300,
        author=author,
        draft=False,
    )
    post.save()
    Post(
        title="Compiler",
        content="Private to Grace",
        author=other_author,
        draft=False,
    ).save()

    response = list_view(
        APIRequestFactory().get("/api/authors/ada/posts/"), public_username="ada"
    )

    assert response.status_code == 200
    assert response.data["count"] == 1
    assert response.data["results"] == [
        {
            "unique_name": "analytical-engine",
            "title": "Analytical Engine",
            "content_preview": "a" * 256,
            "created_at": post.created_at.isoformat().replace("+00:00", "Z"),
            "author_full_name": "Ada Lovelace",
        }
    ]


@pytest.mark.django_db
def test_list_defaults_to_published_at_descending(
    public_profile_factory, user_factory
) -> None:
    author = create_persisted_profile(
        public_profile_factory,
        user_factory,
        user_username="ada-user",
        public_username="ada",
    )
    base = timezone.now()
    create_published_post(
        author,
        title="Zeta",
        content="Earlier post",
        created_at=base,
    )
    create_published_post(
        author,
        title="Alpha",
        content="Later post",
        created_at=base + timedelta(days=1),
    )

    response = list_view(
        APIRequestFactory().get("/api/authors/ada/posts/"), public_username="ada"
    )

    assert response.status_code == 200
    assert ordered_titles(response) == ["Alpha", "Zeta"]


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("ordering", "expected_titles"),
    [
        ("created_at", ["Charlie", "Bravo"]),
        ("-created_at", ["Bravo", "Charlie"]),
        ("title", ["Bravo", "Charlie"]),
        ("-title", ["Charlie", "Bravo"]),
        ("published_at", ["Charlie", "Bravo"]),
        ("-published_at", ["Bravo", "Charlie"]),
    ],
)
def test_list_orders_posts_according_to_the_ordering_parameter(
    ordering, expected_titles, public_profile_factory, user_factory
) -> None:
    author = create_persisted_profile(
        public_profile_factory,
        user_factory,
        user_username="ada-user",
        public_username="ada",
    )
    base = timezone.now()
    create_published_post(
        author,
        title="Charlie",
        content="Earlier post",
        created_at=base,
    )
    create_published_post(
        author,
        title="Bravo",
        content="Later post",
        created_at=base + timedelta(days=1),
    )

    response = list_view(
        APIRequestFactory().get(f"/api/authors/ada/posts/?ordering={ordering}"),
        public_username="ada",
    )

    assert response.status_code == 200
    assert ordered_titles(response) == expected_titles


@pytest.mark.django_db
def test_ordering_keeps_the_public_contract_fields(
    public_profile_factory, user_factory
) -> None:
    author = create_persisted_profile(
        public_profile_factory,
        user_factory,
        user_username="ada-user",
        public_username="ada",
        first_name="Ada",
        last_name="Lovelace",
    )
    post = create_published_post(
        author,
        title="Analytical Engine",
        content="b" * 300,
        created_at=timezone.now(),
    )

    response = list_view(
        APIRequestFactory().get("/api/authors/ada/posts/?ordering=title"),
        public_username="ada",
    )

    assert response.status_code == 200
    assert response.data["results"] == [
        {
            "unique_name": "analytical-engine",
            "title": "Analytical Engine",
            "content_preview": "b" * 256,
            "created_at": post.created_at.isoformat().replace("+00:00", "Z"),
            "author_full_name": "Ada Lovelace",
        }
    ]


@pytest.mark.django_db
@pytest.mark.parametrize("ordering", ["created", "title,-created_at", "-pk", ""])
def test_invalid_ordering_returns_bad_request_without_posts(
    ordering, public_profile_factory, user_factory
) -> None:
    author = create_persisted_profile(
        public_profile_factory,
        user_factory,
        user_username="ada-user",
        public_username="ada",
    )
    create_published_post(
        author,
        title="Analytical Engine",
        content="Visible",
        created_at=timezone.now(),
    )

    response = list_view(
        APIRequestFactory().get(f"/api/authors/ada/posts/?ordering={ordering}"),
        public_username="ada",
    )

    assert response.status_code == 400
    assert response.data == {
        "ordering": "Ordering must be one of: created_at, -created_at, title, -title, published_at, -published_at."
    }


@pytest.mark.django_db
def test_anonymous_get_returns_a_post_scoped_to_its_author(
    public_profile_factory, user_factory
) -> None:
    author = create_persisted_profile(
        public_profile_factory,
        user_factory,
        user_username="ada-user",
        public_username="ada",
        first_name="Ada",
        last_name="Lovelace",
    )
    post = Post(
        title="Analytical Engine",
        content="Complete article",
        author=author,
        draft=False,
    )
    post.save()

    response = detail_view(
        APIRequestFactory().get("/api/authors/ada/posts/analytical-engine/"),
        public_username="ada",
        unique_name="analytical-engine",
    )

    assert response.status_code == 200
    assert response.data == {
        "unique_name": "analytical-engine",
        "title": "Analytical Engine",
        "content": "Complete article",
        "created_at": post.created_at.isoformat().replace("+00:00", "Z"),
        "updated_at": post.updated_at.isoformat().replace("+00:00", "Z"),
        "public_username": "ada",
        "author_full_name": "Ada Lovelace",
    }


@pytest.mark.django_db
def test_anonymous_get_excludes_draft_posts_from_list_and_detail(
    public_profile_factory, user_factory
) -> None:
    author = create_persisted_profile(
        public_profile_factory,
        user_factory,
        user_username="ada-user",
        public_username="ada",
    )
    Post(
        title="Published Post",
        content="Visible to everyone",
        author=author,
        draft=False,
    ).save()
    Post(
        title="Draft Post",
        content="Not ready yet",
        author=author,
        draft=True,
    ).save()

    list_response = list_view(
        APIRequestFactory().get("/api/authors/ada/posts/"), public_username="ada"
    )
    detail_response = detail_view(
        APIRequestFactory().get("/api/authors/ada/posts/draft-post/"),
        public_username="ada",
        unique_name="draft-post",
    )

    assert list_response.status_code == 200
    assert list_response.data["count"] == 1
    assert list_response.data["results"][0]["unique_name"] == "published-post"
    assert detail_response.status_code == 404


@pytest.mark.django_db
def test_draft_query_parameter_does_not_expose_drafts_to_anonymous_consumer(
    public_profile_factory, user_factory
) -> None:
    author = create_persisted_profile(
        public_profile_factory,
        user_factory,
        user_username="ada-user",
        public_username="ada",
    )
    Post(
        title="Published Post",
        content="Visible to everyone",
        author=author,
        draft=False,
    ).save()
    Post(
        title="Draft Post",
        content="Not ready yet",
        author=author,
        draft=True,
    ).save()

    list_response = list_view(
        APIRequestFactory().get("/api/authors/ada/posts/?draft=true"),
        public_username="ada",
    )

    assert list_response.status_code == 200
    assert list_response.data["count"] == 1
    assert list_response.data["results"][0]["unique_name"] == "published-post"


@pytest.mark.django_db
def test_draft_query_parameter_does_not_expose_drafts_even_to_the_author(
    public_profile_factory, user_factory
) -> None:
    author = create_persisted_profile(
        public_profile_factory,
        user_factory,
        user_username="ada-user",
        public_username="ada",
    )
    Post(
        title="Published Post",
        content="Visible to everyone",
        author=author,
        draft=False,
    ).save()
    Post(
        title="Draft Post",
        content="Not ready yet",
        author=author,
        draft=True,
    ).save()

    list_request = APIRequestFactory().get("/api/authors/ada/posts/?draft=true")
    force_authenticate(list_request, user=author.user)
    list_response = list_view(list_request, public_username="ada")

    detail_request = APIRequestFactory().get(
        "/api/authors/ada/posts/draft-post/?draft=true"
    )
    force_authenticate(detail_request, user=author.user)
    detail_response = detail_view(
        detail_request,
        public_username="ada",
        unique_name="draft-post",
    )

    assert list_response.status_code == 200
    assert list_response.data["count"] == 1
    assert list_response.data["results"][0]["unique_name"] == "published-post"
    assert detail_response.status_code == 404


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("view", "path", "kwargs"),
    [
        (
            list_view,
            "/api/authors/missing/posts/",
            {"public_username": "missing"},
        ),
        (
            detail_view,
            "/api/authors/ada/posts/missing/",
            {"public_username": "ada", "unique_name": "missing"},
        ),
    ],
)
def test_missing_profile_or_post_returns_not_found(
    view, path, kwargs, public_profile_factory, user_factory
) -> None:
    create_persisted_profile(
        public_profile_factory,
        user_factory,
        user_username="ada-user",
        public_username="ada",
    )

    response = view(APIRequestFactory().get(path), **kwargs)

    assert response.status_code == 404


@pytest.mark.django_db
def test_post_slug_under_a_different_author_returns_not_found(
    public_profile_factory, user_factory
) -> None:
    author = create_persisted_profile(
        public_profile_factory,
        user_factory,
        user_username="ada-user",
        public_username="ada",
    )
    other_author = create_persisted_profile(
        public_profile_factory,
        user_factory,
        user_username="grace-user",
        public_username="grace",
    )
    Post(
        title="Analytical Engine",
        content="Grace's post",
        author=other_author,
        draft=False,
    ).save()

    response = detail_view(
        APIRequestFactory().get("/api/authors/ada/posts/analytical-engine/"),
        public_username=author.public_username,
        unique_name="analytical-engine",
    )

    assert response.status_code == 404


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("view", "path", "kwargs"),
    [
        (list_view, "/api/authors/ada/posts/", {"public_username": "ada"}),
        (
            detail_view,
            "/api/authors/ada/posts/analytical-engine/",
            {"public_username": "ada", "unique_name": "analytical-engine"},
        ),
    ],
)
def test_public_post_endpoints_reject_writes_without_mutating_data(
    view, path, kwargs, public_profile_factory, user_factory
) -> None:
    author = create_persisted_profile(
        public_profile_factory,
        user_factory,
        user_username="ada-user",
        public_username="ada",
    )
    Post(
        title="Analytical Engine",
        content="Original",
        author=author,
        draft=False,
    ).save()
    post_count = Post.objects.count()

    response = view(APIRequestFactory().post(path, {"title": "New"}), **kwargs)

    assert response.status_code == 405
    assert Post.objects.count() == post_count


def test_public_profile_post_routes_resolve_with_trailing_slashes() -> None:
    list_route = resolve("/api/authors/ada/posts/")
    detail_route = resolve("/api/authors/ada/posts/analytical-engine/")

    assert list_route.func.cls is PublicProfilePostViewSet
    assert list_route.kwargs == {"public_username": "ada"}
    assert detail_route.func.cls is PublicProfilePostViewSet
    assert detail_route.kwargs == {
        "public_username": "ada",
        "unique_name": "analytical-engine",
    }


@pytest.mark.parametrize(
    "path",
    [
        "/api/authors/ada/posts",
        "/api/authors/ada/posts/analytical-engine",
    ],
)
def test_public_profile_post_routes_require_trailing_slashes(path: str) -> None:
    with pytest.raises(Resolver404):
        resolve(path)
