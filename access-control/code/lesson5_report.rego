package app.authz

import rego.v1

default allow := false

allow if {
	input.action == "edit"
	"editor" in input.user.roles
	input.user.department == input.resource.department
	input.user.suspended == false
}
