# Can the same processor carry the complete timing budget?

**First test software changes that preserve every conversion.** [Charging each message and timer task](ENDPOINT.md) left the single M7 3,675 clocks short of the utilization target. Retain the middle model, higher and lower alternatives, both 20% screens, a late transfer, readout and the same 12 central conversions, 25 per phase per pulse. Keep all raw clipping, malformed input and clock checks.

1. Specialize the sum for the actual groups of six, seven and twelve readings and compare time and code size against the variable implementation. Require exactly matching integer results, including malformed readings. Test a proposed buffer layout across both possible boundaries.
2. Recover real intervals available to other functions. Place the application, status, midpoint and timer work in them at their deadlines. Test the varying length periods, alignment, duty, startup and cyclic wrap. Count the local control law as well as the packet decoder. Reject any proposal that depends on an early sample or moving work through a release.
3. Consider a pre-reviewed timer page and separate hardware timing capture. A lower cycle count is useful only if deployment could preserve the independent checks. Keep assumptions, gross utilization, missed deadlines and failed approaches in the results.

This investigates software headroom. A pass requires hardware timing and controlled data ownership before it could inform a real deployment. Any early message preparation must still consume separate permission, recheck the current time and honor all electrical vetoes.
