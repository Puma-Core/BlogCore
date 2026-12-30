## 1. Add and display profile credentials

- [x] 1.1 Add regression tests for profile-owner creation, protected form scope, issuer admin, onboarding, data migration, and anonymous author detail.
- [x] 1.2 Add title and server-owned provenance, preserve existing certificate references, and add the owner-only profile inline.
- [x] 1.3 Expose the read-only certificate projection on author detail with bounded queries.
- [x] 1.4 Show self-reported certificates as editable rows beside blank add rows and show issuer records as read-only text in the same block. Test save and reopen, edit and add, deletion only on valid Save, and row scope.

## 2. Add certificate links and descriptions

- [x] 2.1 Require HTTP(S) links and allow optional plain-text descriptions for new certificates in both admin forms, with POST coverage for validation, profile binding, and provenance.
- [x] 2.2 Add migration 0004 and test that existing titled records retain their identities, references, and provenance with empty metadata.
- [x] 2.3 Extend the public certificate allowlist and test that visitors receive saved metadata as text and see empty metadata on legacy rows.

## 3. Require and suggest study levels

- [x] 3.1 Require free-text levels of up to 32 characters in both admin forms; test missing, 32-character, and 33-character submissions.
- [x] 3.2 Suggest saved levels from titled certificates through one escaped datalist per form page; test cross-form reuse, deduplication, and inline input links.
- [x] 3.3 Add migration 0005 and expose the new field on author detail; test preservation of existing metadata and corrections without a legacy level.
