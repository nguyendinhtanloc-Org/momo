# Execution Plan — MoMo SafePay Guard

## Goal

Deliver a runnable prototype by 01/12/2026 that demonstrates an explainable pre-transaction risk decision layer using synthetic transaction data. The prototype must show risk signals, reasons, policy action, audit trail, and transaction-level dispute handling without pretending to control a real MoMo ledger.

## Ownership

| Area | Người A — Backend/Risk | Người B — Frontend/Demo/Docs |
|---|---|---|
| Core | FastAPI, schemas, scoring, policy | Simulator UI, risk decision UI |
| Data | Synthetic fixtures, labels, evaluation | Demo scenarios and expected UI states |
| Safety | Validation, audit, dispute transitions | Clear consent/limitation copy and evidence display |
| Verification | pytest, API smoke tests, metrics | Clean-device walkthrough, README and demo script |

## Delivery order

1. **27/11:** project scaffold, contract, fixtures, health endpoint, frontend shell.
2. **28/11:** explainable scoring/policy engine and evidence UI.
3. **29/11:** transaction simulator, audit log, Resolution Center and dispute state machine.
4. **30/11:** synthetic evaluation, false-positive analysis and complete demo.
5. **01/12:** freeze schema/policy, run clean-environment checks, package source and documents.

See [`TIMELINE.md`](TIMELINE.md) for the task-by-task purpose, test and output for each person.

## Explicitly out of critical path

- Real MoMo payment integration or ledger holds.
- Production transaction data.
- Production GNN training.
- Browser-based complete RAT/Accessibility detection.
- Production Face Liveness.
- Real money release, refund or dispute operations.

These belong in the integration roadmap, not in a prototype claim.

## Definition of done

- Backend and frontend scaffold run from documented commands.
- Synthetic positive, negative and insufficient cases exist.
- Risk output contains score, band, policy action, evidence and prototype marker.
- API and policy tests pass.
- Demo can show legitimate, mule and triangular-dispute scenarios.
- Metrics are labeled synthetic and limitations are visible in README/proposal.
