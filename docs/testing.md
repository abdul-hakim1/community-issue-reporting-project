# Testing Procedures

## Unit Tests

Run:

```bash
pytest
```

Current tests cover application factory loading, password validation, and upload extension validation.

## Manual Test Cases

1. Register a citizen with a weak password and confirm validation fails.
2. Register with a strong password and log in.
3. Submit an issue with category, location, description, and image evidence.
4. Log in as admin and verify the issue appears in the issue table.
5. Assign the issue to a department.
6. Log in as a department officer and update progress.
7. Confirm the citizen can see status history, comments, and notifications.
8. Generate and print the admin report view.
