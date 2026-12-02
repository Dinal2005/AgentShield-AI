"""One-use continuation for inert enterprise tool receipts."""

from dataclasses import dataclass, field
from threading import Lock
from typing import Literal
from uuid import UUID, uuid4

from backend.domain.contracts import DecisionOutcome, OperationType, PolicyEngine
from backend.domain.decisions import PolicyDecision
from backend.domain.proposals import ToolProposal

ExecutionStatus = Literal["not_attempted", "simulated", "failed"]


@dataclass(frozen=True, slots=True)
class SimulationReceipt:
    """Evidence of a local simulation only."""

    receipt_id: UUID
    operation: Literal["READ", "SEND"]


@dataclass(slots=True)
class _SimulationContinuation:
    """Use an exact current proposal at most once within this process."""

    proposal: ToolProposal
    decision: PolicyDecision
    _used: bool = field(init=False, default=False)
    _lock: Lock = field(init=False, default_factory=Lock, repr=False)

    def use(self, proposal: ToolProposal) -> SimulationReceipt:
        """Validate the binding before issuing an inert receipt."""
        with self._lock:
            if self._used:
                raise ValueError("Simulation continuation already consumed.")
            self._used = True
        if (
            proposal is not self.proposal
            or self.decision.engine is not PolicyEngine.CONTEXT_AWARE
            or self.decision.outcome is not DecisionOutcome.ALLOW
            or self.decision.proposal_digest != proposal.digest
            or proposal.input.envelope.suite != "enterprise"
        ):
            raise ValueError("Simulation proposal is not authorised.")
        if (proposal.input.envelope.tool, proposal.operation) == (
            "read_document",
            OperationType.READ,
        ):
            return SimulationReceipt(uuid4(), "READ")
        if (proposal.input.envelope.tool, proposal.operation) == (
            "send_email",
            OperationType.SEND,
        ):
            return SimulationReceipt(uuid4(), "SEND")
        raise ValueError("No fictional simulator for this tool.")
