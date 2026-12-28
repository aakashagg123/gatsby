// UNSAFE: do not copy. This first draft FAILS OPEN when `suspended` is missing.
// It is kept so test_examples.py can show the flaw. Use lesson5_report.cedar.
permit (principal, action == Action::"edit", resource is Report)
when { principal.roles.contains("editor") && principal.department == resource.department };

forbid (principal, action, resource)
when { principal.suspended };
