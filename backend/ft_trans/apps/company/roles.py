PERMISSIONS = {
    'company.manage': 'Edit company settings',
    'members.manage': 'Manage staff accounts and roles',
    'vehicle.view': 'View vehicles',
    'vehicle.manage': 'Add, edit and change the status of vehicles',
    'owner.view': 'View vehicle owners',
    'owner.manage': 'Add and edit vehicle owners',
    'customer.view': 'View clients',
    'customer.manage': 'Add and edit clients',
    'reservation.view': 'View reservations',
    'reservation.create': 'Create reservations',
    'reservation.start': 'Start reservations (vehicle handover)',
    'reservation.complete': 'Complete reservations (vehicle return)',
    'reservation.cancel': 'Cancel reservations',
    'maintenance.manage': 'Manage maintenance, garage jobs, insurance and registrations',
    'violation.manage': 'Record fines and tolls',
    'document.manage': 'Upload and delete documents',
    'report.view': 'View reports and the dashboard',
    'report.export': 'Export reports',
    'earnings.view': 'See revenue and earnings',
    'activity.view': 'View the activity log',
}

_VIEW = ['vehicle.view', 'owner.view', 'customer.view', 'reservation.view', 'report.view']

DEFAULT_ROLES = {
    'admin': ('Administrator', list(PERMISSIONS)),
    'fleet_manager': (
        'Fleet manager',
        _VIEW + ['vehicle.manage', 'owner.manage', 'maintenance.manage', 'violation.manage', 'document.manage'],
    ),
    'agent': (
        'Agent',
        ['vehicle.view', 'customer.view', 'customer.manage', 'reservation.view', 'reservation.create',
         'reservation.start', 'reservation.complete', 'reservation.cancel', 'document.manage'],
    ),
    'accountant': ('Accountant', _VIEW + ['report.export', 'earnings.view', 'activity.view']),
    'read_only': ('Read-only', _VIEW),
    # vehicle owners/investors log in to their own portal; they get no company-wide permission
    'investor': ('Investor', []),
}
