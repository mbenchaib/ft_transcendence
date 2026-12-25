# Users API

Base URL: `/api/auth/`

This API uses Django session authentication. Some endpoints protect actions with CSRF. Use the CSRF endpoint once, then send the returned token in the `X-CSRFToken` header together with the session cookie.

```http
Cookie: sessionid=<session-id>
X-CSRFToken: <csrf-token>
Content-Type: application/json
```

Requests without a photo can use JSON as shown below. To upload a photo, send the same fields as `multipart/form-data` and include `photo` as a file. The photo is optional; when none is uploaded, the API returns `"photo": null`.

## Authentication

### Get CSRF cookie

```http
GET /api/auth/csrf
```

Returns a CSRF cookie and a success message:

```json
{
  "message": "CSRF cookie set."
}
```

For each POST request that needs CSRF protection, read the cookie value and send it as `X-CSRFToken`.

### Register an owner

```http
POST /api/auth/register
```

Request body:

```json
{
  "first_name": "Samira",
  "last_name": "Amrani",
  "email": "owner@example.com",
  "password": "A-strong-password"
}
```

`first_name`, `last_name`, `email`, and `password` are required. The account is created as an owner (`is_staff=true`). An optional `photo` file can be included using `multipart/form-data`.

Success response (`201 Created`):

```json
{
  "message": "User registered successfully.",
  "user_id": 12
}
```

Validation or duplicate-email errors use DRF error responses.

### Login

```http
POST /api/auth/login
```

Request body:

```json
{
  "email": "owner@example.com",
  "password": "A-strong-password",
  "remember": true
}
```

`remember=false` expires the session when the browser closes. `remember=true` uses the default session lifetime.

Success response (`200 OK`):

```json
{
  "message": "Logged in successfully.",
  "user": {
    "id": 12,
    "first_name": "Samira",
    "email": "owner@example.com",
    "role": "owner"
  }
}
```

A normal employee login receives `"role": "employee"`.

An invalid email or password returns `401 Unauthorized`:

```json
{
  "error": "Invalid email or password."
}
```

Missing login fields return `401 Unauthorized` with:

```json
{
  "error": "All fields are required."
}
```

### Logout

```http
POST /api/auth/logout
```

No request body is required. The endpoint requires authentication and deletes the current session login.

Success response:

```json
{
  "message": "Logged out successfully."
}
```

## Owner account

Any authenticated user can view or update their own profile at `/api/account/`. Account deletion at this URL is restricted to owners/admins.

### Get your profile

```http
GET /api/account/
```

Returns the current user's profile. No request body is required.

Success response (`200 OK`):

```json
{
  "id": 12,
  "first_name": "Samira",
  "last_name": "Amrani",
  "email": "owner@example.com",
  "number": "+212612345678",
  "photo": null
}
```

### Update your profile

```http
PATCH /api/account/
```

Send any subset of the editable fields, including an optional `number` and `photo`. The number uses an international phone format and defaults to Morocco for local numbers. Upload a photo with `multipart/form-data`. To remove an existing photo or number, send `{"photo": null}` or `{"number": null}` as JSON. Password, username, role, and employee relationships cannot be changed here.

```json
{
  "first_name": "Samira",
  "last_name": "Amrani",
  "email": "samira.new@example.com"
}
```

Success response (`200 OK`): the updated profile fields, including `id`:

```json
{
  "id": 12,
  "first_name": "Samira",
  "last_name": "Amrani",
  "email": "samira.new@example.com",
  "number": "+212612345678",
  "photo": null
}
```

The email must be unique. Password, username, role, and boss cannot be changed here. For password changes, use the password-reset flow.

### Delete owner account (owners/admins only)

```http
DELETE /api/account/
```

No request body is required. The endpoint logs out the current session and permanently deletes the owner account.

Success response: `204 No Content` with an empty body.

**Warning:** deleting the owner cascades to employees reporting to that owner and clients owned by the account or those employees. This deletion cannot be undone. Deactivate accounts instead if you need to preserve their records.

## Password reset

Password reset is a two-step flow.

### Request a reset link

```http
POST /api/auth/password/reset
```

Request body:

```json
{
  "email": "owner@example.com"
}
```

Success response (`200 OK`):

