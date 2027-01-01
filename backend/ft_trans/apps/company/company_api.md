every crm endpoint needs a logged in user (session cookie from /api/auth/login) with a role.
no role = 403. errors look like `{"error": "Your role does not allow this action.", "detail": "..."}`

GET /api/company/settings "company settings, any user with a role can read them"
```
{
  "name": "My rental company",
  "currency": "MAD",
  "tax_rate": "20.00",
  "default_bond": "3000.00",
  "rental_terms": ""
}
```

GET /api/company/roles "list of roles with their permission codes, needs members.manage"
```
{
  "count": 6,
  "next": null,
  "previous": null,
  "results": [
    {"id": 1, "key": "admin", "name": "Administrator", "permissions": ["company.manage", "members.manage", "..."]},
    {"id": 3, "key": "agent", "name": "Agent", "permissions": ["vehicle.view", "customer.view", "..."]}
  ]
}
```

GET /api/company/roles/<id> "one role"

roles: admin, fleet_manager, agent, accountant, read_only, investor (created by migrate).
all the permission codes are in `apps/company/roles.py`. a role is given to a user in /admin/ → Users → Role.


~/main-transcendence/backend/ft_trans/apps/company/
├── company_api.md       ← start here: what the app does from the outside
├── roles.py             ← 1. the 20 permission codes + the 6 roles
├── models.py            ← 2. Role and CompanySettings tables
├── migrations/
│   ├── 0001_initial.py                     ← 3. creates the 2 tables
│   └── 0002_default_roles_and_settings.py  ← 4. inserts the 6 roles
├── permissions.py       ← 5. the check
├── mixins.py            ← 6. plugs the check into views
├── serializers.py
├── views.py
├── urls.py
├── admin.py
├── apps.py
└── tests.py

