# Plan Self-Check

Walk the finished plan against every line before delivering. Fix, don't footnote.

## Dependency Rule
- [ ] Every dependency arrow in the plan (diagram *and* prose) points inward; no entity or use case names an adapter, framework, or driver type.
- [ ] Every boundary crossing goes through an interface **owned by the inner layer**, implemented outside, injected at the composition root.
- [ ] Data crossing boundaries is DTOs/plain structures — no domain entities returned to the delivery mechanism, no framework request/row objects passed into use cases.

## Placement of logic
- [ ] Business invariants sit on entities; orchestration sits in use cases; adapters only translate; the plan says so where a reader might be tempted otherwise.
- [ ] Expected business failures are modeled as result/error values with stable codes, each mapped to a transport response and covered by a test.
- [ ] Validation of input *shape* is in the application layer; validation of business *rules* is in the domain.

## Plan quality
- [ ] The document follows the template for its starting point (general or feature) with no silently dropped sections.
- [ ] Names are concrete (`CancelBookingCommand`, `BookingRepository.findById`) — a plan full of "the service calls the repository" is not implementable.
- [ ] Implementation is ordered part by part, inside-out, each step/phase independently verifiable; tests appear alongside the code they cover, not as a final phase.
- [ ] In an existing codebase: the plan matches the discovered conventions and names the reference examples it copied.
- [ ] Every NEW port/abstraction is justified by a boundary, swap, or test benefit; deliberate simplifications are recorded, not hidden.
- [ ] Assumptions and open questions are listed for the user — the plan doesn't present guesses as decisions.
