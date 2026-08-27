# Plan Self-Check

Walk the finished plan against every line before delivering. Fix, don't footnote.

## Dependency Rule
- [ ] Every dependency arrow in the plan (diagram *and* prose) points inward; no entity or use case names an adapter, framework, or driver type.
- [ ] Every boundary crossing goes through an interface **owned by the inner layer**, implemented outside, injected at the composition root.
- [ ] Data crossing boundaries is DTOs/plain structures — no domain entities returned to the delivery mechanism, no framework request/row objects passed into use cases.

## Placement of logic
- [ ] Business invariants sit on entities; orchestration sits in use cases; adapters only translate; the plan says so where a reader might be tempted otherwise.
- [ ] Expected business failures are modeled as result/error values with stable codes, each mapped to a transport response — and covered by a test if the run includes tests.
- [ ] Validation of input *shape* is in the application layer; validation of business *rules* is in the domain.

## Testing policy
- [ ] Tests appear only because the user asked — never inferred from a perceived risk or a test framework in the repo.
- [ ] Without that request the tests section reads "None — tests not requested", and no test steps appear elsewhere.
- [ ] No section treats absent tests as a gap, risk, deferred item, or follow-up; a plan without them is complete.
- [ ] Testability holds regardless: ports injectable, entities free of I/O, handlers constructible with doubles.

## Plan quality
- [ ] The document follows the template for its starting point (general or feature) with no silently dropped sections.
- [ ] Names are concrete (`CancelBookingCommand`, `BookingRepository.findById`) — a plan full of "the service calls the repository" is not implementable.
- [ ] Implementation is ordered part by part, inside-out, each step/phase independently verifiable; where the run includes tests, they appear alongside the code they cover, not as a final phase.
- [ ] In an existing codebase: the plan matches the discovered conventions and names the reference examples it copied.
- [ ] Every NEW port/abstraction is justified by a boundary, a swap, or keeping an inner layer constructible without infrastructure; deliberate simplifications are recorded, not hidden.
- [ ] Assumptions and open questions are listed for the user — the plan doesn't present guesses as decisions.
