## ADDED Requirements

### Requirement: Post draft state
The system SHALL persist whether each post is a draft. A post SHALL have a `draft` boolean field that defaults to `false` for newly created posts, and the admin interface SHALL allow filtering posts by their `draft` state.

#### Scenario: Creating a post without a draft value
- **WHEN** a post is created through the ORM or admin without specifying `draft`
- **THEN** the post is stored with `draft=false`

#### Scenario: Filtering posts by draft state in admin
- **WHEN** a staff user opens the posts section of `/admin/` and filters by draft
- **THEN** the list shows only posts matching the selected draft state
