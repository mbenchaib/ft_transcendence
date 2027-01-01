GET /api/search?q=dacia "the search bar: searches every section the user can see"
`q` = 2 characters min, `limit` = results per section (1 to 20, default 5).
every word must be found: `dacia 123` finds a dacia with 123 in the plate.
```
{
  "vehicles": {"results": [{"id": 1, "label": "Dacia Logan 12345A6", "detail": "Available"}], "has_more": false},
  "owners": {"results": [], "has_more": false}
}
```
a section the user has no permission for is not in the response.

GET /api/docs "swagger page with every crm endpoint" (GET /api/schema = the same in openapi format)
