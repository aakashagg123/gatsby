// An editor may edit a report in their own department.
permit (principal, action == Action::"edit", resource is Report)
when { principal.roles.contains("editor") && principal.department == resource.department };

// Nobody acts unless their record says, explicitly, that they are not suspended.
forbid (principal, action, resource)
unless { principal has suspended && principal.suspended == false };