```json
{
  "message": "If an account exists with this email, a reset link has been sent."
}
```

This response is intentionally the same whether or not the email exists. A missing email field returns `400 Bad Request`:

```json
{
  "message": "Email is required."
}
```

The reset link contains `uid` and `token` query parameters.

### Confirm a password reset

```http
POST /api/auth/password/reset/confirm
```

Request body:

```json
{
  "uid": 12,
  "token": "generated-password-reset-token",
  "password": "A-new-strong-password"
}
```

Success response (`200 OK`):

```json
{
  "message": "Password reset successfully."
}
```

Invalid or missing values return `400 Bad Request`. Invalid, expired, or inactive accounts return:

```json
{
  "error": "Invalid or expired reset link."
}
```

## Employee management

Employee endpoints require an authenticated owner/admin session. Employees are created with `boss=request.user`.

### Create an employee

```http
POST /api/employees/
```

Request body:

```json
{
  "first_name": "Samira",
  "last_name": "Amrani",
  "email": "employee@example.com",
  "number": "+212612345678",
  "password": "A-strong-password"
}
```

Include an optional `photo` file using `multipart/form-data`; omit it if the employee should have no photo.

Success response (`201 Created`):

```json
{
  "message": "User registered successfully.",
  "user_id": 13
}
```

### List employees

```http
GET /api/employees/
```

Returns only employees whose `boss` is the authenticated owner/admin.

Success response (`200 OK`):

```json
[
  {
    "id": 13,
    "first_name": "Samira",
    "last_name": "Amrani",
    "email": "employee@example.com",
    "number": "+212612345678",
    "photo": null
  }
]
```

The returned array can be empty if the owner has no employees.

### Search employees

Use `search` to match first name, last name or email without case sensitivity:

```http
GET /api/employees/?search=samira
```

### Filter employees

The following query parameters are supported:

- `first_name=sam`: case-insensitive partial match.
- `last_name=amr`: case-insensitive partial match.
- `email=samira@example.com`: exact case-insensitive match.
- `is_active=true`: active employees.
- `is_active=false`: inactive employees.

Filters can be combined:

```http
GET /api/employees/?first_name=Sam&is_active=true
GET /api/employees/?search=samira&is_active=true
```

### Edit an employee

```http
PATCH /api/employees/{employee_id}/
```

This endpoint updates any supplied employee field and does not expose or change the password or boss. Editable fields are `first_name`, `last_name`, `email`, `number`, `is_active`, and `photo`. Upload a photo with `multipart/form-data`; send `{"photo": null}` or `{"number": null}` as JSON to clear it.

Edit information only:

```json
{
  "first_name": "Nadia",
  "last_name": "Amrani",
  "email": "nadia@example.com"
}
```

Deactivate or activate the employee:

```json
{
  "is_active": false
}
```

Use `is_active: true` to reactivate an employee.

Success response (`200 OK`):

```json
{
  "message": "Employee account deactivated successfully.",
  "id": 13,
  "first_name": "Nadia",
  "last_name": "Amrani",
  "email": "nadia@example.com",
  "is_active": false
}
```

The response message is `Employee account activated successfully.` when `is_active` changes to `true`, or `Employee information updated successfully.` when status is not included.

A duplicate email returns `400 Bad Request`. An employee ID owned by another boss or not found returns `404 Not Found`.

### Delete an employee

```http
DELETE /api/employees/{employee_id}/
```

Permanently deletes the employee with the specified ID if the employee belongs to the authenticated owner/admin. No request body is required.

Success response: `204 No Content` with an empty body. An employee owned by someone else or an unknown ID returns `404 Not Found`.

Deleting a user also deletes records that reference that user through `CASCADE` relationships, including clients they own or users reporting to them. Use `PATCH` with `{"is_active": false}` instead if the goal is only to disable the account while retaining its records.

## Common errors

- `400 Bad Request`: missing or invalid fields.
- `401 Unauthorized`: authentication is missing or login credentials are invalid.
- `403 Forbidden`: the authenticated user does not have permission for the endpoint.
- `404 Not Found`: the reset user or requested resource cannot be found when applicable.
- `409 Conflict`: an email or username constraint is already in use.
- `405 Method Not Allowed`: the HTTP method is not enabled for that route.
