# Tasks

## 1. Strict draft visibility in the public author-post endpoint

- [x] 1.1 Filter `PublicProfilePostViewSet` querysets strictly to `draft=False` for both list and detail actions.
- [x] 1.2 Ignore the `draft` query parameter for all consumers, including the authenticated author.
- [x] 1.3 Update endpoint tests covering anonymous and authenticated draft exclusion, ignored `draft=true`, and draft detail 404; run `uv run pytest project/tests/unit_test/posts`.

## 2. Post defaults and migration

- [x] 2.1 Set `Post.draft` default to `false` and add migration `0005_alter_post_draft`.
- [x] 2.2 Update model tests to assert new posts default to published.

## 3. Local seed fixture

- [x] 3.1 Add an `admin` public profile linked to the admin user and a published admin post to `project/fixtures/local_seed.json`.
- [x] 3.2 Verify the fixture loads and `/api/authors/admin/posts/` returns the admin post.

## 4. Verification

- [x] 4.1 Run `uv run python project/manage.py check` and the full test suite.
