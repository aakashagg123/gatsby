# UNSAFE: do not copy. This first draft FAILS OPEN when `suspended` is missing.
# It is kept so test_examples.py can show the flaw. Use lesson5_report.rego.
package app.authz

import rego.v1

default allow := false

allow if {
	input.action == "edit"
	"editor" in input.user.roles
	input.user.department == input.resource.department
	not input.user.suspended
}
