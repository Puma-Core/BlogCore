## Purpose

Guarantee that draft posts are never exposed through the public author-post endpoints.

## ADDED Requirements

### Requirement: Drafts are never exposed publicly
The public author-post list and detail endpoints SHALL always filter to published posts (`draft=false`). The system MUST NOT expose drafts through those endpoints for any caller, including anonymous consumers and authenticated profile owners, and MUST ignore the `draft` query parameter.

#### Scenario: Consumer lists an author with published and draft posts
- **WHEN** any consumer requests `GET /api/authors/<public_username>/posts/`
- **THEN** the response contains only posts with `draft=false` for that profile

#### Scenario: Consumer requests a draft detail
- **WHEN** any consumer requests `GET /api/authors/<public_username>/posts/<unique_name>/` for a draft post
- **THEN** the system responds HTTP 404

#### Scenario: Authenticated owner sends the draft query parameter
- **WHEN** the authenticated owner of a public profile requests the list or a draft detail with `draft=true`
- **THEN** the response contains no draft posts and draft detail lookups respond HTTP 404

#### Scenario: Any consumer sends the draft query parameter
- **WHEN** any consumer requests the list with `draft=true`
- **THEN** the response contains only published posts for that profile
