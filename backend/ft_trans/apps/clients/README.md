# Clients API

Base URL: `/api/clients/`

All endpoints require an authenticated Django session. For `POST`, `PATCH`, and `DELETE`, send the session cookie and a valid CSRF token when using session authentication:

```http
Cookie: sessionid=<session-id>
X-CSRFToken: <csrf-token>
Content-Type: application/json
```

The API assigns each client to its owner; do not send `owner` in the request body. Staff users manage clients they own. A non-staff user manages their boss's clients. If a non-staff user has no boss, the endpoint responds with `400 Bad Request`.

## `GET /api/clients/`

Lists clients visible to the authenticated user. No request body is required.

Success response (`200 OK`):

```json
[
  {
    "id": 12,
    "first_name": "Samira",
    "last_name": "Amrani",
    "email": "samira@example.com",
    "phone": "+212612345678",
    "lacart": "LC123456",
    "passport": "P1234567",
    "driver_licence": "DL987654",
    "created_at": "2026-12-12T10:30:00Z"
  }
]
```

The response is an array and can be empty when the owner has no clients.

### Search and filters

Search and filters apply only to the client collection endpoint. They can be combined; all supplied query parameters must match.

Use `search` for case-insensitive partial matching across first name, last name, email, phone, `lacart`, passport, and driver licence:

```http
GET /api/clients/?search=samira
```

Field filters:

- `first_name`, `last_name`: case-insensitive partial match.
- `email`, `phone`: case-insensitive exact match.
- `lacart`, `passport`, `driver_licence`: exact identifier match after whitespace removal and case normalization.

Examples:

```http
GET /api/clients/?passport=p%201234567
GET /api/clients/?search=samira&lacart=lc%20123456
GET /api/clients/?first_name=sam&email=samira%40example.com
```

Filters do not change detail lookups such as `GET /api/clients/12/`.

## `GET /api/clients/{client_id}/`

Returns one client if it belongs to the account visible to the authenticated user. Replace `{client_id}` with the client's integer ID. No request body is required.

Success response (`200 OK`): a single client object with the same fields as an item in the collection response.

```json
{
  "id": 12,
  "first_name": "Samira",
  "last_name": "Amrani",
  "email": "samira@example.com",
  "phone": "+212612345678",
  "lacart": "LC123456",
  "passport": "P1234567",
  "driver_licence": "DL987654",
  "created_at": "2026-12-12T10:30:00Z"
}
```

Returns `404 Not Found` if the client doesn't exist or isn't visible to the authenticated user.

## `POST /api/clients/`

Creates a client for the authenticated user's owner account.

Request body:

```json
{
  "first_name": "Samira",
  "last_name": "Amrani",
  "email": "samira@example.com",
  "phone": "+212612345678",
  "lacart": "lc 123456",
  "passport": "p1234567",
  "driver_licence": "dl 987654"
}
```

`first_name`, `last_name`, `email`, `phone`, `lacart`, `passport`, and `driver_licence` are writable fields. At least one of `lacart` or `passport` must contain a value; either one or both may be provided. An empty value is treated as absent. The model removes whitespace and converts `lacart`, `passport`, and `driver_licence` to uppercase. `id` and `created_at` are read-only.

Success response (`201 Created`): the created client object, in the same format as the list item above. Values for `lacart`, `passport`, and `driver_licence` are returned normalized.

## `PATCH /api/clients/{client_id}/`

Partially updates the client with the specified integer ID if it belongs to the account visible to the authenticated user. Send any subset of the writable fields listed for `POST`; omitted fields remain unchanged. The resulting client must still have a non-empty `lacart` or `passport` (or both).

Request body example:

```json
{
  "phone": "+212612345679",
  "lacart": "lc 123457"
}
```

Success response (`200 OK`): the complete updated client object, in the same format as a list item above.

## `DELETE /api/clients/{client_id}/`

Permanently deletes the client with the specified integer ID if it belongs to the account visible to the authenticated user. No request body is required.

Example:

```http
DELETE /api/clients/12/
Cookie: sessionid=<session-id>
X-CSRFToken: <csrf-token>
```

Success response: `204 No Content` with an empty body. If the client does not exist or is not owned by the visible account, the API responds with `404 Not Found`.

The current routes support collection `GET` and `POST`, and detail `GET`, `PATCH`, and `DELETE`. `PUT` is not enabled.

## Errors

- `400 Bad Request`: invalid fields on creation or update, neither `lacart` nor `passport` is provided, or a non-staff user has no boss. Validation responses include an `error` summary and field details. A no-boss response is `{"error": "Your account has no boss."}`.
- `401 Unauthorized` or `403 Forbidden`: the request has no valid authenticated session or fails session/CSRF permission checks. DRF responses include an `error` summary and a `detail` message.
- `404 Not Found`: the requested client does not exist or is not owned by the account visible to the current user. The response includes both `error` and `detail` messages.
- `409 Conflict`: a database integrity conflict caught during creation, returned as `{"error": "A client with that data already exists."}`.
- `405 Method Not Allowed`: the HTTP method is not enabled for that route. The response includes `error` and `detail` messages.


