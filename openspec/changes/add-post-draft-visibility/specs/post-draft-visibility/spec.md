## Purpose

Control which consumers can list and retrieve draft posts through the public author-post endpoints.

## ADDED Requirements

### Requirement: Drafts are private to their authenticated author
The public author-post list and detail endpoints SHALL return published posts (`draft=false`) by default. Requests with a truthy `draft` query parameter SHALL return only drafts when the requester is authenticated as the user who owns the requested `PublicProfile`; otherwise the system MUST continue to expose only published posts and MUST respond 404 for draft detail lookups.

#### Scenario: Anonymous consumer lists an author with published and draft posts
- **WHEN** an anonymous consumer requests `GET /api/authors/<public_username>/posts/`
- **THEN** the response contains only posts with `draft=false` for that profile

#### Scenario: Anonymous consumer requests a draft detail
- **WHEN** an anonymous consumer requests `GET /api/authors/<public_username>/posts/<unique_name>/` for a draft post
- **THEN** the system responds HTTP 404

#### Scenario: Anonymous consumer sends the draft query parameter
- **WHEN** an anonymous consumer requests `GET /api/authors/<public_username>/posts/?draft=true`
- **THEN** the response contains no draft posts and only published posts for that profile

#### Scenario: Authenticated owner lists their drafts
- **WHEN** the authenticated owner of a public profile requests `GET /api/authors/<public_username>/posts/?draft=true`
- **THEN** the response contains only draft posts whose author is that public profile

#### Scenario: Authenticated owner retrieves a draft detail
- **WHEN** the authenticated owner of a public profile requests `GET /api/authors/<public_username>/posts/<unique_name>/?draft=true` for their draft
- **THEN** the system responds HTTP 200 with the draft post detail

#### Scenario: Authenticated non-owner sends the draft query parameter
- **WHEN** an authenticated user who does not own the public profile requests `GET /api/authors/<public_username>/posts/?draft=true`
- **THEN** the response contains no draft posts and only published posts for that profile
