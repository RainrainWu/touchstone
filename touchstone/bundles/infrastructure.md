# Infrastructure

Infrastructure code and workflow definitions, such as Terraform and GitHub Actions.

## Infrastructure

### infrastructure/unpinned-source
A module source or an action is not pinned to a reference that exists.
- **Look at:** every module source, action, base image and provider the diff adds or changes; the
  reference itself, at its source.
- **Severity:** must-fix when the reference does not exist, or a third party can move it;
  should-fix otherwise.
- **Except:** a source in the same repository.

### infrastructure/unknown-input
An input is not one the source accepts at the pinned reference.
- **Look at:** the source's declared inputs at that exact reference, never memory: names, types,
  required inputs and defaults.
- **Severity:** must-fix when it fails or is silently ignored; should-fix when it only repeats the
  default.
- **Except:** none.

### infrastructure/environment-drift
A change to one environment does not come with the same change to its counterparts.
- **Look at:** the same file or block in each other environment.
- **Severity:** must-fix when production would run something no other environment has tried;
  should-fix otherwise.
- **Except:** the change says why the environments differ, or rolls out in stages.

### infrastructure/miswired-deployment
A deployment flow is wired incorrectly, or is counterintuitive and easy to get wrong.
- **Look at:** deployment and workflow definitions: triggers, conditions, order, permissions, and
  which environment and version each step acts on.
- **Severity:** must-fix when it would deploy wrongly; should-fix when it is only easy to get wrong.
- **Except:** none.
